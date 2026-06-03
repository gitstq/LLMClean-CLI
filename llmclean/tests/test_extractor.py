"""
LLMClean-CLI - 提取引擎测试 / Extractor Engine Tests

本模块包含提取引擎（Extractor）的单元测试。
This module contains unit tests for the Extractor engine.
"""

from __future__ import annotations

import unittest

from llmclean.extractor import Extractor
from llmclean.models import ExtractType


class TestJSONExtraction(unittest.TestCase):
    """JSON提取测试 / JSON extraction tests."""

    def setUp(self) -> None:
        self.extractor = Extractor()

    def test_extract_json_from_code_block(self) -> None:
        """测试从代码块提取JSON / Test extracting JSON from code block."""
        text = '```json\n{"name": "test", "value": 42}\n```'
        results = self.extractor.extract_json(text)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].extract_type, ExtractType.JSON)
        self.assertIn("name", results[0].content)

    def test_extract_inline_json(self) -> None:
        """测试提取内联JSON / Test extracting inline JSON."""
        text = '结果是 {"name": "test", "value": 42} 结束'
        results = self.extractor.extract_json(text)
        self.assertGreater(len(results), 0)

    def test_extract_json_array(self) -> None:
        """测试提取JSON数组 / Test extracting JSON array."""
        text = '```json\n[1, 2, 3, 4, 5]\n```'
        results = self.extractor.extract_json(text)
        self.assertEqual(len(results), 1)
        self.assertIn("[", results[0].content)

    def test_no_json(self) -> None:
        """测试无JSON内容 / Test no JSON content."""
        text = "这是一段普通文本，没有JSON内容。"
        results = self.extractor.extract_json(text)
        self.assertEqual(len(results), 0)

    def test_invalid_json_ignored(self) -> None:
        """测试无效JSON被忽略 / Test invalid JSON ignored."""
        text = '```json\n{invalid json}\n```'
        results = self.extractor.extract_json(text)
        self.assertEqual(len(results), 0)

    def test_json_confidence(self) -> None:
        """测试JSON提取置信度 / Test JSON extraction confidence."""
        text = '```json\n{"key": "value"}\n```'
        results = self.extractor.extract_json(text)
        self.assertGreater(results[0].confidence, 0.8)


class TestCodeExtraction(unittest.TestCase):
    """代码提取测试 / Code extraction tests."""

    def setUp(self) -> None:
        self.extractor = Extractor()

    def test_extract_python_code(self) -> None:
        """测试提取Python代码 / Test extracting Python code."""
        text = '```python\ndef hello():\n    print("hello")\n```'
        results = self.extractor.extract_code(text)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].language, "python")
        self.assertIn("def hello", results[0].content)

    def test_extract_javascript_code(self) -> None:
        """测试提取JavaScript代码 / Test extracting JavaScript code."""
        text = '```javascript\nconst x = 42;\nconsole.log(x);\n```'
        results = self.extractor.extract_code(text)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].language, "javascript")

    def test_extract_code_without_language(self) -> None:
        """测试提取无语言标注的代码块 / Test extracting code block without language."""
        text = '```\nsome code here\n```'
        results = self.extractor.extract_code(text)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].language, "unknown")

    def test_extract_inline_code(self) -> None:
        """测试提取行内代码 / Test extracting inline code."""
        text = "使用 `print()` 函数来输出"
        results = self.extractor.extract_code(text)
        inline_codes = [r for r in results if r.language == "inline"]
        self.assertGreater(len(inline_codes), 0)

    def test_multiple_code_blocks(self) -> None:
        """测试多个代码块 / Test multiple code blocks."""
        text = '```python\nprint(1)\n```\n一些文字\n```javascript\nconsole.log(2)\n```'
        results = self.extractor.extract_code(text)
        self.assertEqual(len(results), 2)

    def test_json_code_block_skipped(self) -> None:
        """测试JSON代码块被跳过 / Test JSON code blocks skipped."""
        text = '```json\n{"key": "value"}\n```'
        results = self.extractor.extract_code(text)
        self.assertEqual(len(results), 0)


class TestMarkdownExtraction(unittest.TestCase):
    """Markdown提取测试 / Markdown extraction tests."""

    def setUp(self) -> None:
        self.extractor = Extractor()

    def test_extract_headers(self) -> None:
        """测试提取标题 / Test extracting headers."""
        text = "# 主标题\n\n## 二级标题\n\n### 三级标题"
        results = self.extractor.extract_markdown(text)
        headers = [r for r in results if r.metadata.get("element") == "header"]
        self.assertEqual(len(headers), 3)

    def test_header_levels(self) -> None:
        """测试标题层级 / Test header levels."""
        text = "# 一级\n## 二级\n### 三级"
        results = self.extractor.extract_markdown(text)
        headers = [r for r in results if r.metadata.get("element") == "header"]
        self.assertEqual(headers[0].metadata["level"], 1)
        self.assertEqual(headers[1].metadata["level"], 2)
        self.assertEqual(headers[2].metadata["level"], 3)

    def test_extract_blockquotes(self) -> None:
        """测试提取引用 / Test extracting blockquotes."""
        text = "> 这是一段引用\n> 继续引用"
        results = self.extractor.extract_markdown(text)
        quotes = [r for r in results if r.metadata.get("element") == "blockquote"]
        self.assertGreater(len(quotes), 0)

    def test_extract_bold(self) -> None:
        """测试提取粗体 / Test extracting bold text."""
        text = "这是**粗体**文本"
        results = self.extractor.extract_markdown(text)
        bolds = [r for r in results if r.metadata.get("element") == "bold"]
        self.assertEqual(len(bolds), 1)
        self.assertEqual(bolds[0].content, "粗体")

    def test_extract_links(self) -> None:
        """测试提取链接 / Test extracting links."""
        text = "访问[官网](https://example.com)获取更多信息"
        results = self.extractor.extract_markdown(text)
        links = [r for r in results if r.metadata.get("element") == "link"]
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0].metadata["url"], "https://example.com")


