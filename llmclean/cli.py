#!/usr/bin/env python3
"""
LLMClean-CLI - 命令行入口 / CLI Entry Point

本模块提供LLMClean-CLI的命令行接口，支持清洗、提取、格式化、评分和管道模式。
This module provides the CLI interface for LLMClean-CLI, supporting clean, extract,
format, score, and pipe modes.

Usage:
    llmclean clean [options] [input]
    llmclean extract [options] [input]
    llmclean format [options] [input]
    llmclean score [options] [input]
    llmclean pipe [options] [input]
"""

from __future__ import annotations

import argparse
import json
import sys
import textwrap
from typing import Any, TextIO

from . import __version__
from .cleaner import Cleaner
from .extractor import Extractor, ExtractType
from .formatter import Formatter, OutputFormat
from .models import CleanMode
from .scorer import Scorer
from .utils import Style, colorize, read_file, write_file


__all__ = [
    "main",
]


def _create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器 / Create CLI argument parser.

    Returns:
        参数解析器实例 / Argument parser instance
    """
    parser = argparse.ArgumentParser(
        prog="llmclean",
        description=(
            "LLMClean-CLI - 轻量级终端LLM输出智能清洗与结构化引擎\n"
            "Lightweight Terminal LLM Output Intelligent Cleaning & Structuring Engine"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            使用示例 / Examples:
              llmclean clean -m deep input.txt              深度清洗文件
              llmclean clean -m basic -o out.txt input.txt  基础清洗并输出到文件
              echo "text" | llmclean clean --stdin          从stdin读取并清洗
              llmclean extract -t json input.txt            提取JSON块
              llmclean format -f json input.txt             转换为JSON格式
              llmclean score input.txt                      评分
              llmclean pipe input.txt                       管道模式（清洗+评分）
        """),
    )

    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        help="子命令 / Subcommand",
    )

    # ---- clean 子命令 / clean subcommand ----
    clean_parser = subparsers.add_parser(
        "clean",
        help="清洗LLM输出 / Clean LLM output",
        description="清洗LLM输出，去除冗余标记、填充词等 / Clean LLM output, remove redundant tags, filler words, etc.",
    )
    clean_parser.add_argument(
        "input",
        nargs="?",
        help="输入文件路径或文本字符串 / Input file path or text string",
    )
    clean_parser.add_argument(
        "-m", "--mode",
        choices=["light", "basic", "deep", "aggressive", "custom"],
        default="basic",
        help="清洗模式 (默认: basic) / Cleaning mode (default: basic)",
    )
    clean_parser.add_argument(
        "--stdin",
        action="store_true",
        help="从标准输入读取 / Read from stdin",
    )
    clean_parser.add_argument(
        "-o", "--output",
        help="输出文件路径 / Output file path",
    )
    clean_parser.add_argument(
        "--json",
        action="store_true",
        help="以JSON格式输出结果 / Output result in JSON format",
    )
    clean_parser.add_argument(
        "--no-color",
        action="store_true",
        help="禁用彩色输出 / Disable color output",
    )
    clean_parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="静默模式，仅输出清洗后文本 / Quiet mode, output cleaned text only",
    )

    # ---- extract 子命令 / extract subcommand ----
    extract_parser = subparsers.add_parser(
        "extract",
        help="提取结构化内容 / Extract structured content",
        description="从LLM输出中提取JSON、代码、Markdown等结构化内容 / Extract JSON, code, Markdown etc. from LLM output",
    )
    extract_parser.add_argument(
        "input",
        nargs="?",
        help="输入文件路径或文本字符串 / Input file path or text string",
    )
    extract_parser.add_argument(
        "-t", "--type",
        choices=["json", "code", "markdown", "url", "list", "table", "all"],
        default="all",
        help="提取类型 (默认: all) / Extraction type (default: all)",
    )
    extract_parser.add_argument(
        "--stdin",
        action="store_true",
        help="从标准输入读取 / Read from stdin",
    )
    extract_parser.add_argument(
        "-o", "--output",
        help="输出文件路径 / Output file path",
    )
    extract_parser.add_argument(
        "--json",
        action="store_true",
        help="以JSON格式输出结果 / Output result in JSON format",
    )
    extract_parser.add_argument(
        "--no-color",
        action="store_true",
        help="禁用彩色输出 / Disable color output",
    )

    # ---- format 子命令 / format subcommand ----
    format_parser = subparsers.add_parser(
        "format",
        help="格式化输出 / Format output",
        description="转换输出格式，支持JSON/Markdown/Plain/HTML / Convert output format, supports JSON/Markdown/Plain/HTML",
    )
    format_parser.add_argument(
        "input",
        nargs="?",
        help="输入文件路径或文本字符串 / Input file path or text string",
    )
    format_parser.add_argument(
        "-f", "--format",
        choices=["json", "markdown", "plain", "html"],
        default="markdown",
        help="目标格式 (默认: markdown) / Target format (default: markdown)",
    )
    format_parser.add_argument(
        "--beautify-json",
        action="store_true",
        help="美化JSON输出 / Beautify JSON output",
    )
    format_parser.add_argument(
        "--std-md",
        action="store_true",
        help="标准化Markdown / Standardize Markdown",
    )
    format_parser.add_argument(
        "--stdin",
        action="store_true",
        help="从标准输入读取 / Read from stdin",
    )
    format_parser.add_argument(
        "-o", "--output",
        help="输出文件路径 / Output file path",
    )
    format_parser.add_argument(
        "--no-color",
        action="store_true",
        help="禁用彩色输出 / Disable color output",
    )

    # ---- score 子命令 / score subcommand ----
    score_parser = subparsers.add_parser(
        "score",
        help="评分LLM输出 / Score LLM output",
        description="对LLM输出进行多维度质量评分 / Perform multi-dimensional quality scoring on LLM output",
    )
    score_parser.add_argument(
        "input",
        nargs="?",
        help="输入文件路径或文本字符串 / Input file path or text string",
    )
    score_parser.add_argument(
        "--stdin",
        action="store_true",
        help="从标准输入读取 / Read from stdin",
    )
    score_parser.add_argument(
        "-o", "--output",
        help="输出文件路径 / Output file path",
    )
    score_parser.add_argument(
        "--json",
        action="store_true",
        help="以JSON格式输出结果 / Output result in JSON format",
    )
    score_parser.add_argument(
        "--no-color",
        action="store_true",
        help="禁用彩色输出 / Disable color output",
    )

    # ---- pipe 子命令 / pipe subcommand ----
    pipe_parser = subparsers.add_parser(
        "pipe",
        help="管道模式（清洗+评分）/ Pipe mode (clean + score)",
        description="管道模式：自动清洗并评分 / Pipe mode: automatically clean and score",
    )
    pipe_parser.add_argument(
        "input",
        nargs="?",
        help="输入文件路径或文本字符串 / Input file path or text string",
    )
    pipe_parser.add_argument(
        "-m", "--mode",
        choices=["light", "basic", "deep", "aggressive", "custom"],
        default="deep",
        help="清洗模式 (默认: deep) / Cleaning mode (default: deep)",
    )
    pipe_parser.add_argument(
        "--stdin",
        action="store_true",
        help="从标准输入读取 / Read from stdin",
    )
    pipe_parser.add_argument(
        "-o", "--output",
        help="输出文件路径 / Output file path",
    )
    pipe_parser.add_argument(
        "--json",
        action="store_true",
        help="以JSON格式输出结果 / Output result in JSON format",
    )
    pipe_parser.add_argument(
        "--no-color",
        action="store_true",
        help="禁用彩色输出 / Disable color output",
    )

    return parser


