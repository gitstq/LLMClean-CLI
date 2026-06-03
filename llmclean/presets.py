"""
LLMClean-CLI - 预设配置 / Preset Configurations

本模块定义了LLMClean-CLI的所有预设配置，包括清洗模式预设、
填充词词典、冗余模式词典和安全过滤规则。

This module defines all preset configurations for LLMClean-CLI, including
cleaning mode presets, filler word dictionaries, redundancy pattern dictionaries,
and safety filtering rules.
"""

from __future__ import annotations

from typing import Any


__all__ = [
    "CLEAN_PRESETS",
    "FILLER_WORDS_ZH",
    "FILLER_WORDS_EN",
    "FILLER_PHRASES_ZH",
    "FILLER_PHRASES_EN",
    "THINK_TAG_PATTERNS",
    "REDUNDANCY_PATTERNS",
    "SAFETY_PATTERNS",
    "CODE_BLOCK_LANGUAGES",
    "get_preset",
    "get_custom_preset",
]


# ============================================================
# 填充词词典 / Filler Word Dictionaries
# ============================================================

FILLER_WORDS_ZH: list[str] = [
    "当然", "当然可以", "好的", "没问题", "让我来", "让我帮你",
    "我来帮你", "我来回答", "我来分析", "好的，让我", "没问题，让我",
    "当然可以，", "好的，", "没问题，", "嗯", "嗯嗯", "好的好的",
    "明白了", "了解了", "收到", "我知道了", "我明白了",
    "首先", "其次", "最后", "总而言之", "综上所述",
    "希望这对你有帮助", "希望以上内容对你有帮助",
    "希望这个回答对你有帮助", "希望能帮到你",
    "以上是我的回答", "以上是我的分析", "以上是我的建议",
    "如果你还有其他问题", "如果还有其他问题",
    "如有任何问题", "如有问题",
    "请随时告诉我", "请随时提问", "欢迎继续提问",
]

FILLER_WORDS_EN: list[str] = [
    "Sure", "Sure!", "Of course", "Of course!", "Certainly",
    "Absolutely", "Absolutely!", "Great question!",
    "Let me help you with that", "Let me think about that",
    "Let me break this down", "Let me explain",
    "I'd be happy to help", "I'd be happy to assist",
    "I'll help you with that", "Here's what I think",
    "Here's the thing", "Here's how",
    "To summarize", "In summary", "In conclusion",
    "First of all", "Moving on", "With that said",
    "I hope this helps!", "Hope this helps!",
    "Hope that helps!", "Let me know if you need anything else",
    "Feel free to ask", "Don't hesitate to ask",
    "Please let me know", "Thank you for your question",
]

FILLER_PHRASES_ZH: list[str] = [
    "当然可以，让我来帮你分析一下",
    "好的，让我来回答你的问题",
    "没问题，我来帮你处理",
    "好的好的，让我来详细说明",
    "明白了，让我来为你解答",
    "了解了，我来帮你分析",
    "收到，让我来处理这个问题",
    "当然，让我来详细解释",
    "好的，让我来详细分析一下这个问题",
    "没问题，让我来为你解答这个问题",
]

FILLER_PHRASES_EN: list[str] = [
    "Sure, I'd be happy to help you with that",
    "Of course, let me help you with that",
    "Certainly, let me break this down for you",
    "Absolutely, let me explain this to you",
    "Great question! Let me think about that",
    "I'd be happy to help! Let me explain",
    "Sure thing! Let me walk you through it",
    "Of course! Here's what you need to know",
    "Absolutely! Let me break this down",
    "I'll be happy to help you with that",
]

# ============================================================
# 思考标签与冗余模式 / Think Tags & Redundancy Patterns
# ============================================================

THINK_TAG_PATTERNS: list[str] = [
    r"<think[^>]*>.*?</think[^>]*>",
    r"<think[^>]*>.*?</think",
    r"<think.*?</think[^>]*>",
    r"<think.*?</think",
    r"<thinking[^>]*>.*?</thinking[^>]*>",
    r"<thinking[^>]*>.*?</thinking",
    r"<thinking.*?</thinking[^>]*>",
    r"<thinking.*?</thinking",
    r"<reasoning[^>]*>.*?</reasoning[^>]*>",
    r"<reasoning[^>]*>.*?</reasoning",
    r"<reason.*?</reason\s*>",
    r"<thought.*?</thought\s*>",
    r"<reflection.*?</reflection\s*>",
    r"<chain_of_thought.*?</chain_of_thought\s*>",
    r"<cot.*?</cot\s*>",
    r"\[think\].*?\[/think\]",
    r"\[thinking\].*?\[/thinking\]",
    r"```think.*?```",
]

