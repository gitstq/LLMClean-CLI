"""
LLMClean-CLI - 工具函数 / Utility Functions

本模块提供LLMClean-CLI中使用的通用工具函数，包括ANSI颜色输出、
文件读写、统计计算和编码检测等功能。

This module provides common utility functions used in LLMClean-CLI, including
ANSI color output, file I/O, statistical calculations, and encoding detection.
"""

from __future__ import annotations

import json
import os
import re
import sys
import unicodedata
from typing import Any


__all__ = [
    # ANSI颜色 / ANSI Colors
    "Style",
    "colorize",
    "strip_ansi",
    # 文件操作 / File Operations
    "read_file",
    "write_file",
    "read_stdin",
    "detect_encoding",
    # 统计计算 / Statistical Calculations
    "count_chars",
    "count_lines",
    "count_words",
    "count_words_zh",
    "calculate_ratio",
    "clamp",
    # 文本处理 / Text Processing
    "safe_regex_replace",
    "truncate_text",
    "normalize_newlines",
]


# ============================================================
# ANSI 颜色输出 / ANSI Color Output
# ============================================================

class Style:
    """ANSI颜色样式类 / ANSI color style class.

    提供终端彩色输出的常量和工具方法。
    Provides constants and utility methods for terminal color output.
    """
    # 前景色 / Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    BRIGHT_BLACK = "\033[90m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"

    # 背景色 / Background colors
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"

    # 样式 / Styles
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    ITALIC = "\033[3m"
    UNDERLINE = "\033[4m"
    BLINK = "\033[5m"
    REVERSE = "\033[7m"
    HIDDEN = "\033[8m"

    @staticmethod
    def supports_color() -> bool:
        """检测终端是否支持彩色输出 / Detect if terminal supports color output.

        Returns:
            是否支持彩色 / Whether color is supported
        """
        if os.environ.get("NO_COLOR"):
            return False
        if os.environ.get("FORCE_COLOR"):
            return True
        if not hasattr(sys.stdout, "isatty"):
            return False
        if not sys.stdout.isatty():
            return False
        # Windows 10+ 支持 ANSI 颜色
        if sys.platform == "win32":
            return os.environ.get("ANSICON") is not None or "WT_SESSION" in os.environ
        return True


def colorize(text: str, *styles: str) -> str:
    """为文本添加ANSI颜色样式 / Add ANSI color styles to text.

    Args:
        text: 要着色的文本 / Text to colorize
        *styles: ANSI样式代码 / ANSI style codes

    Returns:
        着色后的文本 / Colorized text
    """
    if not Style.supports_color():
        return text
    return "".join(styles) + text + Style.RESET


def strip_ansi(text: str) -> str:
    """移除文本中的ANSI转义码 / Remove ANSI escape codes from text.

    Args:
        text: 包含ANSI码的文本 / Text containing ANSI codes

    Returns:
        纯文本 / Plain text
    """
    return re.sub(r"\033\[[0-9;]*m", "", text)


# ============================================================
# 文件操作 / File Operations
# ============================================================

def detect_encoding(file_path: str) -> str:
    """检测文件编码 / Detect file encoding.

    使用BOM标记和启发式方法检测文件编码。
    Uses BOM markers and heuristic methods to detect file encoding.

    Args:
        file_path: 文件路径 / File path

    Returns:
        检测到的编码名称 / Detected encoding name
    """
    try:
        with open(file_path, "rb") as f:
            raw = f.read(4)

        if raw[:3] == b"\xef\xbb\xbf":
            return "utf-8-sig"
        if raw[:2] == b"\xff\xfe":
            return "utf-16-le"
        if raw[:2] == b"\xfe\xff":
            return "utf-16-be"
        if raw[:4] == b"\xff\xfe\x00\x00":
            return "utf-32-le"
        if raw[:4] == b"\x00\x00\xfe\xff":
            return "utf-32-be"

        # 尝试用UTF-8解码
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                f.read()
            return "utf-8"
        except UnicodeDecodeError:
            return "gbk"
    except (IOError, OSError):
        return "utf-8"


def read_file(file_path: str, encoding: str | None = None) -> str:
    """读取文件内容 / Read file content.

    Args:
        file_path: 文件路径 / File path
        encoding: 指定编码，为None时自动检测 / Specified encoding, auto-detect if None

    Returns:
        文件内容字符串 / File content string

    Raises:
        FileNotFoundError: 文件不存在 / File not found
        IOError: 读取失败 / Read failure
    """
    if encoding is None:
        encoding = detect_encoding(file_path)
    with open(file_path, "r", encoding=encoding, errors="replace") as f:
        return f.read()