def _get_input_text(args: argparse.Namespace) -> str:
    """获取输入文本 / Get input text.

    Args:
        args: 命令行参数 / CLI arguments

    Returns:
        输入文本 / Input text

    Raises:
        ValueError: 未指定输入 / No input specified
    """
    if args.stdin:
        _print_progress("从标准输入读取... / Reading from stdin...")
        return sys.stdin.read()
    elif args.input:
        try:
            return read_file(args.input)
        except FileNotFoundError:
            # 如果不是文件，则作为字符串处理
            return args.input
    else:
        raise ValueError(
            "请指定输入文件或使用 --stdin 从标准输入读取\n"
            "Please specify an input file or use --stdin to read from stdin"
        )


def _print_progress(message: str) -> None:
    """打印进度信息 / Print progress message.

    Args:
        message: 进度信息 / Progress message
    """
    sys.stderr.write(f"{colorize('>>>', Style.BRIGHT_CYAN)} {message}\n")
    sys.stderr.flush()


def _print_error(message: str) -> None:
    """打印错误信息 / Print error message.

    Args:
        message: 错误信息 / Error message
    """
    sys.stderr.write(f"{colorize('ERROR:', Style.BRIGHT_RED)} {message}\n")
    sys.stderr.flush()


def _print_success(message: str) -> None:
    """打印成功信息 / Print success message.

    Args:
        message: 成功信息 / Success message
    """
    sys.stderr.write(f"{colorize('OK:', Style.BRIGHT_GREEN)} {message}\n")
    sys.stderr.flush()


