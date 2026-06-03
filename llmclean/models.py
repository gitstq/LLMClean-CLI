"""
LLMClean-CLI - 数据模型定义 / Data Model Definitions

本模块定义了LLMClean-CLI中使用的所有数据模型，包括清洗结果、提取结果、
格式化结果和评分结果等核心数据结构。

This module defines all data models used in LLMClean-CLI, including clean results,
extract results, format results, and score results.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any


__all__ = [
    "CleanResult",
    "ExtractResult",
    "ExtractType",
    "FormatResult",
    "OutputFormat",
    "ScoreResult",
    "CleanMode",
    "CleanStats",
]


class CleanMode(str, Enum):
    """清洗模式枚举 / Cleaning mode enumeration."""
    LIGHT = "light"
    BASIC = "basic"
    DEEP = "deep"
    AGGRESSIVE = "aggressive"
    CUSTOM = "custom"


class ExtractType(str, Enum):
    """提取类型枚举 / Extraction type enumeration."""
    JSON = "json"
    CODE = "code"
    MARKDOWN = "markdown"
    URL = "url"
    LIST = "list"
    TABLE = "table"


class OutputFormat(str, Enum):
    """输出格式枚举 / Output format enumeration."""
    JSON = "json"
    MARKDOWN = "markdown"
    PLAIN = "plain"
    HTML = "html"


@dataclass
class CleanStats:
    """清洗统计信息 / Cleaning statistics.

    Attributes:
        removed_chars: 移除的字符数 / Number of characters removed
        removed_lines: 移除的行数 / Number of lines removed
        removed_think_tags: 移除的思考标签数 / Number of think tags removed
        removed_filler_words: 移除的填充词数 / Number of filler words removed
        removed_duplicates: 移除的重复段落数 / Number of duplicate paragraphs removed
        fixed_code_blocks: 修复的代码块数 / Number of code blocks fixed
        safety_flags: 安全标记数 / Number of safety flags raised
        original_length: 原文长度 / Original text length
        cleaned_length: 清洗后长度 / Cleaned text length
    """
    removed_chars: int = 0
    removed_lines: int = 0
    removed_think_tags: int = 0
    removed_filler_words: int = 0
    removed_duplicates: int = 0
    fixed_code_blocks: int = 0
    safety_flags: int = 0
    original_length: int = 0
    cleaned_length: int = 0

    @property
    def reduction_ratio(self) -> float:
        """计算缩减比率 / Calculate reduction ratio.

        Returns:
            缩减比率（0.0-1.0） / Reduction ratio (0.0-1.0)
        """
        if self.original_length == 0:
            return 0.0
        return 1.0 - (self.cleaned_length / self.original_length)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典 / Convert to dictionary."""
        data = asdict(self)
        data["reduction_ratio"] = self.reduction_ratio
        return data


@dataclass
class CleanResult:
    """清洗结果 / Cleaning result.

    Attributes:
        original: 原始文本 / Original text
        cleaned: 清洗后文本 / Cleaned text
        mode: 使用的清洗模式 / Cleaning mode used
        stats: 清洗统计信息 / Cleaning statistics
        safety_warnings: 安全警告列表 / List of safety warnings
    """
    original: str = ""
    cleaned: str = ""
    mode: CleanMode = CleanMode.BASIC
    stats: CleanStats = field(default_factory=CleanStats)
    safety_warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典 / Convert to dictionary."""
        return {
            "original": self.original,
            "cleaned": self.cleaned,
            "mode": self.mode.value,
            "stats": self.stats.to_dict(),
            "safety_warnings": self.safety_warnings,
        }

    def to_json(self, indent: int = 2) -> str:
        """转换为JSON字符串 / Convert to JSON string.

        Args:
            indent: JSON缩进空格数 / Number of spaces for JSON indentation

        Returns:
            JSON格式字符串 / JSON formatted string
        """
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


@dataclass
class ExtractResult:
    """提取结果 / Extraction result.

    Attributes:
        extract_type: 提取类型 / Extraction type
        content: 提取的内容 / Extracted content
        start_pos: 起始位置（字符偏移）/ Start position (character offset)
        end_pos: 结束位置（字符偏移）/ End position (character offset)
        confidence: 置信度（0.0-1.0）/ Confidence score (0.0-1.0)
        language: 语言标识（用于代码块）/ Language identifier (for code blocks)
        metadata: 额外元数据 / Additional metadata
    """
    extract_type: ExtractType = ExtractType.JSON
    content: str = ""
    start_pos: int = 0
    end_pos: int = 0
    confidence: float = 1.0
    language: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """转换为字典 / Convert to dictionary."""
        return {
            "type": self.extract_type.value,
            "content": self.content,
            "start_pos": self.start_pos,
            "end_pos": self.end_pos,
            "confidence": self.confidence,
            "language": self.language,
            "metadata": self.metadata,
        }

    def to_json(self, indent: int = 2) -> str:
        """转换为JSON字符串 / Convert to JSON string."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