def write_file(file_path: str, content: str, encoding: str = "utf-8") -> None:
    """写入文件内容 / Write file content.

    Args:
        file_path: 文件路径 / File path
        content: 要写入的内容 / Content to write
        encoding: 编码格式 / Encoding format

    Raises:
        IOError: 写入失败 / Write failure
    """
    directory = os.path.dirname(file_path)
    if directory and not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)
    with open(file_path, "w", encoding=encoding) as f:
        f.write(content)


def read_stdin() -> str:
    """从标准输入读取内容 / Read content from standard input.

    Returns:
        标准输入内容 / Standard input content
    """
    return sys.stdin.read()


# ============================================================
# 统计计算 / Statistical Calculations
# ============================================================

def count_chars(text: str) -> int:
    """计算字符数（不含空白）/ Count characters (excluding whitespace).

    Args:
        text: 输入文本 / Input text

    Returns:
        非空白字符数 / Non-whitespace character count
    """
    return len(text.replace(" ", "").replace("\n", "").replace("\t", "").replace("\r", ""))


def count_lines(text: str) -> int:
    """计算行数 / Count lines.

    Args:
        text: 输入文本 / Input text

    Returns:
        行数 / Line count
    """
    if not text:
        return 0
    return len(text.splitlines())


def count_words(text: str) -> int:
    """计算英文单词数 / Count English words.

    Args:
        text: 输入文本 / Input text

    Returns:
        单词数 / Word count
    """
    return len(text.split())


def count_words_zh(text: str) -> int:
    """计算中文字符数 / Count Chinese characters.

    Args:
        text: 输入文本 / Input text

    Returns:
        中文字符数 / Chinese character count
    """
    count = 0
    for char in text:
        if unicodedata.category(char).startswith("Lo"):
            cp = ord(char)
            if (
                (0x4E00 <= cp <= 0x9FFF)
                or (0x3400 <= cp <= 0x4DBF)
                or (0x20000 <= cp <= 0x2A6DF)
                or (0x2A700 <= cp <= 0x2B73F)
                or (0x2B740 <= cp <= 0x2B81F)
                or (0x2B820 <= cp <= 0x2CEAF)
                or (0xF900 <= cp <= 0xFAFF)
                or (0x2F800 <= cp <= 0x2FA1F)
            ):
                count += 1
    return count


def calculate_ratio(part: int, total: int) -> float:
    """计算比率 / Calculate ratio.

    Args:
        part: 部分值 / Partial value
        total: 总值 / Total value

    Returns:
        比率（0.0-1.0），total为0时返回0.0 / Ratio (0.0-1.0), returns 0.0 if total is 0
    """
    if total == 0:
        return 0.0
    return part / total


def clamp(value: float, min_val: float = 0.0, max_val: float = 100.0) -> float:
    """将数值限制在指定范围内 / Clamp value to specified range.

    Args:
        value: 输入值 / Input value
        min_val: 最小值 / Minimum value
        max_val: 最大值 / Maximum value

    Returns:
        限制后的值 / Clamped value
    """
    return max(min_val, min(max_val, value))


# ============================================================
# 文本处理 / Text Processing
# ============================================================

def safe_regex_replace(
    text: str,
    pattern: str,
    replacement: str = "",
    flags: int = 0,
    max_replacements: int = 0,
) -> str:
    """安全的正则替换 / Safe regex replacement.

    Args:
        text: 输入文本 / Input text
        pattern: 正则表达式模式 / Regex pattern
        replacement: 替换字符串 / Replacement string
        flags: 正则标志 / Regex flags
        max_replacements: 最大替换次数，0为不限 / Max replacements, 0 for unlimited

    Returns:
        替换后的文本 / Replaced text
    """
    try:
        if max_replacements > 0:
            return re.sub(pattern, replacement, text, count=max_replacements, flags=flags)
        return re.sub(pattern, replacement, text, flags=flags)
    except re.error:
        return text


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """截断文本 / Truncate text.

    Args:
        text: 输入文本 / Input text
        max_length: 最大长度 / Maximum length
        suffix: 截断后缀 / Truncation suffix

    Returns:
        截断后的文本 / Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def normalize_newlines(text: str) -> str:
    """标准化换行符为Unix风格 / Normalize newlines to Unix style.

    Args:
        text: 输入文本 / Input text

    Returns:
        标准化后的文本 / Normalized text
    """
    return text.replace("\r\n", "\n").replace("\r", "\n")