def _output_result(content: str, output_file: str | None = None) -> None:
    """输出结果 / Output result.

    Args:
        content: 输出内容 / Output content
        output_file: 输出文件路径 / Output file path
    """
    if output_file:
        write_file(output_file, content)
        _print_success(f"结果已写入: {output_file} / Result written to: {output_file}")
    else:
        sys.stdout.write(content)
        if not content.endswith("\n"):
            sys.stdout.write("\n")
        sys.stdout.flush()


def _cmd_clean(args: argparse.Namespace) -> int:
    """执行清洗命令 / Execute clean command.

    Args:
        args: 命令行参数 / CLI arguments

    Returns:
        退出码 / Exit code
    """
    try:
        text = _get_input_text(args)
    except ValueError as e:
        _print_error(str(e))
        return 1

    if not text.strip():
        _print_error("输入文本为空 / Input text is empty")
        return 1

    _print_progress(f"使用 {args.mode} 模式清洗... / Cleaning with {args.mode} mode...")

    cleaner = Cleaner(mode=args.mode)
    result = cleaner.clean(text)

    if args.quiet:
        _output_result(result.cleaned, args.output)
        return 0

    if args.json:
        _output_result(result.to_json(), args.output)
        return 0

    # 格式化输出 / Format output
    output_parts: list[str] = []

    output_parts.append(colorize("=" * 60, Style.DIM))
    output_parts.append(colorize("  LLMClean 清洗结果 / Clean Result", Style.BOLD))
    output_parts.append(colorize("=" * 60, Style.DIM))

    # 统计信息 / Statistics
    stats = result.stats
    output_parts.append("")
    output_parts.append(colorize("  统计信息 / Statistics:", Style.BRIGHT_BLUE))
    output_parts.append(f"    原文长度: {stats.original_length} 字符")
    output_parts.append(f"    清洗后:   {stats.cleaned_length} 字符")
    output_parts.append(f"    缩减率:   {stats.reduction_ratio:.1%}")
    if stats.removed_think_tags > 0:
        output_parts.append(f"    思考标签: {colorize(f'-{stats.removed_think_tags}', Style.RED)}")
    if stats.removed_filler_words > 0:
        output_parts.append(f"    填充词:   {colorize(f'-{stats.removed_filler_words}', Style.RED)}")
    if stats.removed_duplicates > 0:
        output_parts.append(f"    重复内容: {colorize(f'-{stats.removed_duplicates}', Style.RED)}")
    if stats.fixed_code_blocks > 0:
        output_parts.append(f"    修复代码块: {colorize(f'+{stats.fixed_code_blocks}', Style.GREEN)}")
    if stats.safety_flags > 0:
        output_parts.append(f"    安全标记: {colorize(f'!{stats.safety_flags}', Style.YELLOW)}")

    # 安全警告 / Safety warnings
    if result.safety_warnings:
        output_parts.append("")
        output_parts.append(colorize("  安全警告 / Safety Warnings:", Style.BRIGHT_YELLOW))
        for warning in result.safety_warnings:
            output_parts.append(f"    {colorize(warning, Style.YELLOW)}")

    # 清洗后文本 / Cleaned text
    output_parts.append("")
    output_parts.append(colorize("  清洗后文本 / Cleaned Text:", Style.BRIGHT_BLUE))
    output_parts.append(colorize("-" * 60, Style.DIM))
    output_parts.append(result.cleaned)
    output_parts.append(colorize("-" * 60, Style.DIM))

    _output_result("\n".join(output_parts), args.output)
    return 0


