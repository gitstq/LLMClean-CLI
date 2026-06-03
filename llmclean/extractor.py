"""
LLMClean-CLI - 结构化提取引擎 / Structured Extraction Engine

本模块实现了从LLM输出中智能提取各种结构化内容的功能，包括JSON块、
代码块、Markdown结构、URL链接、列表和表格等。

This module implements intelligent extraction of various structured content from
LLM output, including JSON blocks, code blocks, Markdown structures, URLs, lists, and tables.
"""

from __future__ import annotations

import json
import re
from typing import Any

from .models import ExtractResult, ExtractType
from .utils import safe_regex_replace


__all__ = [
    "Extractor",
]


class Extractor:
    """结构化提取引擎 / Structured Extraction Engine.

    从LLM输出中智能提取JSON、代码、Markdown等结构化内容。
    Intelligently extracts JSON, code, Markdown and other structured content from LLM output.

    Examples:
        >>> extractor = Extractor()
        >>> results = extractor.extract_all('这是代码: ```python\\nprint("hello")\\n```')
        >>> for r in results:
        ...     print(r.extract_type, r.content[:20])
    """

    def __init__(self) -> None:
        """初始化提取引擎 / Initialize extraction engine."""
        pass

    def extract_all(self, text: str) -> list[ExtractResult]:
        """提取所有类型的结构化内容 / Extract all types of structured content.

        Args:
            text: 输入文本 / Input text

        Returns:
            提取结果列表 / List of extraction results
        """
        results: list[ExtractResult] = []
        results.extend(self.extract_json(text))
        results.extend(self.extract_code(text))
        results.extend(self.extract_markdown(text))
        results.extend(self.extract_urls(text))
        results.extend(self.extract_lists(text))
        results.extend(self.extract_tables(text))

        # 按起始位置排序
        results.sort(key=lambda r: r.start_pos)
        return results

    def extract_json(self, text: str) -> list[ExtractResult]:
        """提取JSON块 / Extract JSON blocks.

        从文本中提取有效的JSON内容，支持代码块内和裸JSON格式。
        Extracts valid JSON content from text, supporting both code block and raw JSON formats.

        Args:
            text: 输入文本 / Input text

        Returns:
            JSON提取结果列表 / List of JSON extraction results
        """
        results: list[ExtractResult] = []

        # 1. 提取代码块中的JSON
        code_json_pattern = r"```(?:json)?\s*\n(.*?)```"
        for match in re.finditer(code_json_pattern, text, re.DOTALL):
            content = match.group(1).strip()
            if self._validate_json(content):
                results.append(ExtractResult(
                    extract_type=ExtractType.JSON,
                    content=content,
                    start_pos=match.start(),
                    end_pos=match.end(),
                    confidence=0.95,
                    language="json",
                    metadata={"source": "code_block"},
                ))

        # 2. 提取裸JSON（花括号或方括号包裹）
        if not results:
            # 匹配花括号JSON对象
            brace_pattern = r"\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}"
            for match in re.finditer(brace_pattern, text, re.DOTALL):
                content = match.group().strip()
                if self._validate_json(content):
                    results.append(ExtractResult(
                        extract_type=ExtractType.JSON,
                        content=content,
                        start_pos=match.start(),
                        end_pos=match.end(),
                        confidence=0.8,
                        language="json",
                        metadata={"source": "inline"},
                    ))

            # 匹配方括号JSON数组
            bracket_pattern = r"\[[^\[\]]*(?:\[[^\[\]]*\][^\[\]]*)*\]"
            for match in re.finditer(bracket_pattern, text, re.DOTALL):
                content = match.group().strip()
                if self._validate_json(content):
                    results.append(ExtractResult(
                        extract_type=ExtractType.JSON,
                        content=content,
                        start_pos=match.start(),
                        end_pos=match.end(),
                        confidence=0.8,
                        language="json",
                        metadata={"source": "inline"},
                    ))

        return results

    def extract_code(self, text: str) -> list[ExtractResult]:
        """提取代码块 / Extract code blocks.

        从文本中提取Markdown格式的代码块，支持多语言。
        Extracts Markdown-formatted code blocks from text, supporting multiple languages.

        Args:
            text: 输入文本 / Input text

        Returns:
            代码提取结果列表 / List of code extraction results
        """
        results: list[ExtractResult] = []

        # 匹配Markdown代码块
        code_block_pattern = r"```(\w*)\s*\n(.*?)```"
        for match in re.finditer(code_block_pattern, text, re.DOTALL):
            language = match.group(1).strip() if match.group(1) else "unknown"
            content = match.group(2)

            # 如果已经有JSON提取结果，跳过JSON代码块
            if language.lower() == "json":
                continue

            results.append(ExtractResult(
                extract_type=ExtractType.CODE,
                content=content,
                start_pos=match.start(),
                end_pos=match.end(),
                confidence=0.95,
                language=language,
                metadata={"source": "code_block", "line_count": content.count("\n") + 1},
            ))

        # 匹配行内代码（排除代码块区域）
        # 先收集代码块的位置范围
        code_block_ranges: list[tuple[int, int]] = []
        for match in re.finditer(r"```.*?```", text, re.DOTALL):
            code_block_ranges.append((match.start(), match.end()))

        inline_code_pattern = r"`([^`]+)`"
        for match in re.finditer(inline_code_pattern, text):
            # 跳过代码块内的匹配
            if any(start <= match.start() <= end for start, end in code_block_ranges):
                continue
            content = match.group(1)
            if len(content) > 3:  # 忽略过短的行内代码
                results.append(ExtractResult(
                    extract_type=ExtractType.CODE,
                    content=content,
                    start_pos=match.start(),
                    end_pos=match.end(),
                    confidence=0.6,
                    language="inline",
                    metadata={"source": "inline_code"},
                ))

        return results

    def extract_markdown(self, text: str) -> list[ExtractResult]:
        """提取Markdown结构 / Extract Markdown structure.

        从文本中提取标题、引用、粗体、斜体等Markdown结构元素。
        Extracts Markdown structural elements like headers, quotes, bold, italic, etc.

        Args:
            text: 输入文本 / Input text

        Returns:
            Markdown提取结果列表 / List of Markdown extraction results
        """
        results: list[ExtractResult] = []

        # 提取标题
        header_pattern = r"^(#{1,6})\s+(.+)$"
        for match in re.finditer(header_pattern, text, re.MULTILINE):
            level = len(match.group(1))
            content = match.group(2).strip()
            results.append(ExtractResult(
                extract_type=ExtractType.MARKDOWN,
                content=content,
                start_pos=match.start(),
                end_pos=match.end(),
                confidence=0.95,
                language="markdown",
                metadata={"element": "header", "level": level},
            ))

        # 提取引用块
        quote_pattern = r"^>\s*(.+)$"
        for match in re.finditer(quote_pattern, text, re.MULTILINE):
            content = match.group(1).strip()
            results.append(ExtractResult(
                extract_type=ExtractType.MARKDOWN,
                content=content,
                start_pos=match.start(),
                end_pos=match.end(),
                confidence=0.9,
                language="markdown",
                metadata={"element": "blockquote"},
            ))

        # 提取粗体文本
        bold_pattern = r"\*\*(.+?)\*\*"
        for match in re.finditer(bold_pattern, text):
            content = match.group(1)
            results.append(ExtractResult(
                extract_type=ExtractType.MARKDOWN,
                content=content,
                start_pos=match.start(),
                end_pos=match.end(),
                confidence=0.85,
                language="markdown",
                metadata={"element": "bold"},
            ))

        # 提取链接
        link_pattern = r"\[([^\]]+)\]\(([^)]+)\)"
        for match in re.finditer(link_pattern, text):
            alt_text = match.group(1)
            url = match.group(2)
            results.append(ExtractResult(
                extract_type=ExtractType.MARKDOWN,
                content=f"{alt_text} -> {url}",
                start_pos=match.start(),
                end_pos=match.end(),
                confidence=0.9,
                language="markdown",
                metadata={"element": "link", "alt_text": alt_text, "url": url},
            ))

        return results

    def extract_urls(self, text: str) -> list[ExtractResult]:
        """提取URL链接 / Extract URL links.

        从文本中提取HTTP/HTTPS URL。
        Extracts HTTP/HTTPS URLs from text.

        Args:
            text: 输入文本 / Input text

        Returns:
            URL提取结果列表 / List of URL extraction results
        """
        results: list[ExtractResult] = []

        url_pattern = r"https?://[^\s<>\[\]\"'()\)]+"
        for match in re.finditer(url_pattern, text):
            url = match.group().rstrip(".,;:!?")
            results.append(ExtractResult(
                extract_type=ExtractType.URL,
                content=url,
                start_pos=match.start(),
                end_pos=match.end(),
                confidence=0.95,
                metadata={"protocol": url.split("://")[0] if "://" in url else "unknown"},
            ))

        return results

    def extract_lists(self, text: str) -> list[ExtractResult]:
        """提取列表 / Extract lists.

        从文本中提取无序列表和有序列表。
        Extracts unordered and ordered lists from text.

        Args:
            text: 输入文本 / Input text

        Returns:
            列表提取结果列表 / List of list extraction results
        """
        results: list[ExtractResult] = []

        # 提取无序列表（连续的 - 或 * 开头的行）
        unordered_pattern = r"((?:^[-*]\s+.+$\n?)+)"
        for match in re.finditer(unordered_pattern, text, re.MULTILINE):
            content = match.group(1).strip()
            items = [
                re.sub(r"^[-*]\s+", "", line).strip()
                for line in content.split("\n")
                if line.strip()
            ]
            results.append(ExtractResult(
                extract_type=ExtractType.LIST,
                content=content,
                start_pos=match.start(),
                end_pos=match.end(),
                confidence=0.9,
                metadata={"list_type": "unordered", "item_count": len(items), "items": items},
            ))

        # 提取有序列表
        ordered_pattern = r"((?:^\d+[.)]\s+.+$\n?)+)"
        for match in re.finditer(ordered_pattern, text, re.MULTILINE):
            content = match.group(1).strip()
            items = [
                re.sub(r"^\d+[.)]\s+", "", line).strip()
                for line in content.split("\n")
                if line.strip()
            ]
            results.append(ExtractResult(
                extract_type=ExtractType.LIST,
                content=content,
                start_pos=match.start(),
                end_pos=match.end(),
                confidence=0.9,
                metadata={"list_type": "ordered", "item_count": len(items), "items": items},
            ))

        return results

    def extract_tables(self, text: str) -> list[ExtractResult]:
        """提取表格 / Extract tables.

        从文本中提取Markdown格式的表格。
        Extracts Markdown-formatted tables from text.

        Args:
            text: 输入文本 / Input text

        Returns:
            表格提取结果列表 / List of table extraction results
        """
        results: list[ExtractResult] = []

        # 匹配Markdown表格（至少包含表头和分隔行）
        table_pattern = r"((?:^\|.+\|[\n]*)+)"
        for match in re.finditer(table_pattern, text, re.MULTILINE):
            content = match.group(1).strip()
            lines = [l.strip() for l in content.split("\n") if l.strip()]

            # 验证是否为有效表格（至少有表头和分隔行）
            if len(lines) >= 2 and re.match(r"^\|[\s\-:|]+\|$", lines[1]):
                # 解析表头
                headers = [
                    cell.strip()
                    for cell in lines[0].split("|")[1:-1]
                ]
                # 解析数据行
                data_rows: list[list[str]] = []
                for line in lines[2:]:
                    row = [
                        cell.strip()
                        for cell in line.split("|")[1:-1]
                    ]
                    data_rows.append(row)

                results.append(ExtractResult(
                    extract_type=ExtractType.TABLE,
                    content=content,
                    start_pos=match.start(),
                    end_pos=match.end(),
                    confidence=0.9,
                    metadata={
                        "headers": headers,
                        "row_count": len(data_rows),
                        "col_count": len(headers),
                        "data": data_rows,
                    },
                ))

        return results

    def extract_by_type(self, text: str, extract_type: ExtractType) -> list[ExtractResult]:
        """按类型提取 / Extract by type.

        根据指定的类型提取结构化内容。
        Extracts structured content by the specified type.

        Args:
            text: 输入文本 / Input text
            extract_type: 提取类型 / Extraction type

        Returns:
            提取结果列表 / List of extraction results
        """
        extractors = {
            ExtractType.JSON: self.extract_json,
            ExtractType.CODE: self.extract_code,
            ExtractType.MARKDOWN: self.extract_markdown,
            ExtractType.URL: self.extract_urls,
            ExtractType.LIST: self.extract_lists,
            ExtractType.TABLE: self.extract_tables,
        }
        extractor = extractors.get(extract_type)
        if extractor is None:
            return []
        return extractor(text)

    @staticmethod
    def _validate_json(text: str) -> bool:
        """验证JSON有效性 / Validate JSON validity.

        Args:
            text: JSON文本 / JSON text

        Returns:
            是否为有效JSON / Whether it's valid JSON
        """
        try:
            json.loads(text)
            return True
        except (json.JSONDecodeError, ValueError):
            return False
