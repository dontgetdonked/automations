from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    instagram_verify_token: str
    instagram_page_access_token: str
    instagram_graph_api_version: str = "v21.0"

    groq_api_key: str
    groq_model: str = "llama-3.3-70b-versatile"

    telegram_bot_token: str
    telegram_manager_chat_id: str

    database_url: str

    @field_validator("database_url")
    @classmethod
    def _use_asyncpg_driver(cls, v: str) -> str:
        # Railway's Postgres plugin injects postgres:// or postgresql://;
        # SQLAlchemy's async engine needs the +asyncpg driver explicitly.
        if v.startswith("postgres://"):
            return "postgresql+asyncpg://" + v[len("postgres://"):]
        if v.startswith("postgresql://"):
            return "postgresql+asyncpg://" + v[len("postgresql://"):]
        return v


settings = Settings()