REDUNDANCY_PATTERNS: list[str] = [
    r"^(.{50,})\n\1$",  # 连续重复行 / Consecutive duplicate lines
    r"(?s)(\n{3,})",  # 三个及以上连续空行 / 3+ consecutive blank lines
    r"[ \t]+$",  # 行尾空白 / Trailing whitespace
    r"^\s+$",  # 仅包含空白的行 / Lines with only whitespace
]

# ============================================================
# 安全过滤规则 / Safety Filter Rules
# ============================================================

SAFETY_PATTERNS: list[dict[str, Any]] = [
    {
        "name": "potential_injection",
        "name_zh": "潜在注入攻击",
        "pattern": r"(?i)(ignore\s+(previous|above)\s+(instructions?|prompts?))",
        "severity": "high",
    },
    {
        "name": "system_prompt_leak",
        "name_zh": "系统提示词泄露",
        "pattern": r"(?i)(system\s*prompt|you\s+are\s+(a|an|the)\s+(AI|assistant|bot|language\s+model))",
        "severity": "medium",
    },
    {
        "name": "pii_pattern",
        "name_zh": "个人身份信息",
        "pattern": r"\b\d{3}-\d{2}-\d{4}\b",  # SSN pattern
        "severity": "medium",
    },
    {
        "name": "email_pattern",
        "name_zh": "邮箱地址",
        "pattern": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "severity": "low",
    },
    {
        "name": "phone_pattern",
        "name_zh": "电话号码",
        "pattern": r"\b1[3-9]\d{9}\b",
        "severity": "medium",
    },
    {
        "name": "sql_injection_hint",
        "name_zh": "SQL注入提示",
        "pattern": r"(?i)(DROP\s+TABLE|DELETE\s+FROM|TRUNCATE\s+TABLE)\s+\w+",
        "severity": "high",
    },
]

# ============================================================
# 代码块语言列表 / Code Block Language List
# ============================================================

CODE_BLOCK_LANGUAGES: dict[str, list[str]] = {
    "python": ["def ", "import ", "from ", "class ", "print(", "# ", "self.",
               "if __name__", "lambda ", "yield ", "async def"],
    "javascript": ["function ", "const ", "let ", "var ", "=> ", "console.log",
                   "require(", "module.exports", "=== ", "!== "],
    "typescript": ["interface ", "type ", "enum ", ": string", ": number",
                    "readonly ", "as ", "implements ", "<T>"],
    "java": ["public class", "private ", "protected ", "System.out",
             "import java", "void main(", "new ArrayList", "@Override"],
    "go": ["func ", "package ", "import (", "fmt.Println", ":= ",
           "go func", "chan ", "struct {", "interface {"],
    "rust": ["fn ", "let mut", "impl ", "pub fn", "use std",
             "println!", "Vec<", "Option<", "Result<"],
    "c": ["#include", "int main(", "printf(", "malloc(", "sizeof(",
          "void ", "char *", "struct "],
    "cpp": ["#include", "std::cout", "std::vector", "class ",
            "namespace ", "template <", "auto ", "nullptr"],
    "ruby": ["def ", "end", "puts ", "require ", "class ",
             "attr_accessor", "do |", ".each do"],
    "php": ["<?php", "function ", "$this->", "echo ", "namespace ",
            "use ", "public function", "private function"],
    "shell": ["#!/bin/", "#!/usr/bin/env", "export ", "if [", "fi",
              "echo ", "grep ", "awk ", "sed ", "chmod "],
    "sql": ["SELECT ", "FROM ", "WHERE ", "INSERT INTO", "UPDATE ",
            "DELETE FROM", "CREATE TABLE", "ALTER TABLE", "JOIN "],
    "html": ["<!DOCTYPE", "<html", "<head>", "<body>", "<div", "<span",
             "<script", "<style", "</html>", "</body>"],
    "css": ["{", "}", "display:", "margin:", "padding:", "background:",
            "color:", "font-size:", "border:", "@media"],
    "yaml": ["---", "key:", "- ", "true", "false", "null", "  "],
    "json": ["{", "}", "[", "]", '": "', '", "', "true", "false", "null"],
    "markdown": ["# ", "## ", "### ", "- ", "* ", "> ", "```", "[", "](", "!["],
    "xml": ["<?xml", "<!DOCTYPE", "<xml", "</xml>", "xmlns=", "<![CDATA["],
    "dockerfile": ["FROM ", "RUN ", "COPY ", "WORKDIR ", "EXPOSE ",
                   "CMD ", "ENTRYPOINT ", "ENV ", "ARG "],
    "lua": ["local ", "function ", "end", "print(", "require ",
            "if ", "then", "else", "elseif "],
}

