import time
from typing import Any, Dict
from volcengine.ark import Ark

from .config import VolcengineConfig

class VolcengineClient:
    def __init__(self, config: VolcengineConfig = None):
        self.config = config or VolcengineConfig()
        self.client = Ark(
            api_key=self.config.api_key,
            api_secret=self.config.secret_key
        )

    def chat_completion(self, model: str, messages: list, max_tokens: int = 1024):
        for attempt in range(self.config.max_retries):
            try:
                response = self.client.chat.completions.create(
                    model=model,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=0.3
                )
                return response.choices[0].message.content
            except Exception as e:
                if attempt == self.config.max_retries - 1:
                    raise e
                time.sleep(1)