def _cmd_extract(args: argparse.Namespace) -> int:
    """执行提取命令 / Execute extract command.

    Args:
        args: 命令行参数 / CLI arguments

    Returns:
        退出码 / Exit code
    """
    try:
        text = _get_input_text(args)
    except ValueError as e:
        _print_error(str(e))
        return 1

    if not text.strip():
        _print_error("输入文本为空 / Input text is empty")
        return 1

    _print_progress(f"提取 {args.type} 类型的内容... / Extracting {args.type} content...")

    extractor = Extractor()

    if args.type == "all":
        results = extractor.extract_all(text)
    else:
        extract_type = ExtractType(args.type)
        results = extractor.extract_by_type(text, extract_type)

    if args.json:
        json_output = json.dumps(
            [r.to_dict() for r in results],
            ensure_ascii=False,
            indent=2,
        )
        _output_result(json_output, args.output)
        return 0

    if not results:
        _print_error("未找到匹配的结构化内容 / No structured content found")
        return 0

    # 格式化输出 / Format output
    output_parts: list[str] = []
    output_parts.append(colorize("=" * 60, Style.DIM))
    output_parts.append(colorize(f"  LLMClean 提取结果 / Extract Results ({len(results)} items)", Style.BOLD))
    output_parts.append(colorize("=" * 60, Style.DIM))

    for i, result in enumerate(results, 1):
        output_parts.append("")
        output_parts.append(colorize(f"  [{i}] {result.extract_type.value.upper()}", Style.BRIGHT_CYAN))
        output_parts.append(f"      位置: {result.start_pos}-{result.end_pos}")
        output_parts.append(f"      置信度: {result.confidence:.0%}")
        if result.language:
            output_parts.append(f"      语言: {result.language}")
        output_parts.append(colorize("      内容:", Style.BRIGHT_BLUE))
        # 截断过长内容 / Truncate long content
        content = result.content
        if len(content) > 500:
            content = content[:500] + "\n      ... (已截断 / truncated)"
        for line in content.split("\n"):
            output_parts.append(f"        {line}")

    _output_result("\n".join(output_parts), args.output)
    return 0


def _cmd_format(args: argparse.Namespace) -> int:
    """执行格式化命令 / Execute format command.

    Args:
        args: 命令行参数 / CLI arguments

    Returns:
        退出码 / Exit code
    """
    try:
        text = _get_input_text(args)
    except ValueError as e:
        _print_error(str(e))
        return 1

    if not text.strip():
        _print_error("输入文本为空 / Input text is empty")
        return 1

    _print_progress(f"转换为 {args.format} 格式... / Converting to {args.format} format...")

    formatter = Formatter()
    target_format = OutputFormat(args.format)

    if args.beautify_json:
        result = formatter.beautify_json(text)
    elif args.std_md:
        result = formatter.standardize_markdown(text)
    else:
        result = formatter.format(text, target_format)

    if not result.success:
        _print_error(f"格式化失败: {result.error_message}")
        _output_result(result.content, args.output)
        return 1

    _output_result(result.content, args.output)
    return 0


def _cmd_score(args: argparse.Namespace) -> int:
    """执行评分命令 / Execute score command.

    Args:
        args: 命令行参数 / CLI arguments

    Returns:
        退出码 / Exit code
    """
    try:
        text = _get_input_text(args)
    except ValueError as e:
        _print_error(str(e))
        return 1

    if not text.strip():
        _print_error("输入文本为空 / Input text is empty")
        return 1

    _print_progress("评分中... / Scoring...")

    scorer = Scorer()
    result = scorer.score(text)

    if args.json:
        _output_result(result.to_json(), args.output)
        return 0

    # 格式化输出 / Format output
    output_parts: list[str] = []
    output_parts.append(colorize("=" * 60, Style.DIM))
    output_parts.append(colorize("  LLMClean 质量评分 / Quality Score", Style.BOLD))
    output_parts.append(colorize("=" * 60, Style.DIM))

    # 综合评分 / Overall score
    score_color = Style.BRIGHT_GREEN
    if result.overall < 60:
        score_color = Style.BRIGHT_RED
    elif result.overall < 80:
        score_color = Style.BRIGHT_YELLOW

    output_parts.append("")
    output_parts.append(
        f"  综合评分 / Overall: {colorize(f'{result.overall:.1f}/100', Style.BOLD, score_color)}"
    )

    # 分数条 / Score bar
    bar_width = 40
    filled = int(bar_width * result.overall / 100)
    bar = "█" * filled + "░" * (bar_width - filled)
    output_parts.append(f"  {colorize(bar, score_color)}")

    # 各维度评分 / Dimension scores
    dimensions = [
        (result.cleanliness, "清洁度", "Cleanliness"),
        (result.structure, "结构化", "Structure"),
        (result.readability, "可读性", "Readability"),
    ]

    for dim, name_zh, name_en in dimensions:
        dim_color = Style.BRIGHT_GREEN
        if dim.score < 60:
            dim_color = Style.BRIGHT_RED
        elif dim.score < 80:
            dim_color = Style.BRIGHT_YELLOW

        filled_dim = int(bar_width * dim.score / 100)
        bar_dim = "█" * filled_dim + "░" * (bar_width - filled_dim)

        output_parts.append("")
        output_parts.append(
            f"  {name_zh}/{name_en}: {colorize(f'{dim.score:.1f}', Style.BOLD, dim_color)}"
        )
        output_parts.append(f"  {colorize(bar_dim, dim_color)}")
        output_parts.append(f"  {colorize(dim.details, Style.DIM)}")

    # 改进建议 / Suggestions
    if result.suggestions:
        output_parts.append("")
        output_parts.append(colorize("  改进建议 / Suggestions:", Style.BRIGHT_BLUE))
        for suggestion in result.suggestions:
            output_parts.append(f"    {colorize('•', Style.CYAN)} {suggestion}")

    output_parts.append("")
    output_parts.append(colorize("=" * 60, Style.DIM))

    _output_result("\n".join(output_parts), args.output)
    return 0


