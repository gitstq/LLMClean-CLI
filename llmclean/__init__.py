"""
LLMClean-CLI - 轻量级终端LLM输出智能清洗与结构化引擎
Lightweight Terminal LLM Output Intelligent Cleaning & Structuring Engine

零外部依赖，纯Python标准库实现。
Zero external dependencies, pure Python standard library implementation.

Usage:
    from llmclean import Cleaner, Extractor, Formatter, Scorer

    cleaner = Cleaner(mode="basic")
    result = cleaner.clean("<think思考过程</think好的，让我来回答你的问题。")
    print(result.cleaned)
"""

from __future__ import annotations

__version__ = "1.0.0"
__author__ = "LLMClean Team"
__description__ = "轻量级终端LLM输出智能清洗与结构化引擎"
__description_en__ = "Lightweight Terminal LLM Output Intelligent Cleaning & Structuring Engine"
__license__ = "MIT"
__python_requires__ = ">=3.10"

from .cleaner import Cleaner
from .extractor import Extractor
from .formatter import Formatter
from .models import (
    CleanMode,
    CleanResult,
    CleanStats,
    ExtractResult,
    ExtractType,
    FormatResult,
    OutputFormat,
    ScoreDimension,
    ScoreResult,
)
from .scorer import Scorer

__all__ = [
    # 版本信息 / Version info
    "__version__",
    "__author__",
    "__description__",
    "__license__",
    # 核心引擎 / Core engines
    "Cleaner",
    "Extractor",
    "Formatter",
    "Scorer",
    # 数据模型 / Data models
    "CleanMode",
    "CleanResult",
    "CleanStats",
    "ExtractResult",
    "ExtractType",
    "FormatResult",
    "OutputFormat",
    "ScoreDimension",
    "ScoreResult",
]
