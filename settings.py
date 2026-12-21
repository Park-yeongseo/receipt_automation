import os
from pydantic_settings import BaseSettings
from typing import Optional


class BaseConfig(BaseSettings):

    openai_api_key: str = ""
    openai_model: str = ""

    allowed: set = {"image/jpeg", "image/png", "image/webp"}
    max_size: int = 10 * 1024 * 1024

    class Config:
        env_file_encoding = "utf-8"
        env_file = ".env"
        extra = 'ignore'


settings = BaseConfig()
