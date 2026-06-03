"""
LLMClean-CLI - 格式化引擎测试 / Formatter Engine Tests

本模块包含格式化引擎（Formatter）的单元测试。
This module contains unit tests for the Formatter engine.
"""

from __future__ import annotations

import unittest

from llmclean.formatter import Formatter
from llmclean.models import OutputFormat


class TestJSONFormatting(unittest.TestCase):
    """JSON格式化测试 / JSON formatting tests."""

    def setUp(self) -> None:
        self.formatter = Formatter()

    def test_beautify_json(self) -> None:
        """测试JSON美化 / Test JSON beautification."""
        text = '{"name":"test","value":42}'
        result = self.formatter.beautify_json(text)
        self.assertTrue(result.success)
        self.assertIn('"name":', result.content)
        self.assertIn('"value":', result.content)

    def test_beautify_json_with_indent(self) -> None:
        """测试指定缩进的JSON美化 / Test JSON beautification with indent."""
        text = '{"key": "value"}'
        result = self.formatter.beautify_json(text, indent=4)
        self.assertTrue(result.success)
        self.assertIn("    ", result.content)

    def test_beautify_invalid_json(self) -> None:
        """测试美化无效JSON / Test beautifying invalid JSON."""
        text = "not json at all"
        result = self.formatter.beautify_json(text)
        self.assertFalse(result.success)
        self.assertNotEqual(result.error_message, "")

    def test_validate_valid_json(self) -> None:
        """测试验证有效JSON / Test validating valid JSON."""
        text = '{"key": "value"}'
        is_valid, error = self.formatter.validate_json(text)
        self.assertTrue(is_valid)
        self.assertEqual(error, "")

    def test_validate_invalid_json(self) -> None:
        """测试验证无效JSON / Test validating invalid JSON."""
        text = '{"key": invalid}'
        is_valid, error = self.formatter.validate_json(text)
        self.assertFalse(is_valid)
        self.assertNotEqual(error, "")


class TestMarkdownStandardization(unittest.TestCase):
    """Markdown标准化测试 / Markdown standardization tests."""

    def setUp(self) -> None:
        self.formatter = Formatter()

    def test_standardize_headers(self) -> None:
        """测试标准化标题 / Test standardizing headers."""
        text = "#标题\n##副标题"
        result = self.formatter.standardize_markdown(text)
        self.assertTrue(result.success)
        self.assertIn("# 标题", result.content)
        self.assertIn("## 副标题", result.content)

    def test_standardize_list_markers(self) -> None:
        """测试标准化列表标记 / Test standardizing list markers."""
        text = "* 项目一\n* 项目二"
        result = self.formatter.standardize_markdown(text)
        self.assertTrue(result.success)
        self.assertIn("- 项目一", result.content)

    def test_standardize_bold(self) -> None:
        """测试标准化粗体 / Test standardizing bold."""
        text = "__粗体文本__"
        result = self.formatter.standardize_markdown(text)
        self.assertTrue(result.success)
        self.assertIn("**粗体文本**", result.content)


