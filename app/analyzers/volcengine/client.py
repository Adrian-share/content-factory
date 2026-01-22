import time
from openai import OpenAI

from .config import VolcengineConfig


class VolcengineClient:
    def __init__(self, config: VolcengineConfig = None):
        self.config = config or VolcengineConfig()
        self.client = OpenAI(
            api_key=self.config.api_key,
            base_url="https://ark.cn-beijing.volces.com/api/v3",
        )

    def chat_completion(self, model: str, messages: list, max_tokens: int = 1024):
        """
        调用火山引擎 Chat API (OpenAI 兼容接口)

        Args:
            model: 模型别名（如 "doubao-pro", "doubao-lite"）
            messages: 消息列表
            max_tokens: 最大 token 数
        """
        endpoint_id = VolcengineConfig.get_endpoint_id(model)
        if not endpoint_id:
            raise ValueError(f"Unknown model: {model}, no endpoint_id found in config")

        for attempt in range(self.config.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=endpoint_id,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=0.3,
                )
                return response.choices[0].message.content
            except Exception as e:
                if attempt == self.config.max_retries - 1:
                    raise e
                time.sleep(1)