@dataclass
class FormatResult:
    """格式化结果 / Format result.

    Attributes:
        content: 格式化后的内容 / Formatted content
        format_type: 目标格式类型 / Target format type
        original_format: 原始格式类型 / Original format type
        success: 是否成功 / Whether formatting was successful
        error_message: 错误信息 / Error message
    """
    content: str = ""
    format_type: OutputFormat = OutputFormat.MARKDOWN
    original_format: OutputFormat = OutputFormat.PLAIN
    success: bool = True
    error_message: str = ""

    def to_dict(self) -> dict[str, Any]:
        """转换为字典 / Convert to dictionary."""
        return {
            "content": self.content,
            "format_type": self.format_type.value,
            "original_format": self.original_format.value,
            "success": self.success,
            "error_message": self.error_message,
        }

    def to_json(self, indent: int = 2) -> str:
        """转换为JSON字符串 / Convert to JSON string."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


@dataclass
class ScoreDimension:
    """评分维度 / Score dimension.

    Attributes:
        name: 维度名称 / Dimension name
        name_en: 英文名称 / English name
        score: 分数（0-100）/ Score (0-100)
        weight: 权重（0.0-1.0）/ Weight (0.0-1.0)
        details: 详细说明 / Detailed description
    """
    name: str = ""
    name_en: str = ""
    score: float = 0.0
    weight: float = 1.0
    details: str = ""

    def to_dict(self) -> dict[str, Any]:
        """转换为字典 / Convert to dictionary."""
        return {
            "name": self.name,
            "name_en": self.name_en,
            "score": self.score,
            "weight": self.weight,
            "details": self.details,
        }


@dataclass
class ScoreResult:
    """评分结果 / Score result.

    Attributes:
        cleanliness: 清洁度评分 / Cleanliness score
        structure: 结构化评分 / Structure score
        readability: 可读性评分 / Readability score
        overall: 综合评分 / Overall score
        suggestions: 改进建议列表 / List of improvement suggestions
    """
    cleanliness: ScoreDimension = field(default_factory=lambda: ScoreDimension(
        name="清洁度", name_en="Cleanliness", score=0.0, weight=0.35
    ))
    structure: ScoreDimension = field(default_factory=lambda: ScoreDimension(
        name="结构化", name_en="Structure", score=0.0, weight=0.35
    ))
    readability: ScoreDimension = field(default_factory=lambda: ScoreDimension(
        name="可读性", name_en="Readability", score=0.0, weight=0.30
    ))
    overall: float = 0.0
    suggestions: list[str] = field(default_factory=list)

    def calculate_overall(self) -> float:
        """计算综合评分 / Calculate overall score.

        Returns:
            加权综合评分 / Weighted overall score
        """
        self.overall = (
            self.cleanliness.score * self.cleanliness.weight
            + self.structure.score * self.structure.weight
            + self.readability.score * self.readability.weight
        )
        return self.overall

    def to_dict(self) -> dict[str, Any]:
        """转换为字典 / Convert to dictionary."""
        return {
            "cleanliness": self.cleanliness.to_dict(),
            "structure": self.structure.to_dict(),
            "readability": self.readability.to_dict(),
            "overall": round(self.overall, 1),
            "suggestions": self.suggestions,
        }

    def to_json(self, indent: int = 2) -> str:
        """转换为JSON字符串 / Convert to JSON string."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)
