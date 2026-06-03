"""
LLMClean-CLI - 评分引擎测试 / Scorer Engine Tests

本模块包含评分引擎（Scorer）的单元测试。
This module contains unit tests for the Scorer engine.
"""

from __future__ import annotations

import unittest

from llmclean.scorer import Scorer


class TestCleanlinessScore(unittest.TestCase):
    """清洁度评分测试 / Cleanliness score tests."""

    def setUp(self) -> None:
        self.scorer = Scorer()

    def test_clean_text_high_score(self) -> None:
        """测试清洁文本高分 / Test clean text high score."""
        text = "这是一段干净的文本，没有冗余标记或填充词。"
        result = self.scorer.score(text)
        self.assertGreater(result.cleanliness.score, 80)

    def test_think_tags_lower_score(self) -> None:
        """测试思考标签降低评分 / Test think tags lower score."""
        text = "<think思考过程</think回答内容"
        result = self.scorer.score(text)
        self.assertLess(result.cleanliness.score, 100)

    def test_filler_words_lower_score(self) -> None:
        """测试填充词降低评分 / Test filler words lower score."""
        text = "当然可以，让我来回答你的问题。好的，没问题。"
        result = self.scorer.score(text)
        self.assertLess(result.cleanliness.score, 100)

    def test_duplicates_lower_score(self) -> None:
        """测试重复内容降低评分 / Test duplicates lower score."""
        text = "重复行\n重复行\n重复行\n正常行"
        result = self.scorer.score(text)
        self.assertLess(result.cleanliness.score, 100)

    def test_unclosed_code_block_lower_score(self) -> None:
        """测试未闭合代码块降低评分 / Test unclosed code block lower score."""
        text = "```python\nprint('hello')\n没有闭合"
        result = self.scorer.score(text)
        self.assertLess(result.cleanliness.score, 100)

    def test_empty_text_zero_score(self) -> None:
        """测试空文本零分 / Test empty text zero score."""
        result = self.scorer.score("")
        self.assertEqual(result.cleanliness.score, 0)

    def test_score_clamped(self) -> None:
        """测试评分范围限制 / Test score clamping."""
        text = "测试"
        result = self.scorer.score(text)
        self.assertGreaterEqual(result.cleanliness.score, 0)
        self.assertLessEqual(result.cleanliness.score, 100)


class TestStructureScore(unittest.TestCase):
    """结构化评分测试 / Structure score tests."""

    def setUp(self) -> None:
        self.scorer = Scorer()

    def test_structured_text_higher_score(self) -> None:
        """测试结构化文本更高分 / Test structured text higher score."""
        structured = "# 标题\n\n- 项目一\n- 项目二\n\n```python\ncode\n```\n\n| A | B |\n|---|---|\n| 1 | 2 |"
        plain = "这是一段没有任何结构的纯文本。"
        result_structured = self.scorer.score(structured)
        result_plain = self.scorer.score(plain)
        self.assertGreater(result_structured.structure.score, result_plain.structure.score)

    def test_headers_boost_score(self) -> None:
        """测试标题提升评分 / Test headers boost score."""
        text = "# 一级标题\n\n## 二级标题\n\n### 三级标题"
        result = self.scorer.score(text)
        self.assertGreater(result.structure.score, 50)

    def test_code_blocks_boost_score(self) -> None:
        """测试代码块提升评分 / Test code blocks boost score."""
        text = "```python\nprint('hello')\n```"
        result = self.scorer.score(text)
        self.assertGreater(result.structure.score, 50)

    def test_lists_boost_score(self) -> None:
        """测试列表提升评分 / Test lists boost score."""
        text = "- 项目一\n- 项目二\n- 项目三"
        result = self.scorer.score(text)
        self.assertGreater(result.structure.score, 50)


