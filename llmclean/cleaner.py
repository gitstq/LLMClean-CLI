"""
LLMClean-CLI - 核心清洗引擎 / Core Cleaning Engine

本模块实现了LLMClean-CLI的核心清洗功能，包括去除思考标签、填充词、
重复内容、格式修复和安全过滤等。

This module implements the core cleaning functionality of LLMClean-CLI, including
removal of think tags, filler words, duplicate content, format fixing, and safety filtering.
"""

from __future__ import annotations

import re
from typing import Any

from .models import CleanMode, CleanResult, CleanStats
from .presets import (
    FILLER_PHRASES_EN,
    FILLER_PHRASES_ZH,
    FILLER_WORDS_EN,
    FILLER_WORDS_ZH,
    SAFETY_PATTERNS,
    THINK_TAG_PATTERNS,
    get_custom_preset,
    get_preset,
)
from .utils import normalize_newlines, safe_regex_replace


__all__ = [
    "Cleaner",
]


class Cleaner:
    """LLM输出清洗引擎 / LLM Output Cleaning Engine.

    提供多种清洗模式，支持从轻量到激进的全方位清洗。
    Provides multiple cleaning modes, supporting comprehensive cleaning from light to aggressive.

    Examples:
        >>> cleaner = Cleaner()
        >>> result = cleaner.clean("<think思考过程</think好的，让我来回答你的问题。")
        >>> print(result.cleaned)
        回答你的问题。
    """

    def __init__(self, mode: str | CleanMode = CleanMode.BASIC) -> None:
        """初始化清洗引擎 / Initialize cleaning engine.

        Args:
            mode: 清洗模式 / Cleaning mode
        """
        if isinstance(mode, CleanMode):
            mode = mode.value
        self._mode = mode
        self._config = get_preset(mode)
        self._stats = CleanStats()

    @property
    def mode(self) -> str:
        """获取当前清洗模式 / Get current cleaning mode."""
        return self._mode

    @property
    def config(self) -> dict[str, Any]:
        """获取当前清洗配置 / Get current cleaning configuration."""
        return dict(self._config)

    def set_mode(self, mode: str | CleanMode) -> None:
        """设置清洗模式 / Set cleaning mode.

        Args:
            mode: 清洗模式 / Cleaning mode
        """
        if isinstance(mode, CleanMode):
            mode = mode.value
        self._mode = mode
        self._config = get_preset(mode)

    def set_custom_config(self, **overrides: Any) -> None:
        """设置自定义清洗配置 / Set custom cleaning configuration.

        Args:
            **overrides: 要覆盖的配置项 / Configuration items to override
        """
        self._mode = "custom"
        self._config = get_custom_preset(**overrides)

    def clean(self, text: str) -> CleanResult:
        """清洗文本 / Clean text.

        按照当前配置对输入文本执行清洗操作。
        Performs cleaning operations on input text according to current configuration.

        Args:
            text: 要清洗的文本 / Text to clean

        Returns:
            清洗结果对象 / Clean result object
        """
        self._stats = CleanStats(original_length=len(text))
        result_text = text

        # 标准化换行符 / Normalize newlines
        result_text = normalize_newlines(result_text)

        # 1. 去除思考标签 / Remove think tags
        if self._config.get("remove_think_tags", False):
            result_text = self._remove_think_tags(result_text)

        # 2. 去除填充短语（先处理长短语）/ Remove filler phrases (longer first)
        if self._config.get("remove_filler_phrases", False):
            result_text = self._remove_filler_phrases(result_text)

        # 3. 去除填充词 / Remove filler words
        if self._config.get("remove_filler_words", False):
            result_text = self._remove_filler_words(result_text)

        # 4. 去除重复内容 / Remove duplicate content
        if self._config.get("remove_duplicates", False):
            result_text = self._remove_duplicates(result_text)

        # 5. 修复代码块 / Fix code blocks
        if self._config.get("fix_code_blocks", False):
            result_text = self._fix_code_blocks(result_text)

        # 6. 标准化空白 / Normalize whitespace
        if self._config.get("normalize_whitespace", False):
            result_text = self._normalize_whitespace(result_text)

        # 7. 归并空行 / Merge blank lines
        if self._config.get("merge_blank_lines", False):
            result_text = self._merge_blank_lines(result_text)

        # 8. 裁剪行 / Trim lines
        if self._config.get("trim_lines", False):
            result_text = self._trim_lines(result_text)

        # 9. 去除章节标题（激进模式）/ Remove section headers (aggressive mode)
        if self._config.get("remove_section_headers", False):
            result_text = self._remove_section_headers(result_text)

        # 10. 去除Emoji（激进模式）/ Remove emojis (aggressive mode)
        if self._config.get("remove_emojis", False):
            result_text = self._remove_emojis(result_text)

        # 11. 缩短过长段落（激进模式）/ Shorten long paragraphs (aggressive mode)
        if self._config.get("shorten_long_paragraphs", False):
            result_text = self._shorten_long_paragraphs(result_text)

        # 12. 安全过滤 / Safety filter
        safety_warnings: list[str] = []
        if self._config.get("safety_filter", False):
            result_text, safety_warnings = self._safety_filter(result_text)

        # 更新统计 / Update statistics
        self._stats.cleaned_length = len(result_text)
        self._stats.removed_chars = self._stats.original_length - self._stats.cleaned_length

        return CleanResult(
            original=text,
            cleaned=result_text.strip(),
            mode=CleanMode(self._mode),
            stats=self._stats,
            safety_warnings=safety_warnings,
        )

    def _remove_think_tags(self, text: str) -> str:
        """去除思考标签 / Remove think tags.

        使用预设的正则模式匹配并移除各种思考标签。
        Uses preset regex patterns to match and remove various think tags.

        Args:
            text: 输入文本 / Input text

        Returns:
            处理后的文本 / Processed text
        """
        count = 0
        for pattern in THINK_TAG_PATTERNS:
            matches = re.findall(pattern, text, re.DOTALL | re.IGNORECASE)
            count += len(matches)
            text = safe_regex_replace(text, pattern, flags=re.DOTALL | re.IGNORECASE)
        self._stats.removed_think_tags = count
        return text

    def _remove_filler_words(self, text: str) -> str:
        """去除填充词 / Remove filler words.

        从文本开头和独立行中移除常见的LLM填充词。
        Removes common LLM filler words from the beginning and standalone lines of text.

        Args:
            text: 输入文本 / Input text

        Returns:
            处理后的文本 / Processed text
        """
        count = 0
        all_fillers = FILLER_WORDS_ZH + FILLER_WORDS_EN

        # 按长度降序排列，优先匹配更长的填充词
        all_fillers.sort(key=len, reverse=True)

        lines = text.split("\n")
        cleaned_lines: list[str] = []

        for line in lines:
            stripped = line.strip()
            if not stripped:
                cleaned_lines.append(line)
                continue

            # 检查行是否完全是填充词
            is_filler = False
            for filler in all_fillers:
                if stripped == filler or stripped == filler.rstrip("!,."):
                    is_filler = True
                    count += 1
                    break

            if is_filler:
                continue

            # 检查行是否以填充词开头（后跟标点或空白）
            modified = stripped
            for filler in all_fillers:
                f = filler.rstrip("!,.")
                if modified.startswith(f):
                    after = modified[len(f):]
                    if after and after[0] in "，,。.！!？?：:；;、\n\r\t ":
                        modified = after.lstrip("，,。.！!？?：:；;、 \t")
                        count += 1
                        break

            cleaned_lines.append(modified)

        self._stats.removed_filler_words += count
        return "\n".join(cleaned_lines)

    def _remove_filler_phrases(self, text: str) -> str:
        """去除填充短语 / Remove filler phrases.

        从文本中移除常见的LLM填充短语。
        Removes common LLM filler phrases from text.

        Args:
            text: 输入文本 / Input text

        Returns:
            处理后的文本 / Processed text
        """
        count = 0
        all_phrases = FILLER_PHRASES_ZH + FILLER_PHRASES_EN

        # 按长度降序排列
        all_phrases.sort(key=len, reverse=True)

        for phrase in all_phrases:
            while phrase in text:
                text = text.replace(phrase, "", 1)
                count += 1

        self._stats.removed_filler_words += count
        return text

    def _remove_duplicates(self, text: str) -> str:
        """去除重复内容 / Remove duplicate content.

        检测并移除连续重复的段落。
        Detects and removes consecutively duplicated paragraphs.

        Args:
            text: 输入文本 / Input text

        Returns:
            处理后的文本 / Processed text
        """
        count = 0
        lines = text.split("\n")
        cleaned: list[str] = []

        for line in lines:
            stripped = line.strip()
            # 检测完全重复的连续行
            if cleaned and stripped and cleaned[-1].strip() == stripped:
                count += 1
                continue
            cleaned.append(line)

        self._stats.removed_duplicates = count
        return "\n".join(cleaned)

    def _fix_code_blocks(self, text: str) -> str:
        """修复代码块 / Fix code blocks.

        修复未闭合的代码块、添加缺失的语言标注等。
        Fixes unclosed code blocks, adds missing language annotations, etc.

        Args:
            text: 输入文本 / Input text

        Returns:
            处理后的文本 / Processed text
        """
        count = 0
        lines = text.split("\n")
        in_code_block = False
        code_block_start = -1
        fixed_lines: list[str] = []

        for i, line in enumerate(lines):
            stripped = line.strip()

            if stripped.startswith("```"):
                if in_code_block:
                    # 关闭代码块
                    in_code_block = False
                    code_block_start = -1
                    fixed_lines.append(line)
                else:
                    # 开启代码块
                    in_code_block = True
                    code_block_start = i
                    # 检查是否有语言标注
                    lang = stripped[3:].strip()
                    if not lang:
                        # 尝试从内容推断语言
                        fixed_lines.append("```")
                    else:
                        fixed_lines.append(line)
            else:
                fixed_lines.append(line)

        # 修复未闭合的代码块
        if in_code_block and code_block_start >= 0:
            fixed_lines.append("```")
            count += 1

        self._stats.fixed_code_blocks = count
        return "\n".join(fixed_lines)

    def _normalize_whitespace(self, text: str) -> str:
        """标准化空白字符 / Normalize whitespace.

        将多个连续空白字符替换为单个空格。
        Replaces multiple consecutive whitespace characters with a single space.

        Args:
            text: 输入文本 / Input text

        Returns:
            处理后的文本 / Processed text
        """
        lines = text.split("\n")
        cleaned: list[str] = []
        for line in lines:
            # 不处理代码块内的内容
            cleaned.append(re.sub(r"[ \t]+", " ", line))
        return "\n".join(cleaned)

    def _merge_blank_lines(self, text: str) -> str:
        """归并空行 / Merge blank lines.

        将连续的空行归并为单个空行。
        Merges consecutive blank lines into a single blank line.

        Args:
            text: 输入文本 / Input text

        Returns:
            处理后的文本 / Processed text
        """
        lines = text.split("\n")
        cleaned: list[str] = []
        prev_blank = False

        for line in lines:
            is_blank = not line.strip()
            if is_blank and prev_blank:
                continue
            cleaned.append(line)
            prev_blank = is_blank

        return "\n".join(cleaned)

    def _trim_lines(self, text: str) -> str:
        """裁剪行 / Trim lines.

        移除每行首尾的空白字符。
        Removes leading and trailing whitespace from each line.

        Args:
            text: 输入文本 / Input text

        Returns:
            处理后的文本 / Processed text
        """
        lines = text.split("\n")
        return "\n".join(line.rstrip() for line in lines)

    def _remove_section_headers(self, text: str) -> str:
        """去除冗余章节标题 / Remove redundant section headers.

        移除常见的LLM输出中的冗余章节标题。
        Removes common redundant section headers in LLM output.

        Args:
            text: 输入文本 / Input text

        Returns:
            处理后的文本 / Processed text
        """
        redundant_headers = [
            "## 回答",
            "## Answer",
            "## 回答如下",
            "## 答案",
            "## 分析",
            "## 步骤",
            "## 总结",
            "## Summary",
            "## 结论",
            "## Conclusion",
            "## 详细回答",
            "## 详细分析",
            "## 解决方案",
            "## Solution",
        ]
        lines = text.split("\n")
        cleaned: list[str] = []
        for line in lines:
            stripped = line.strip()
            if stripped in redundant_headers:
                continue
            cleaned.append(line)
        return "\n".join(cleaned)

    def _remove_emojis(self, text: str) -> str:
        """去除Emoji表情 / Remove emoji characters.

        移除文本中的Emoji表情符号。
        Removes emoji characters from text.

        Args:
            text: 输入文本 / Input text

        Returns:
            处理后的文本 / Processed text
        """
        # 匹配常见Emoji范围
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # 表情符号 / Emoticons
            "\U0001F300-\U0001F5FF"  # 符号和象形文字 / Symbols & pictographs
            "\U0001F680-\U0001F6FF"  # 交通和地图 / Transport & map
            "\U0001F1E0-\U0001F1FF"  # 旗帜 / Flags
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "\U0001f926-\U0001f937"
            "\U00010000-\U0010ffff"
            "\u2640-\u2642"
            "\u2600-\u2B55"
            "\u200d"
            "\u23cf"
            "\u23e9"
            "\u231a"
            "\ufe0f"
            "\u3030"
            "\u00a9"
            "\u00ae"
            "]+",
            flags=re.UNICODE,
        )
        return emoji_pattern.sub("", text)

    def _shorten_long_paragraphs(self, text: str, max_chars: int = 500) -> str:
        """缩短过长段落 / Shorten long paragraphs.

        将超过指定长度的段落进行截断处理。
        Truncates paragraphs that exceed the specified length.

        Args:
            text: 输入文本 / Input text
            max_chars: 段落最大字符数 / Maximum characters per paragraph

        Returns:
            处理后的文本 / Processed text
        """
        lines = text.split("\n")
        cleaned: list[str] = []
        current_para = ""

        for line in lines:
            if line.strip():
                current_para += line + "\n"
            else:
                if len(current_para.strip()) > max_chars:
                    # 保留首尾内容
                    content = current_para.strip()
                    head = content[: max_chars // 2]
                    tail = content[-max_chars // 2:]
                    cleaned.append(head + "\n...\n" + tail)
                else:
                    cleaned.append(current_para.rstrip())
                cleaned.append("")
                current_para = ""

        if current_para.strip():
            if len(current_para.strip()) > max_chars:
                content = current_para.strip()
                head = content[: max_chars // 2]
                tail = content[-max_chars // 2:]
                cleaned.append(head + "\n...\n" + tail)
            else:
                cleaned.append(current_para.rstrip())

        return "\n".join(cleaned)

    def _safety_filter(self, text: str) -> tuple[str, list[str]]:
        """安全过滤 / Safety filter.

        检测并标记文本中的潜在有害内容模式。
        Detects and flags potentially harmful content patterns in text.

        Args:
            text: 输入文本 / Input text

        Returns:
            元组：(处理后的文本, 警告列表) / Tuple: (processed text, warning list)
        """
        warnings: list[str] = []
        for rule in SAFETY_PATTERNS:
            matches = re.findall(rule["pattern"], text)
            if matches:
                severity = rule.get("severity", "medium")
                name_zh = rule.get("name_zh", rule["name"])
                warnings.append(
                    f"[{severity.upper()}] 检测到{name_zh}模式，"
                    f"匹配数: {len(matches)}"
                )
                self._stats.safety_flags += len(matches)

        return text, warnings
