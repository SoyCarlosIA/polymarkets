from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Infrastructure
    database_url: str = "postgresql+asyncpg://poly:polymarket_dev@localhost:5432/polymarket"
    redis_url: str = "redis://localhost:6379/0"

    # Security
    secret_key: str = "CHANGE-ME-generate-with-Fernet.generate_key()"
    jwt_secret: str = "CHANGE-ME-generate-with-secrets.token_hex(32)"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 30

    # Polymarket API
    gamma_api_url: str = "https://gamma-api.polymarket.com"
    clob_api_url: str = "https://clob.polymarket.com"
    clob_ws_url: str = "wss://ws-subscriptions-clob.polymarket.com/ws/market"
    graph_api_url: str = "https://api.thegraph.com/subgraphs/name/polymarket/matic-markets"

    # App
    environment: str = "development"
    log_level: str = "INFO"
    cors_origins: list[str] = ["http://localhost:5173"]

    @property
    def is_dev(self) -> bool:
        return self.environment == "development"


@lru_cache
def get_settings() -> Settings:
    return Settings()
