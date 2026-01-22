from pydantic_settings import BaseSettings
from pydantic import ConfigDict
import yaml
from pathlib import Path


def load_ai_config():
    """从 config/ai_config.yaml 加载配置"""
    config_path = (
        Path(__file__).parent.parent.parent.parent / "config" / "ai_config.yaml"
    )
    if config_path.exists():
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    return {}


class VolcengineConfig(BaseSettings):
    api_key: str = ""
    region: str = "cn-beijing"
    timeout: int = 30
    max_retries: int = 3

    model_config = ConfigDict(env_prefix="VOLCENGINE_")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 从 YAML 配置加载 API Key
        ai_config = load_ai_config()
        if not self.api_key and ai_config.get("volcengine", {}).get("api_key"):
            self.api_key = ai_config["volcengine"]["api_key"]

    @staticmethod
    def get_endpoint_id(model_alias: str) -> str:
        """根据模型别名获取 endpoint ID"""
        ai_config = load_ai_config()
        models = ai_config.get("models", {})
        if model_alias in models:
            return models[model_alias].get("endpoint_id", "")
        # 默认返回 doubao-lite 的 endpoint
        return models.get("doubao-lite", {}).get("endpoint_id", "")

    @staticmethod
    def get_default_model(task: str) -> str:
        """根据任务类型获取默认模型"""
        ai_config = load_ai_config()
        defaults = ai_config.get("default_models", {})
        return defaults.get(task, "doubao-lite")
