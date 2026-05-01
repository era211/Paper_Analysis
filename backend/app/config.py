from typing import List
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "AI驱动的科研论文智能阅读与对比分析系统"
    app_version: str = "1.0.0"
    debug: bool = True

    database_url: str = "sqlite:///./paper_analysis.db"

    openai_api_key: str = ""
    openai_model: str = "gpt-4-turbo-preview"
    openai_temperature: float = 0.7
    openai_max_tokens: int = 4096

    max_upload_size: int = 52428800
    upload_dir: str = "./uploads"

    cors_origins: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