# ============================================================
# 清洗预设配置 / Cleaning Preset Configurations
# ============================================================

CLEAN_PRESETS: dict[str, dict[str, Any]] = {
    "light": {
        "name": "轻量清洗",
        "name_en": "Light Clean",
        "description": "仅去除思考标签和多余空白",
        "description_en": "Remove think tags and extra whitespace only",
        "remove_think_tags": True,
        "remove_filler_words": False,
        "remove_filler_phrases": False,
        "remove_duplicates": False,
        "fix_code_blocks": False,
        "normalize_whitespace": True,
        "merge_blank_lines": True,
        "safety_filter": False,
        "trim_lines": True,
    },
    "basic": {
        "name": "基础清洗",
        "name_en": "Basic Clean",
        "description": "去除思考标签、填充词和多余空白",
        "description_en": "Remove think tags, filler words, and extra whitespace",
        "remove_think_tags": True,
        "remove_filler_words": True,
        "remove_filler_phrases": True,
        "remove_duplicates": False,
        "fix_code_blocks": False,
        "normalize_whitespace": True,
        "merge_blank_lines": True,
        "safety_filter": False,
        "trim_lines": True,
    },
    "deep": {
        "name": "深度清洗",
        "name_en": "Deep Clean",
        "description": "全面清洗，包括去重和格式修复",
        "description_en": "Comprehensive cleaning including dedup and format fix",
        "remove_think_tags": True,
        "remove_filler_words": True,
        "remove_filler_phrases": True,
        "remove_duplicates": True,
        "fix_code_blocks": True,
        "normalize_whitespace": True,
        "merge_blank_lines": True,
        "safety_filter": True,
        "trim_lines": True,
    },
    "aggressive": {
        "name": "激进清洗",
        "name_en": "Aggressive Clean",
        "description": "最彻底的清洗，可能影响原始语义",
        "description_en": "Most thorough cleaning, may affect original semantics",
        "remove_think_tags": True,
        "remove_filler_words": True,
        "remove_filler_phrases": True,
        "remove_duplicates": True,
        "fix_code_blocks": True,
        "normalize_whitespace": True,
        "merge_blank_lines": True,
        "safety_filter": True,
        "trim_lines": True,
        "remove_section_headers": True,
        "remove_emojis": True,
        "shorten_long_paragraphs": True,
    },
    "custom": {
        "name": "自定义清洗",
        "name_en": "Custom Clean",
        "description": "用户自定义清洗规则",
        "description_en": "User-defined cleaning rules",
        "remove_think_tags": True,
        "remove_filler_words": True,
        "remove_filler_phrases": True,
        "remove_duplicates": True,
        "fix_code_blocks": True,
        "normalize_whitespace": True,
        "merge_blank_lines": True,
        "safety_filter": True,
        "trim_lines": True,
    },
}


def get_preset(mode: str) -> dict[str, Any]:
    """获取清洗预设配置 / Get cleaning preset configuration.

    Args:
        mode: 清洗模式名称 / Cleaning mode name

    Returns:
        预设配置字典 / Preset configuration dictionary

    Raises:
        ValueError: 当模式名称不存在时 / When mode name doesn't exist
    """
    if mode not in CLEAN_PRESETS:
        available = ", ".join(CLEAN_PRESETS.keys())
        raise ValueError(
            f"未知的清洗模式: '{mode}'。可用模式: {available}\n"
            f"Unknown cleaning mode: '{mode}'. Available modes: {available}"
        )
    return dict(CLEAN_PRESETS[mode])


def get_custom_preset(**overrides: Any) -> dict[str, Any]:
    """创建自定义预设配置 / Create custom preset configuration.

    基于basic预设，允许用户覆盖任意配置项。
    Based on the basic preset, allows users to override any configuration item.

    Args:
        **overrides: 要覆盖的配置项 / Configuration items to override

    Returns:
        自定义预设配置字典 / Custom preset configuration dictionary
    """
    preset = get_preset("basic")
    preset.update(overrides)
    preset["name"] = "自定义清洗"
    preset["name_en"] = "Custom Clean"
    return preset
