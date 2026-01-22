import time
from typing import Any, Dict
from volcengine.maas.v2 import MaasService

from .config import VolcengineConfig

class VolcengineClient:
    def __init__(self, config: VolcengineConfig = None):
        self.config = config or VolcengineConfig()
        self.client = MaasService(
            host="maas-api.ml-platform-cn-beijing.volces.com",
            region="cn-north-1"
        )
        if self.config.api_key:
            self.client.set_apikey(self.config.api_key)

    def chat_completion(self, model: str, messages: list, max_tokens: int = 1024):
        for attempt in range(self.config.max_retries):
            try:
                req = {
                    "model": model,
                    "messages": messages,
                    "max_tokens": max_tokens,
                    "temperature": 0.3
                }
                response = self.client.chat("ep-20260122-123456", req)
                return response.choices[0].message.content
            except Exception as e:
                if attempt == self.config.max_retries - 1:
                    raise e
                time.sleep(1)
