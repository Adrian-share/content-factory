"""语言检测模块。"""

import re
from typing import Any


def is_english_content(text: str) -> bool:
    """检测文本是否主要由英文组成"""
    if not text or len(text.strip()) < 10:
        return False

    # 移除 HTML 标签
    clean_text = re.sub(r"<[^>]+>", "", text)

    # 统计英文字符比例
    english_chars = re.findall(r"[a-zA-Z\s]", clean_text)
    total_chars = len(clean_text.strip())

    if total_chars == 0:
        return False

    english_ratio = len(english_chars) / total_chars

    return english_ratio >= 0.7


def extract_language_info(entry: Any) -> str:
    """从条目信息中提取语言信息"""
    if hasattr(entry, "language") and entry.language:
        return entry.language

    # 尝试从标签中提取语言
    if hasattr(entry, "tags") and entry.tags:
        language_patterns = ["python", "javascript", "java", "go", "rust"]
        for tag in entry.tags:
            for lang in language_patterns:
                if lang in tag.lower():
                    return lang.capitalize()

    return "Unknown"
