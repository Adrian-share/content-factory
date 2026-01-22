"""质量评分分析器。"""
from typing import Any
import json
from app.analyzers.base import BaseAnalyzer
from app.analyzers.volcengine.client import VolcengineClient
from app.analyzers.scoring import ScoringSystem


class ScoreAnalyzer(BaseAnalyzer):
    """质量评分分析器，使用火山引擎 Maas 服务生成项目质量评分。"""

    def __init__(self, client: VolcengineClient):
        self.client = client

    def analyze(self, entry: Any) -> float:
        """分析条目并生成质量评分。"""
        # 加载提示模板
        with open("config/prompts/score.txt", "r", encoding="utf-8") as f:
            prompt_template = f.read()

        # 解析标签
        if isinstance(entry.tags, str):
            tags = json.loads(entry.tags)
        else:
            tags = entry.tags or []

        # 格式化提示
        prompt = prompt_template.format(
            title=entry.title,
            description=entry.description or "",
            tags=", ".join(tags),
            stars=entry.stars or 0
        )

        # 调用火山引擎 Maas 服务
        try:
            response = self.client.chat_completion(
                model="doubao-pro",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=10
            )

            # 解析分数
            score = float(response.strip())
            # 确保分数在 0-100 范围内
            return max(0, min(100, score))
        except Exception as e:
            print(f"评分生成失败: {str(e)}")
            return 50.0  # 默认返回中等分数
