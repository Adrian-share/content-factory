"""语言检测模块。"""

import re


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