class TestURLExtraction(unittest.TestCase):
    """URL提取测试 / URL extraction tests."""

    def setUp(self) -> None:
        self.extractor = Extractor()

    def test_extract_http_url(self) -> None:
        """测试提取HTTP URL / Test extracting HTTP URL."""
        text = "访问 https://example.com 获取信息"
        results = self.extractor.extract_urls(text)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].content, "https://example.com")

    def test_extract_multiple_urls(self) -> None:
        """测试提取多个URL / Test extracting multiple URLs."""
        text = "站点1: https://a.com 站点2: https://b.com"
        results = self.extractor.extract_urls(text)
        self.assertEqual(len(results), 2)

    def test_no_url(self) -> None:
        """测试无URL / Test no URL."""
        text = "这是一段普通文本"
        results = self.extractor.extract_urls(text)
        self.assertEqual(len(results), 0)


class TestListExtraction(unittest.TestCase):
    """列表提取测试 / List extraction tests."""

    def setUp(self) -> None:
        self.extractor = Extractor()

    def test_extract_unordered_list(self) -> None:
        """测试提取无序列表 / Test extracting unordered list."""
        text = "- 项目一\n- 项目二\n- 项目三"
        results = self.extractor.extract_lists(text)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].metadata["list_type"], "unordered")
        self.assertEqual(results[0].metadata["item_count"], 3)

    def test_extract_ordered_list(self) -> None:
        """测试提取有序列表 / Test extracting ordered list."""
        text = "1. 第一步\n2. 第二步\n3. 第三步"
        results = self.extractor.extract_lists(text)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].metadata["list_type"], "ordered")

    def test_extract_star_list(self) -> None:
        """测试提取星号列表 / Test extracting star list."""
        text = "* 项目A\n* 项目B"
        results = self.extractor.extract_lists(text)
        self.assertEqual(len(results), 1)


class TestTableExtraction(unittest.TestCase):
    """表格提取测试 / Table extraction tests."""

    def setUp(self) -> None:
        self.extractor = Extractor()

    def test_extract_table(self) -> None:
        """测试提取表格 / Test extracting table."""
        text = "| 名称 | 值 |\n| --- | --- |\n| A | 1 |\n| B | 2 |"
        results = self.extractor.extract_tables(text)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].metadata["headers"], ["名称", "值"])
        self.assertEqual(results[0].metadata["row_count"], 2)

    def test_no_table(self) -> None:
        """测试无表格 / Test no table."""
        text = "这不是表格"
        results = self.extractor.extract_tables(text)
        self.assertEqual(len(results), 0)


class TestExtractAll(unittest.TestCase):
    """全类型提取测试 / Extract all tests."""

    def setUp(self) -> None:
        self.extractor = Extractor()

    def test_extract_all_types(self) -> None:
        """测试提取所有类型 / Test extracting all types."""
        text = '# 标题\n\n```python\nprint("hello")\n```\n\n访问 https://example.com\n\n- 列表项\n\n`{"key": "value"}`'
        results = self.extractor.extract_all(text)
        types = {r.extract_type for r in results}
        self.assertIn(ExtractType.MARKDOWN, types)
        self.assertIn(ExtractType.CODE, types)
        self.assertIn(ExtractType.URL, types)
        self.assertIn(ExtractType.LIST, types)

    def test_extract_by_type(self) -> None:
        """测试按类型提取 / Test extracting by type."""
        text = '# 标题\n\n```python\nprint("hello")\n```'
        results = self.extractor.extract_by_type(text, ExtractType.CODE)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].extract_type, ExtractType.CODE)

    def test_results_sorted_by_position(self) -> None:
        """测试结果按位置排序 / Test results sorted by position."""
        text = '```python\ncode\n```\n# 标题'
        results = self.extractor.extract_all(text)
        if len(results) >= 2:
            self.assertLessEqual(results[0].start_pos, results[1].start_pos)

    def test_result_to_dict(self) -> None:
        """测试结果转字典 / Test result to dict."""
        text = '```python\nprint(1)\n```'
        results = self.extractor.extract_code(text)
        d = results[0].to_dict()
        self.assertIn("type", d)
        self.assertIn("content", d)
        self.assertIn("start_pos", d)
        self.assertIn("end_pos", d)
        self.assertIn("confidence", d)


if __name__ == "__main__":
    unittest.main()
