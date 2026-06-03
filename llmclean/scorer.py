"""
LLMClean-CLI - 输出质量评分引擎 / Output Quality Scoring Engine

本模块实现了对LLM输出质量的综合评分功能，包括清洁度评分、结构化评分、
可读性评分和综合评分，并提供改进建议。

This module implements comprehensive quality scoring for LLM output, including
cleanliness scoring, structure scoring, readability scoring, and overall scoring,
with improvement suggestions.
"""

from __future__ import annotations

import math
import re
from typing import Any

from .models import ScoreDimension, ScoreResult
from .presets import FILLER_WORDS_EN, FILLER_WORDS_ZH, THINK_TAG_PATTERNS
from .utils import clamp, count_chars, count_lines, count_words_zh


__all__ = [
    "Scorer",
]


class Scorer:
    """输出质量评分引擎 / Output Quality Scoring Engine.

    对LLM输出进行多维度质量评估，提供量化评分和改进建议。
    Performs multi-dimensional quality assessment on LLM output,
    providing quantitative scores and improvement suggestions.

    Examples:
        >>> scorer = Scorer()
        >>> result = scorer.score("这是一段需要评分的文本。")
        >>> print(f"综合评分: {result.overall}")
    """

    def __init__(self) -> None:
        """初始化评分引擎 / Initialize scoring engine."""
        pass

    def score(self, text: str) -> ScoreResult:
        """对文本进行综合评分 / Perform comprehensive scoring on text.

        Args:
            text: 要评分的文本 / Text to score

        Returns:
            评分结果对象 / Score result object
        """
        result = ScoreResult()

        # 计算各维度评分 / Calculate dimension scores
        result.cleanliness = self._score_cleanliness(text)
        result.structure = self._score_structure(text)
        result.readability = self._score_readability(text)

        # 计算综合评分 / Calculate overall score
        result.calculate_overall()

        # 生成改进建议 / Generate improvement suggestions
        result.suggestions = self._generate_suggestions(result)

        return result

    def _score_cleanliness(self, text: str) -> ScoreDimension:
        """计算清洁度评分 / Calculate cleanliness score.

        基于冗余度、格式规范性和填充词比例进行评分。
        Scores based on redundancy, format standardization, and filler word ratio.

        Args:
            text: 输入文本 / Input text

        Returns:
            清洁度评分维度 / Cleanliness score dimension
        """
        if not text.strip():
            return ScoreDimension(
                name="清洁度", name_en="Cleanliness", score=0.0, weight=0.35,
                details="文本为空 / Text is empty"
            )

        deductions: list[tuple[str, float]] = []
        total_score = 100.0

        # 1. 检测思考标签残留 / Detect think tag remnants
        think_tag_count = 0
        for pattern in THINK_TAG_PATTERNS:
            think_tag_count += len(re.findall(pattern, text, re.DOTALL | re.IGNORECASE))
        if think_tag_count > 0:
            deduction = min(30.0, think_tag_count * 10.0)
            deductions.append((f"包含{think_tag_count}个思考标签 / Contains {think_tag_count} think tags", deduction))
            total_score -= deduction

        # 2. 检测填充词 / Detect filler words
        filler_count = 0
        all_fillers = FILLER_WORDS_ZH + FILLER_WORDS_EN
        for filler in all_fillers:
            filler_count += text.count(filler)
        if filler_count > 0:
            filler_ratio = filler_count / max(1, len(text.split()))
            deduction = min(20.0, filler_ratio * 50.0)
            deductions.append((f"包含{filler_count}个填充词（比例: {filler_ratio:.1%}）/ Contains {filler_count} filler words (ratio: {filler_ratio:.1%})", deduction))
            total_score -= deduction

        # 3. 检测多余空白 / Detect extra whitespace
        blank_line_count = len(re.findall(r"\n\s*\n", text))
        total_lines = count_lines(text)
        if total_lines > 0 and blank_line_count > total_lines * 0.3:
            deduction = min(10.0, (blank_line_count / total_lines) * 15.0)
            deductions.append((f"空行过多（{blank_line_count}/{total_lines}）/ Too many blank lines ({blank_line_count}/{total_lines})", deduction))
            total_score -= deduction

        # 4. 检测连续重复 / Detect consecutive duplicates
        lines = text.split("\n")
        dup_count = 0
        for i in range(1, len(lines)):
            if lines[i].strip() and lines[i].strip() == lines[i - 1].strip():
                dup_count += 1
        if dup_count > 0:
            deduction = min(15.0, dup_count * 5.0)
            deductions.append((f"包含{dup_count}行重复内容 / Contains {dup_count} duplicate lines", deduction))
            total_score -= deduction

        # 5. 检测行尾空白 / Detect trailing whitespace
        trailing_ws_count = len([l for l in lines if l != l.rstrip()])
        if trailing_ws_count > 0:
            deduction = min(5.0, trailing_ws_count * 0.5)
            deductions.append((f"{trailing_ws_count}行有行尾空白 / {trailing_ws_count} lines with trailing whitespace", deduction))
            total_score -= deduction

        # 6. 检测未闭合的代码块 / Detect unclosed code blocks
        code_block_markers = re.findall(r"```", text)
        if len(code_block_markers) % 2 != 0:
            deduction = 10.0
            deductions.append(("存在未闭合的代码块 / Has unclosed code blocks", deduction))
            total_score -= deduction

        details = " + ".join([f"{d[0]}(-{d[1]:.0f})" for d in deductions]) if deductions else "文本清洁度良好 / Text cleanliness is good"

        return ScoreDimension(
            name="清洁度", name_en="Cleanliness",
            score=clamp(total_score), weight=0.35,
            details=details,
        )

    def _score_structure(self, text: str) -> ScoreDimension:
        """计算结构化评分 / Calculate structure score.

        基于结构完整性和逻辑层次进行评分。
        Scores based on structural completeness and logical hierarchy.

        Args:
            text: 输入文本 / Input text

        Returns:
            结构化评分维度 / Structure score dimension
        """
        if not text.strip():
            return ScoreDimension(
                name="结构化", name_en="Structure", score=0.0, weight=0.35,
                details="文本为空 / Text is empty"
            )

        total_score = 50.0  # 基础分 / Base score
        bonuses: list[tuple[str, float]] = []

        # 1. 检测标题结构 / Detect heading structure
        headers = re.findall(r"^#{1,6}\s+.+$", text, re.MULTILINE)
        if headers:
            bonus = min(20.0, len(headers) * 5.0)
            bonuses.append((f"包含{len(headers)}个标题 / Contains {len(headers)} headers", bonus))
            total_score += bonus

            # 检查标题层级是否合理
            levels = [len(re.match(r"^(#{1,6})", h).group(1)) for h in headers]
            if levels == sorted(levels):
                bonuses.append(("标题层级合理 / Heading levels are logical", 5.0))
                total_score += 5.0

        # 2. 检测列表结构 / Detect list structure
        list_items = re.findall(r"^\s*[-*]\s+.+$", text, re.MULTILINE)
        ordered_items = re.findall(r"^\s*\d+[.)]\s+.+$", text, re.MULTILINE)
        total_list_items = len(list_items) + len(ordered_items)
        if total_list_items > 0:
            bonus = min(10.0, total_list_items * 2.0)
            bonuses.append((f"包含{total_list_items}个列表项 / Contains {total_list_items} list items", bonus))
            total_score += bonus

        # 3. 检测代码块 / Detect code blocks
        code_blocks = re.findall(r"```\w*\s*\n.*?```", text, re.DOTALL)
        if code_blocks:
            bonus = min(10.0, len(code_blocks) * 5.0)
            bonuses.append((f"包含{len(code_blocks)}个代码块 / Contains {len(code_blocks)} code blocks", bonus))
            total_score += bonus

        # 4. 检测表格 / Detect tables
        tables = re.findall(r"(\|.+\|\n\|[\s\-:|]+\|\n(?:\|.+\|\n)*)", text)
        if tables:
            bonus = min(10.0, len(tables) * 5.0)
            bonuses.append((f"包含{len(tables)}个表格 / Contains {len(tables)} tables", bonus))
            total_score += bonus

        # 5. 检测段落结构 / Detect paragraph structure
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        if len(paragraphs) > 1:
            bonus = min(5.0, len(paragraphs) * 1.0)
            bonuses.append((f"包含{len(paragraphs)}个段落 / Contains {len(paragraphs)} paragraphs", bonus))
            total_score += bonus

        details = " + ".join([f"{b[0]}(+{b[1]:.0f})" for b in bonuses]) if bonuses else "缺少结构化元素 / Lacks structural elements"

        return ScoreDimension(
            name="结构化", name_en="Structure",
            score=clamp(total_score), weight=0.35,
            details=details,
        )

    def _score_readability(self, text: str) -> ScoreDimension:
        """计算可读性评分 / Calculate readability score.

        基于句子长度、段落结构和术语密度进行评分。
        Scores based on sentence length, paragraph structure, and term density.

        Args:
            text: 输入文本 / Input text

        Returns:
            可读性评分维度 / Readability score dimension
        """
        if not text.strip():
            return ScoreDimension(
                name="可读性", name_en="Readability", score=0.0, weight=0.30,
                details="文本为空 / Text is empty"
            )

        total_score = 70.0  # 基础分 / Base score
        deductions: list[tuple[str, float]] = []

        # 1. 句子长度分析 / Sentence length analysis
        sentences = re.split(r'[。.！!？?\n]', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        if sentences:
            avg_length = sum(len(s) for s in sentences) / len(sentences)
            if avg_length > 200:
                deduction = min(15.0, (avg_length - 200) * 0.1)
                deductions.append((f"平均句长{avg_length:.0f}字符，过长 / Avg sentence length {avg_length:.0f} chars, too long", deduction))
                total_score -= deduction
            elif avg_length < 10:
                deduction = min(10.0, (10 - avg_length) * 1.0)
                deductions.append((f"平均句长{avg_length:.0f}字符，过短 / Avg sentence length {avg_length:.0f} chars, too short", deduction))
                total_score -= deduction

        # 2. 段落长度分析 / Paragraph length analysis
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        if paragraphs:
            avg_para_length = sum(len(p) for p in paragraphs) / len(paragraphs)
            if avg_para_length > 1000:
                deduction = min(10.0, (avg_para_length - 1000) * 0.01)
                deductions.append((f"平均段落{avg_para_length:.0f}字符，过长 / Avg paragraph {avg_para_length:.0f} chars, too long", deduction))
                total_score -= deduction

        # 3. 中文字符密度 / Chinese character density
        total_chars = count_chars(text)
        zh_chars = count_words_zh(text)
        if total_chars > 0:
            zh_ratio = zh_chars / total_chars
            if zh_ratio > 0.8:
                # 中文文本，检查是否有适当的标点
                punctuation_count = len(re.findall(r'[，,。.！!？?、；;：:""''（）()\[\]【】]', text))
                punct_ratio = punctuation_count / max(1, total_chars)
                if punct_ratio < 0.02:
                    deduction = 5.0
                    deductions.append(("标点符号过少 / Too few punctuation marks", deduction))
                    total_score -= deduction

        # 4. 行长度一致性 / Line length consistency
        lines = [l for l in text.split("\n") if l.strip()]
        if len(lines) > 2:
            line_lengths = [len(l) for l in lines]
            avg_line_len = sum(line_lengths) / len(line_lengths)
            if avg_line_len > 0:
                variance = sum((l - avg_line_len) ** 2 for l in line_lengths) / len(line_lengths)
                std_dev = math.sqrt(variance)
                cv = std_dev / avg_line_len  # 变异系数
                if cv > 1.5:
                    deduction = min(10.0, (cv - 1.5) * 10.0)
                    deductions.append((f"行长度变异系数{cv:.2f}，不一致 / Line length CV {cv:.2f}, inconsistent", deduction))
                    total_score -= deduction

        # 5. 混合语言检测 / Mixed language detection
        has_zh = zh_chars > 0
        has_en = bool(re.search(r'[a-zA-Z]{2,}', text))
        if has_zh and has_en:
            # 中英混合，检查是否有适当的空格分隔
            mixed_patterns = re.findall(r'[\u4e00-\u9fff][a-zA-Z]|[a-zA-Z][\u4e00-\u9fff]', text)
            if mixed_patterns:
                bonus = 5.0
                total_score += bonus  # 中英混合是正常的，不扣分

        details = " + ".join([f"{d[0]}(-{d[1]:.0f})" for d in deductions]) if deductions else "可读性良好 / Readability is good"

        return ScoreDimension(
            name="可读性", name_en="Readability",
            score=clamp(total_score), weight=0.30,
            details=details,
        )

    def _generate_suggestions(self, result: ScoreResult) -> list[str]:
        """生成改进建议 / Generate improvement suggestions.

        基于各维度评分生成针对性的改进建议。
        Generates targeted improvement suggestions based on dimension scores.

        Args:
            result: 评分结果 / Score result

        Returns:
            建议列表 / List of suggestions
        """
        suggestions: list[str] = []

        # 清洁度建议 / Cleanliness suggestions
        if result.cleanliness.score < 60:
            suggestions.append("建议使用 deep 或 aggressive 模式清洗文本以去除冗余内容 / Consider using deep or aggressive mode to remove redundant content")
        elif result.cleanliness.score < 80:
            suggestions.append("建议使用 basic 模式清洗文本以去除填充词和多余空白 / Consider using basic mode to remove filler words and extra whitespace")

        if result.cleanliness.score < 90:
            if "思考标签" in result.cleanliness.details:
                suggestions.append("建议去除思考标签（<think...</think）以提升清洁度 / Consider removing think tags to improve cleanliness")
            if "填充词" in result.cleanliness.details:
                suggestions.append("建议去除填充词（如'当然可以'、'好的'等）以提升简洁度 / Consider removing filler words to improve conciseness")

        # 结构化建议 / Structure suggestions
        if result.structure.score < 60:
            suggestions.append("建议添加标题、列表或代码块等结构化元素 / Consider adding structural elements like headers, lists, or code blocks")
        elif result.structure.score < 80:
            suggestions.append("建议优化文档结构，添加更多层级标题或列表 / Consider optimizing document structure with more headings or lists")

        # 可读性建议 / Readability suggestions
        if result.readability.score < 60:
            suggestions.append("建议拆分过长的句子和段落以提升可读性 / Consider splitting long sentences and paragraphs to improve readability")
        elif result.readability.score < 80:
            suggestions.append("建议调整句子长度，保持段落长度适中 / Consider adjusting sentence length and keeping paragraphs moderate")

        # 综合建议 / Overall suggestions
        if result.overall >= 90:
            suggestions.append("文本质量优秀，无需额外处理 / Text quality is excellent, no additional processing needed")
        elif result.overall >= 75:
            suggestions.append("文本质量良好，轻微优化即可 / Text quality is good, minor optimization recommended")

        return suggestions
