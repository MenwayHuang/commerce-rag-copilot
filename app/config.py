from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "commerce-rag-copilot"
    embedding_dim: int = 128
    default_top_k: int = 4
    seed_sample_data: bool = True

    vector_backend: Literal["memory", "pgvector"] = "memory"
    postgres_dsn: str = "postgresql://postgres:postgres@localhost:5432/commerce_rag_copilot"

    embedding_provider: Literal["hash", "openai_compatible"] = "hash"
    llm_provider: Literal["mock", "openai_compatible"] = "mock"
    openai_base_url: str = "https://api.openai.com/v1"
    openai_api_key: str | None = None
    openai_chat_model: str = "your-chat-model"
    openai_embedding_model: str = "your-embedding-model"
    request_timeout_seconds: float = 30.0
    postgres_connect_retries: int = 10
    postgres_connect_retry_interval_seconds: float = 2.0

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
