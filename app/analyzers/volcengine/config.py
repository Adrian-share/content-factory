from pydantic_settings import BaseSettings

class VolcengineConfig(BaseSettings):
    api_key: str = ""
    secret_key: str = ""
    region: str = "cn-north-1"
    timeout: int = 30
    max_retries: int = 3

    class Config:
        env_prefix = "VOLCENGINE_"