class TestFormatConversion(unittest.TestCase):
    """格式转换测试 / Format conversion tests."""

    def setUp(self) -> None:
        self.formatter = Formatter()

    def test_json_to_markdown(self) -> None:
        """测试JSON转Markdown / Test JSON to Markdown."""
        text = '{"name": "test", "items": [1, 2, 3]}'
        result = self.formatter.format(text, OutputFormat.MARKDOWN)
        self.assertTrue(result.success)
        self.assertIn("name", result.content)

    def test_markdown_to_html(self) -> None:
        """测试Markdown转HTML / Test Markdown to HTML."""
        text = "# 标题\n\n段落内容"
        result = self.formatter.format(text, OutputFormat.HTML)
        self.assertTrue(result.success)
        self.assertIn("<h1>", result.content)
        self.assertIn("<p>", result.content)

    def test_markdown_to_plain(self) -> None:
        """测试Markdown转纯文本 / Test Markdown to plain text."""
        text = "# 标题\n\n**粗体**文本"
        result = self.formatter.format(text, OutputFormat.PLAIN)
        self.assertTrue(result.success)
        self.assertNotIn("#", result.content)
        self.assertNotIn("**", result.content)

    def test_plain_to_json(self) -> None:
        """测试纯文本转JSON / Test plain text to JSON."""
        text = "这是一段文本"
        result = self.formatter.format(text, OutputFormat.JSON)
        self.assertTrue(result.success)
        self.assertIn("text", result.content)

    def test_html_to_markdown(self) -> None:
        """测试HTML转Markdown / Test HTML to Markdown."""
        text = "<h1>标题</h1><p>段落</p>"
        result = self.formatter.format(text, OutputFormat.MARKDOWN)
        self.assertTrue(result.success)

    def test_format_result_structure(self) -> None:
        """测试格式化结果结构 / Test format result structure."""
        text = "测试"
        result = self.formatter.format(text, OutputFormat.PLAIN)
        self.assertTrue(result.success)
        self.assertEqual(result.format_type, OutputFormat.PLAIN)
        self.assertEqual(result.error_message, "")

    def test_format_result_to_dict(self) -> None:
        """测试格式化结果转字典 / Test format result to dict."""
        text = "测试"
        result = self.formatter.format(text, OutputFormat.PLAIN)
        d = result.to_dict()
        self.assertIn("content", d)
        self.assertIn("format_type", d)
        self.assertIn("success", d)


class TestCodeLanguageDetection(unittest.TestCase):
    """代码语言检测测试 / Code language detection tests."""

    def setUp(self) -> None:
        self.formatter = Formatter()

    def test_detect_python(self) -> None:
        """测试检测Python / Test detecting Python."""
        code = 'def hello():\n    print("hello")\n    import os'
        lang = self.formatter.detect_code_language(code)
        self.assertEqual(lang, "python")

    def test_detect_javascript(self) -> None:
        """测试检测JavaScript / Test detecting JavaScript."""
        code = "const x = 42;\nconsole.log(x);\nfunction test() {}"
        lang = self.formatter.detect_code_language(code)
        self.assertEqual(lang, "javascript")

    def test_detect_sql(self) -> None:
        """测试检测SQL / Test detecting SQL."""
        code = "SELECT * FROM users WHERE id = 1"
        lang = self.formatter.detect_code_language(code)
        self.assertEqual(lang, "sql")

    def test_detect_unknown(self) -> None:
        """测试检测未知语言 / Test detecting unknown language."""
        code = "这是一段无法识别的文本内容"
        lang = self.formatter.detect_code_language(code)
        self.assertEqual(lang, "unknown")


class TestFormatDetection(unittest.TestCase):
    """格式检测测试 / Format detection tests."""

    def setUp(self) -> None:
        self.formatter = Formatter()

    def test_detect_json_format(self) -> None:
        """测试检测JSON格式 / Test detecting JSON format."""
        text = '{"key": "value"}'
        fmt = self.formatter._detect_format(text)
        self.assertEqual(fmt, OutputFormat.JSON)

    def test_detect_plain_format(self) -> None:
        """测试检测纯文本格式 / Test detecting plain text format."""
        text = "这是一段普通文本"
        fmt = self.formatter._detect_format(text)
        self.assertEqual(fmt, OutputFormat.PLAIN)

    def test_detect_markdown_format(self) -> None:
        """测试检测Markdown格式 / Test detecting Markdown format."""
        text = "# 标题\n\n```python\ncode\n```\n\n- 列表项\n\n[链接](https://example.com)"
        fmt = self.formatter._detect_format(text)
        self.assertEqual(fmt, OutputFormat.MARKDOWN)


if __name__ == "__main__":
    unittest.main()