def _cmd_pipe(args: argparse.Namespace) -> int:
    """执行管道命令 / Execute pipe command.

    Args:
        args: 命令行参数 / CLI arguments

    Returns:
        退出码 / Exit code
    """
    try:
        text = _get_input_text(args)
    except ValueError as e:
        _print_error(str(e))
        return 1

    if not text.strip():
        _print_error("输入文本为空 / Input text is empty")
        return 1

    _print_progress(f"管道模式: {args.mode} 清洗 + 评分... / Pipe mode: {args.mode} clean + score...")

    # 清洗 / Clean
    cleaner = Cleaner(mode=args.mode)
    clean_result = cleaner.clean(text)

    # 评分 / Score
    scorer = Scorer()
    score_result = scorer.score(clean_result.cleaned)

    if args.json:
        pipe_output = {
            "clean_result": clean_result.to_dict(),
            "score_result": score_result.to_dict(),
        }
        _output_result(json.dumps(pipe_output, ensure_ascii=False, indent=2), args.output)
        return 0

    # 格式化输出 / Format output
    output_parts: list[str] = []
    output_parts.append(colorize("=" * 60, Style.DIM))
    output_parts.append(colorize("  LLMClean 管道模式 / Pipe Mode", Style.BOLD))
    output_parts.append(colorize("=" * 60, Style.DIM))

    # 清洗统计 / Clean stats
    stats = clean_result.stats
    output_parts.append("")
    output_parts.append(colorize("  清洗统计 / Clean Stats:", Style.BRIGHT_BLUE))
    output_parts.append(f"    缩减率: {stats.reduction_ratio:.1%}")
    output_parts.append(f"    移除: {stats.removed_think_tags}标签, {stats.removed_filler_words}填充词, {stats.removed_duplicates}重复")

    # 评分 / Score
    score_color = Style.BRIGHT_GREEN
    if score_result.overall < 60:
        score_color = Style.BRIGHT_RED
    elif score_result.overall < 80:
        score_color = Style.BRIGHT_YELLOW

    output_parts.append("")
    output_parts.append(
        f"  评分 / Score: {colorize(f'{score_result.overall:.1f}/100', Style.BOLD, score_color)}"
    )

    # 清洗后文本 / Cleaned text
    output_parts.append("")
    output_parts.append(colorize("  清洗后文本 / Cleaned Text:", Style.BRIGHT_BLUE))
    output_parts.append(colorize("-" * 60, Style.DIM))
    output_parts.append(clean_result.cleaned)
    output_parts.append(colorize("-" * 60, Style.DIM))

    _output_result("\n".join(output_parts), args.output)
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI主入口 / CLI main entry point.

    Args:
        argv: 命令行参数列表，为None时使用sys.argv / CLI argument list, uses sys.argv if None

    Returns:
        退出码 / Exit code
    """
    # 禁用彩色输出的全局设置 / Global setting to disable color output
    if "--no-color" in (argv or sys.argv[1:]):
        os_no_color_override = True
    else:
        os_no_color_override = False

    parser = _create_parser()
    args = parser.parse_args(argv)

    # 如果没有指定子命令，显示帮助
    if not args.command:
        parser.print_help()
        return 0

    # 设置NO_COLOR环境变量 / Set NO_COLOR environment variable
    if hasattr(args, "no_color") and args.no_color:
        import os
        os.environ["NO_COLOR"] = "1"

    # 分发到子命令 / Dispatch to subcommands
    command_handlers = {
        "clean": _cmd_clean,
        "extract": _cmd_extract,
        "format": _cmd_format,
        "score": _cmd_score,
        "pipe": _cmd_pipe,
    }

    handler = command_handlers.get(args.command)
    if handler is None:
        parser.print_help()
        return 1

    try:
        return handler(args)
    except KeyboardInterrupt:
        _print_error("\n操作已取消 / Operation cancelled")
        return 130
    except Exception as e:
        _print_error(f"发生错误: {e}\nAn error occurred: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
