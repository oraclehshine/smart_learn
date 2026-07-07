from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///data/smart_learn.db"
    intent_model_name: str = "intent-router-small"
    approval_timeout_seconds: int = 300
    log_retention_days: int = 30

    tavily_api_key: str | None = None
    tavily_search_url: str = "https://api.tavily.com/search"

    llm_api_key: str | None = None
    llm_model: str = "gpt-5.4-mini"
    llm_base_url: str | None = None
    llm_timeout_seconds: int = 60
    llm_image_model: str = "gpt-image-2"

    mcp_enabled: bool = False
    mcp_config_path: str = "config/mcp_servers.local.yaml"
    mcp_connect_timeout_seconds: int = 10
    mcp_call_timeout_seconds: int = 30
    mcp_max_response_bytes: int = 2_097_152
    run_mcp_integration_tests: bool = False

    model_config = SettingsConfigDict(env_file=".env", env_prefix="AI_SERVICE_", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
