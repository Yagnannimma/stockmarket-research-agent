from functools import lru_cache
from pydantic import BaseSettings, AnyHttpUrl
from typing import List, Optional


class Settings(BaseSettings):
    app_name: str = "Stock Market Agent"
    database_url: str = "postgresql+asyncpg://postgres:postgres@db:5432/stockagent"
    secret_key: str = "supersecretkey"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    openai_api_key: Optional[str] = None
    cors_origins: List[AnyHttpUrl] = ["http://localhost:8501", "http://127.0.0.1:8501"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
