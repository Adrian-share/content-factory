"""质量评分系统。"""

from typing import Any, Dict


class ScoringSystem:
    """质量评分系统，用于计算项目的综合评分。"""

    @staticmethod
    def calculate_score(analysis: Dict[str, Any]) -> float:
        """计算综合评分（0-100分）"""
        weights = {
            "technical_innovation": 0.3,
            "practical_value": 0.25,
            "project_maturity": 0.2,
            "learning_value": 0.15,
            "maintainability": 0.1,
        }

        score = 0
        for factor, weight in weights.items():
            score += analysis.get(factor, 0) * weight

        return round(score, 1)

    @staticmethod
    def rate_technical_innovation(entry: Any) -> int:
        """评估技术创新性（0-100分）"""
        score = 50

        if "ai" in entry.tags.lower() or "ml" in entry.tags.lower():
            score += 20
        if entry.stars > 5000:
            score += 15

        return min(score, 100)

    @staticmethod
    def rate_practical_value(entry: Any) -> int:
        """评估实用性（0-100分）"""
        score = 50

        practical_keywords = ["tool", "library", "framework", "utility"]
        for keyword in practical_keywords:
            if (
                keyword in entry.title.lower()
                or keyword in (entry.description or "").lower()
            ):
                score += 20

        return min(score, 100)
