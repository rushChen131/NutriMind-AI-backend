from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # LLM (OpenAI compatible)
    openai_base_url: str = "https://api.openai.com/v1"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"

    # Storage
    chroma_persist_dir: str = "./.chroma"
    database_url: str = "sqlite+aiosqlite:///./app.db"

    # App
    app_env: str = "dev"
    log_level: str = "INFO"


settings = Settings()

