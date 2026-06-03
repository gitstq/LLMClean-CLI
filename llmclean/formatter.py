"""
LLMClean-CLI - 格式标准化引擎 / Format Standardization Engine

本模块实现了输出格式的转换和标准化功能，包括JSON美化、Markdown标准化、
代码块语言检测和格式转换等。

This module implements output format conversion and standardization, including
JSON beautification, Markdown standardization, code block language detection,
and format conversion.
"""

from __future__ import annotations

import json
import re
from typing import Any

from .models import FormatResult, OutputFormat
from .presets import CODE_BLOCK_LANGUAGES


__all__ = [
    "Formatter",
]


class Formatter:
    """格式标准化引擎 / Format Standardization Engine.

    支持多种输出格式之间的转换和标准化处理。
    Supports conversion and standardization between multiple output formats.

    Examples:
        >>> formatter = Formatter()
        >>> result = formatter.format('{"key": "value"}', OutputFormat.JSON)
        >>> print(result.content)
    """

    def __init__(self) -> None:
        """初始化格式化引擎 / Initialize formatting engine."""
        pass

    def format(
        self,
        text: str,
        target_format: OutputFormat = OutputFormat.MARKDOWN,
        source_format: OutputFormat | None = None,
    ) -> FormatResult:
        """格式化文本 / Format text.

        将输入文本转换为目标格式。
        Converts input text to the target format.

        Args:
            text: 输入文本 / Input text
            target_format: 目标格式 / Target format
            source_format: 源格式（自动检测）/ Source format (auto-detect)

        Returns:
            格式化结果对象 / Format result object
        """
        if source_format is None:
            source_format = self._detect_format(text)

        try:
            if target_format == OutputFormat.JSON:
                content = self._to_json(text, source_format)
            elif target_format == OutputFormat.MARKDOWN:
                content = self._to_markdown(text, source_format)
            elif target_format == OutputFormat.PLAIN:
                content = self._to_plain(text, source_format)
            elif target_format == OutputFormat.HTML:
                content = self._to_html(text, source_format)
            else:
                content = text

            return FormatResult(
                content=content,
                format_type=target_format,
                original_format=source_format,
                success=True,
            )
        except Exception as e:
            return FormatResult(
                content=text,
                format_type=target_format,
                original_format=source_format,
                success=False,
                error_message=str(e),
            )

    def beautify_json(self, text: str, indent: int = 2) -> FormatResult:
        """美化JSON / Beautify JSON.

        对JSON文本进行格式化美化。
        Formats and beautifies JSON text.

        Args:
            text: JSON文本 / JSON text
            indent: 缩进空格数 / Number of spaces for indentation

        Returns:
            格式化结果对象 / Format result object
        """
        try:
            # 尝试提取JSON内容
            json_content = self._extract_json_from_text(text)
            parsed = json.loads(json_content)
            beautified = json.dumps(parsed, ensure_ascii=False, indent=indent)
            return FormatResult(
                content=beautified,
                format_type=OutputFormat.JSON,
                original_format=OutputFormat.JSON,
                success=True,
            )
        except (json.JSONDecodeError, ValueError) as e:
            return FormatResult(
                content=text,
                format_type=OutputFormat.JSON,
                original_format=OutputFormat.JSON,
                success=False,
                error_message=f"JSON解析失败: {e}\nJSON parse error: {e}",
            )

    def validate_json(self, text: str) -> tuple[bool, str]:
        """验证JSON / Validate JSON.

        验证文本是否为有效的JSON格式。
        Validates whether text is valid JSON format.

        Args:
            text: 要验证的文本 / Text to validate

        Returns:
            元组：(是否有效, 错误信息) / Tuple: (is_valid, error_message)
        """
        try:
            json_content = self._extract_json_from_text(text)
            json.loads(json_content)
            return True, ""
        except json.JSONDecodeError as e:
            return False, f"JSON解析错误: {e}\nJSON parse error: {e}"

    def standardize_markdown(self, text: str) -> FormatResult:
        """标准化Markdown / Standardize Markdown.

        对Markdown文本进行标准化处理，包括标题层级、列表格式、代码块语言标注等。
        Standardizes Markdown text, including heading levels, list formats,
        code block language annotations, etc.

        Args:
            text: Markdown文本 / Markdown text

        Returns:
            格式化结果对象 / Format result object
        """
        try:
            result = text

            # 1. 标准化标题（确保#后有空格）
            result = re.sub(r"^(#{1,6})([^ #\n])", r"\1 \2", result, flags=re.MULTILINE)

            # 2. 标准化列表格式（统一使用 - ）
            result = re.sub(r"^\*\s+", "- ", result, flags=re.MULTILINE)

            # 3. 为代码块添加语言标注
            result = self._annotate_code_blocks(result)

            # 4. 标准化空行（标题前后确保有空行）
            result = re.sub(r"([^\n])\n(#{1,6}\s)", r"\1\n\n\2", result)
            result = re.sub(r"(#{1,6}\s[^\n]+)\n([^\n#])", r"\1\n\n\2", result)

            # 5. 标准化粗体/斜体
            result = re.sub(r"__(.+?)__", r"**\1**", result)
            result = re.sub(r"_(.+?)_", r"*\1*", result)

            return FormatResult(
                content=result,
                format_type=OutputFormat.MARKDOWN,
                original_format=OutputFormat.MARKDOWN,
                success=True,
            )
        except Exception as e:
            return FormatResult(
                content=text,
                format_type=OutputFormat.MARKDOWN,
                original_format=OutputFormat.MARKDOWN,
                success=False,
                error_message=str(e),
            )

    def detect_code_language(self, code: str) -> str:
        """检测代码语言 / Detect code language.

        通过特征匹配自动检测代码的编程语言。
        Automatically detects the programming language of code through feature matching.

        Args:
            text: 代码文本 / Code text

        Returns:
            语言名称（小写）/ Language name (lowercase)
        """
        scores: dict[str, int] = {}

        for lang, features in CODE_BLOCK_LANGUAGES.items():
            score = 0
            for feature in features:
                if feature in code:
                    score += 1
            if score > 0:
                scores[lang] = score

        if not scores:
            return "unknown"

        # 返回得分最高的语言
        return max(scores, key=scores.get)  # type: ignore[arg-type]

    def _detect_format(self, text: str) -> OutputFormat:
        """检测文本格式 / Detect text format.

        通过启发式方法自动检测文本的格式类型。
        Automatically detects the format type of text through heuristic methods.

        Args:
            text: 输入文本 / Input text

        Returns:
            检测到的格式 / Detected format
        """
        stripped = text.strip()

        # 检测JSON
        if (stripped.startswith("{") and stripped.endswith("}")) or \
           (stripped.startswith("[") and stripped.endswith("]")):
            try:
                json.loads(stripped)
                return OutputFormat.JSON
            except (json.JSONDecodeError, ValueError):
                pass

        # 检测HTML
        if re.search(r"<(!DOCTYPE|html|head|body|div|p|h[1-6])", stripped, re.IGNORECASE):
            return OutputFormat.HTML

        # 检测Markdown
        md_indicators = 0
        if re.search(r"^#{1,6}\s+", stripped, re.MULTILINE):
            md_indicators += 2
        if re.search(r"```", stripped):
            md_indicators += 2
        if re.search(r"^\s*[-*]\s+", stripped, re.MULTILINE):
            md_indicators += 1
        if re.search(r"\[.+\]\(.+\)", stripped):
            md_indicators += 1
        if re.search(r"^\s*>\s+", stripped, re.MULTILINE):
            md_indicators += 1
        if re.search(r"\*\*.+?\*\*", stripped):
            md_indicators += 1
        if re.search(r"\*.+?\*", stripped):
            md_indicators += 1
        if re.search(r"^\|.+\|$", stripped, re.MULTILINE):
            md_indicators += 1

        if md_indicators >= 2:
            return OutputFormat.MARKDOWN

        return OutputFormat.PLAIN

    def _to_json(self, text: str, source_format: OutputFormat) -> str:
        """转换为JSON格式 / Convert to JSON format.

        Args:
            text: 输入文本 / Input text
            source_format: 源格式 / Source format

        Returns:
            JSON格式字符串 / JSON format string
        """
        if source_format == OutputFormat.JSON:
            parsed = json.loads(self._extract_json_from_text(text))
            return json.dumps(parsed, ensure_ascii=False, indent=2)
        elif source_format == OutputFormat.MARKDOWN:
            return json.dumps({"markdown": text}, ensure_ascii=False, indent=2)
        elif source_format == OutputFormat.HTML:
            return json.dumps({"html": text}, ensure_ascii=False, indent=2)
        else:
            return json.dumps({"text": text}, ensure_ascii=False, indent=2)

    def _to_markdown(self, text: str, source_format: OutputFormat) -> str:
        """转换为Markdown格式 / Convert to Markdown format.

        Args:
            text: 输入文本 / Input text
            source_format: 源格式 / Source format

        Returns:
            Markdown格式字符串 / Markdown format string
        """
        if source_format == OutputFormat.JSON:
            try:
                parsed = json.loads(self._extract_json_from_text(text))
                return self._json_to_markdown(parsed)
            except (json.JSONDecodeError, ValueError):
                return text
        elif source_format == OutputFormat.HTML:
            # 简单的HTML到Markdown转换
            result = text
            result = re.sub(r"<h([1-6])[^>]*>(.*?)</h\1>", lambda m: "#" * int(m.group(1)) + " " + m.group(2), result, flags=re.DOTALL)
            result = re.sub(r"<p[^>]*>(.*?)</p>", r"\1\n", result, flags=re.DOTALL)
            result = re.sub(r"<strong[^>]*>(.*?)</strong>", r"**\1**", result, flags=re.DOTALL)
            result = re.sub(r"<em[^>]*>(.*?)</em>", r"*\1*", result, flags=re.DOTALL)
            result = re.sub(r"<code[^>]*>(.*?)</code>", r"`\1`", result, flags=re.DOTALL)
            result = re.sub(r"<br\s*/?>", "\n", result)
            result = re.sub(r"<[^>]+>", "", result)
            return result.strip()
        else:
            return text

    def _to_plain(self, text: str, source_format: OutputFormat) -> str:
        """转换为纯文本格式 / Convert to plain text format.

        Args:
            text: 输入文本 / Input text
            source_format: 源格式 / Source format

        Returns:
            纯文本字符串 / Plain text string
        """
        if source_format == OutputFormat.JSON:
            try:
                parsed = json.loads(self._extract_json_from_text(text))
                return self._json_to_plain(parsed)
            except (json.JSONDecodeError, ValueError):
                return text
        elif source_format == OutputFormat.MARKDOWN:
            result = text
            result = re.sub(r"^#{1,6}\s+", "", result, flags=re.MULTILINE)
            result = re.sub(r"\*\*(.+?)\*\*", r"\1", result)
            result = re.sub(r"\*(.+?)\*", r"\1", result)
            result = re.sub(r"`(.+?)`", r"\1", result)
            result = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", result)
            result = re.sub(r"^\s*[-*]\s+", "- ", result, flags=re.MULTILINE)
            result = re.sub(r"```[\w]*\n?", "", result)
            return result
        elif source_format == OutputFormat.HTML:
            result = re.sub(r"<[^>]+>", "", text)
            result = re.sub(r"&nbsp;", " ", result)
            result = re.sub(r"&amp;", "&", result)
            result = re.sub(r"&lt;", "<", result)
            result = re.sub(r"&gt;", ">", result)
            result = re.sub(r"&quot;", '"', result)
            return re.sub(r"\s+", " ", result).strip()
        else:
            return text

    def _to_html(self, text: str, source_format: OutputFormat) -> str:
        """转换为HTML格式 / Convert to HTML format.

        Args:
            text: 输入文本 / Input text
            source_format: 源格式 / Source format

        Returns:
            HTML格式字符串 / HTML format string
        """
        if source_format == OutputFormat.MARKDOWN:
            lines = text.split("\n")
            html_lines: list[str] = ["<div>"]
            in_code_block = False
            in_list = False

            for line in lines:
                stripped = line.strip()

                if stripped.startswith("```"):
                    if in_code_block:
                        html_lines.append("</code></pre>")
                        in_code_block = False
                    else:
                        html_lines.append("<pre><code>")
                        in_code_block = True
                    continue

                if in_code_block:
                    html_lines.append(f"{stripped}\n")
                    continue

                if re.match(r"^#{1,6}\s+", stripped):
                    if in_list:
                        html_lines.append("</ul>")
                        in_list = False
                    level = len(re.match(r"^(#{1,6})", stripped).group(1))
                    content = re.sub(r"^#{1,6}\s+", "", stripped)
                    html_lines.append(f"<h{level}>{content}</h{level}>")
                elif stripped.startswith("- ") or stripped.startswith("* "):
                    if not in_list:
                        html_lines.append("<ul>")
                        in_list = True
                    content = re.sub(r"^[-*]\s+", "", stripped)
                    html_lines.append(f"<li>{content}</li>")
                elif re.match(r"^\d+[.)]\s+", stripped):
                    if not in_list:
                        html_lines.append("<ol>")
                        in_list = True
                    content = re.sub(r"^\d+[.)]\s+", "", stripped)
                    html_lines.append(f"<li>{content}</li>")
                else:
                    if in_list:
                        html_lines.append("</ul>")
                        in_list = False
                    if stripped:
                        html_lines.append(f"<p>{stripped}</p>")

            if in_list:
                html_lines.append("</ul>")
            html_lines.append("</div>")
            return "\n".join(html_lines)
        elif source_format == OutputFormat.JSON:
            try:
                parsed = json.loads(self._extract_json_from_text(text))
                pretty = json.dumps(parsed, ensure_ascii=False, indent=2)
                escaped = pretty.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                return f"<pre><code>{escaped}</code></pre>"
            except (json.JSONDecodeError, ValueError):
                escaped = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                return f"<pre><code>{escaped}</code></pre>"
        else:
            escaped = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            return f"<pre><code>{escaped}</code></pre>"

    def _annotate_code_blocks(self, text: str) -> str:
        """为代码块添加语言标注 / Annotate code blocks with language.

        Args:
            text: 输入文本 / Input text

        Returns:
            处理后的文本 / Processed text
        """
        def _replace_block(match: re.Match[str]) -> str:
            lang = match.group(1).strip()
            code = match.group(2)
            if not lang:
                detected = self.detect_code_language(code)
                if detected != "unknown":
                    return f"```{detected}\n{code}```"
            return match.group(0)

        return re.sub(r"```(\w*)\s*\n(.*?)```", _replace_block, text, flags=re.DOTALL)

    def _extract_json_from_text(self, text: str) -> str:
        """从文本中提取JSON内容 / Extract JSON content from text.

        Args:
            text: 输入文本 / Input text

        Returns:
            JSON字符串 / JSON string
        """
        stripped = text.strip()

        # 如果已经是纯JSON
        if (stripped.startswith("{") and stripped.endswith("}")) or \
           (stripped.startswith("[") and stripped.endswith("]")):
            return stripped

        # 尝试从代码块中提取
        match = re.search(r"```(?:json)?\s*\n(.*?)```", text, re.DOTALL)
        if match:
            return match.group(1).strip()

        # 尝试找到第一个 { 或 [
        for start_char, end_char in [("{", "}"), ("[", "]")]:
            start = stripped.find(start_char)
            if start >= 0:
                end = stripped.rfind(end_char)
                if end > start:
                    return stripped[start:end + 1]

        return stripped

    def _json_to_markdown(self, data: Any, depth: int = 0) -> str:
        """将JSON数据转换为Markdown / Convert JSON data to Markdown.

        Args:
            data: JSON数据 / JSON data
            depth: 当前深度（用于递归）/ Current depth (for recursion)

        Returns:
            Markdown格式字符串 / Markdown format string
        """
        lines: list[str] = []
        indent = "  " * depth

        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, (dict, list)):
                    lines.append(f"{indent}**{key}:**")
                    lines.append(self._json_to_markdown(value, depth + 1))
                else:
                    lines.append(f"{indent}- **{key}:** {value}")
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, (dict, list)):
                    lines.append(self._json_to_markdown(item, depth))
                else:
                    lines.append(f"{indent}- {item}")
        else:
            lines.append(f"{indent}{data}")

        return "\n".join(lines)

    def _json_to_plain(self, data: Any, depth: int = 0) -> str:
        """将JSON数据转换为纯文本 / Convert JSON data to plain text.

        Args:
            data: JSON数据 / JSON data
            depth: 当前深度 / Current depth

        Returns:
            纯文本字符串 / Plain text string
        """
        lines: list[str] = []
        indent = "  " * depth

        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, (dict, list)):
                    lines.append(f"{indent}{key}:")
                    lines.append(self._json_to_plain(value, depth + 1))
                else:
                    lines.append(f"{indent}{key}: {value}")
        elif isinstance(data, list):
            for item in data:
                lines.append(f"{indent}- {item}")
        else:
            lines.append(f"{indent}{data}")

        return "\n".join(lines)
