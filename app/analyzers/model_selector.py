"""模型选择器。"""

from typing import Any


def select_model(entry: Any) -> str:
    """根据内容特征选择合适的模型"""
    if (
        hasattr(entry, "language")
        and entry.language
        and entry.language.lower() != "english"
    ):
        return "skip"

    content_length = len(entry.title + " " + (entry.description or ""))

    if content_length > 1000:
        return "doubao-pro"

    if hasattr(entry, "stars") and entry.stars and entry.stars > 1000:
        return "doubao-pro"

    return "doubao-light"
