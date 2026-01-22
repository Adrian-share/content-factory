"""标签和分类分析器。"""

from typing import Any, List
import json
import yaml
from app.analyzers.base import BaseAnalyzer
from app.analyzers.volcengine.client import VolcengineClient


class TagAnalyzer(BaseAnalyzer):
    """标签和分类分析器，使用火山引擎 Maas 服务生成标签并进行分类。"""

    def __init__(self, client: VolcengineClient):
        self.client = client
        # 加载标签分类配置
        with open("config/tag_categories.yaml", "r", encoding="utf-8") as f:
            self.categories = yaml.safe_load(f)["categories"]

    def analyze(self, entry: Any) -> str:
        """分析条目并生成标签。"""
        # 加载提示模板
        with open("config/prompts/tags.txt", "r", encoding="utf-8") as f:
            prompt_template = f.read()

        # 解析现有标签
        if isinstance(entry.tags, str):
            existing_tags_list = json.loads(entry.tags)
        else:
            existing_tags_list = entry.tags or []

        # 格式化提示
        prompt = prompt_template.format(
            title=entry.title,
            description=entry.description or "",
            existing_tags=", ".join(existing_tags_list),
        )

        # 调用火山引擎 Maas 服务
        try:
            response = self.client.chat_completion(
                model="doubao-light",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100,
            )

            # 解析标签
            new_tags = self._parse_tags(response)
            combined_tags = list(set(existing_tags_list + new_tags))

            return json.dumps(combined_tags)
        except Exception as e:
            print(f"标签生成失败: {str(e)}")
            return json.dumps(existing_tags_list or [])

    def _parse_tags(self, text: str) -> List[str]:
        """解析 AI 返回的标签"""
        tags = []
        for line in text.strip().split("\n"):
            line = line.strip()
            if line and not line.startswith("#"):
                # 处理多种标签格式
                if "," in line:
                    tags.extend([tag.strip() for tag in line.split(",") if tag.strip()])
                elif " " in line:
                    tags.extend([tag.strip() for tag in line.split() if tag.strip()])
                else:
                    tags.append(line)

        return [tag.lower() for tag in tags if tag]

    def classify(self, entry: Any) -> str:
        """根据标签和内容对条目进行分类"""
        if isinstance(entry.tags, str):
            tags = json.loads(entry.tags)
        else:
            tags = entry.tags or []

        # 根据标签匹配分类
        for category in self.categories:
            for keyword in category["keywords"]:
                # 确保完全匹配或单词边界匹配，避免子字符串匹配
                if any(
                    keyword == tag.lower() or f" {keyword} " in f" {tag.lower()} "
                    for tag in tags
                ):
                    return category["name"]

        # 如果没有匹配到分类，返回默认分类
        return "其他"
