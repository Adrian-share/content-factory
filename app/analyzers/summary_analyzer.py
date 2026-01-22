"""摘要生成分析器。"""
from typing import Any, Dict
from app.analyzers.base import BaseAnalyzer
from app.analyzers.volcengine.client import VolcengineClient
import json


class SummaryAnalyzer(BaseAnalyzer):
    """摘要生成分析器，使用火山引擎 Maas 服务生成内容摘要。"""

    def __init__(self, client: VolcengineClient):
        self.client = client

    def analyze(self, entry: Any) -> str:
        """分析条目并生成摘要。"""
        # 加载提示模板
        with open("config/prompts/summary.txt", "r", encoding="utf-8") as f:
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
                model="doubao-light",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200
            )
            return response.strip()
        except Exception as e:
            print(f"摘要生成失败: {str(e)}")
            return ""