class TestReadabilityScore(unittest.TestCase):
    """可读性评分测试 / Readability score tests."""

    def setUp(self) -> None:
        self.scorer = Scorer()

    def test_normal_text_good_score(self) -> None:
        """测试正常文本良好评分 / Test normal text good score."""
        text = "这是一段正常长度的文本。它有适当的句子长度和段落结构。"
        result = self.scorer.score(text)
        self.assertGreater(result.readability.score, 60)

    def test_very_long_sentences_lower_score(self) -> None:
        """测试超长句子降低评分 / Test very long sentences lower score."""
        long_sentence = "这是一个非常非常长的句子" * 50
        text = f"{long_sentence}。{long_sentence}。"
        result = self.scorer.score(text)
        self.assertLess(result.readability.score, 100)

    def test_empty_text_zero_score(self) -> None:
        """测试空文本零分 / Test empty text zero score."""
        result = self.scorer.score("")
        self.assertEqual(result.readability.score, 0)

    def test_score_clamped(self) -> None:
        """测试评分范围限制 / Test score clamping."""
        text = "测试"
        result = self.scorer.score(text)
        self.assertGreaterEqual(result.readability.score, 0)
        self.assertLessEqual(result.readability.score, 100)


class TestOverallScore(unittest.TestCase):
    """综合评分测试 / Overall score tests."""

    def setUp(self) -> None:
        self.scorer = Scorer()

    def test_overall_score_calculated(self) -> None:
        """测试综合评分计算 / Test overall score calculation."""
        text = "测试文本"
        result = self.scorer.score(text)
        self.assertGreater(result.overall, 0)

    def test_overall_score_range(self) -> None:
        """测试综合评分范围 / Test overall score range."""
        text = "测试文本"
        result = self.scorer.score(text)
        self.assertGreaterEqual(result.overall, 0)
        self.assertLessEqual(result.overall, 100)

    def test_overall_score_is_weighted(self) -> None:
        """测试综合评分加权 / Test overall score is weighted."""
        text = "测试"
        result = self.scorer.score(text)
        expected = (
            result.cleanliness.score * result.cleanliness.weight
            + result.structure.score * result.structure.weight
            + result.readability.score * result.readability.weight
        )
        self.assertAlmostEqual(result.overall, expected, places=1)


class TestSuggestions(unittest.TestCase):
    """改进建议测试 / Improvement suggestions tests."""

    def setUp(self) -> None:
        self.scorer = Scorer()

    def test_suggestions_for_low_cleanliness(self) -> None:
        """测试低清洁度建议 / Test suggestions for low cleanliness."""
        text = "<think思考</think当然可以，让我来回答。好的，没问题。"
        result = self.scorer.score(text)
        self.assertGreater(len(result.suggestions), 0)

    def test_suggestions_for_high_score(self) -> None:
        """测试高分建议 / Test suggestions for high score."""
        text = "# 标题\n\n这是一段干净整洁的文本内容。\n\n- 项目一\n- 项目二"
        result = self.scorer.score(text)
        # 高分文本应该有正面建议
        has_positive = any("优秀" in s or "良好" in s for s in result.suggestions)
        self.assertTrue(has_positive)

    def test_suggestions_not_empty_for_dirty_text(self) -> None:
        """测试脏文本建议不为空 / Test suggestions not empty for dirty text."""
        text = "<think思考</think当然可以好的没问题\n\n\n\n重复行\n重复行"
        result = self.scorer.score(text)
        self.assertGreater(len(result.suggestions), 0)


class TestScoreResult(unittest.TestCase):
    """评分结果测试 / Score result tests."""

    def test_result_to_dict(self) -> None:
        """测试结果转字典 / Test result to dict."""
        scorer = Scorer()
        result = scorer.score("测试文本")
        d = result.to_dict()
        self.assertIn("cleanliness", d)
        self.assertIn("structure", d)
        self.assertIn("readability", d)
        self.assertIn("overall", d)
        self.assertIn("suggestions", d)

    def test_result_to_json(self) -> None:
        """测试结果转JSON / Test result to JSON."""
        scorer = Scorer()
        result = scorer.score("测试文本")
        j = result.to_json()
        self.assertIn("cleanliness", j)
        self.assertIn("overall", j)

    def test_dimension_to_dict(self) -> None:
        """测试维度转字典 / Test dimension to dict."""
        scorer = Scorer()
        result = scorer.score("测试文本")
        d = result.cleanliness.to_dict()
        self.assertIn("name", d)
        self.assertIn("name_en", d)
        self.assertIn("score", d)
        self.assertIn("weight", d)
        self.assertIn("details", d)


if __name__ == "__main__":
    unittest.main()
