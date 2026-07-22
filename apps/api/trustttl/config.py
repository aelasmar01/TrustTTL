from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration with fake providers as the safe local default."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "local"
    demo_mode: bool = True
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    database_url: str = ""
    cockroach_cluster_name: str = ""
    cockroach_database: str = "trustttl"
    aws_region: str = "us-east-1"
    bedrock_text_model_id: str = ""
    bedrock_embedding_model_id: str = "amazon.titan-embed-text-v2:0"
    evidence_bucket: str = ""
    demo_actor_id: str = "demo-analyst"
    demo_actor_name: str = "Demo Analyst"
    demo_clock_start: str = "2026-07-01T12:00:00Z"
    renewal_warning_days: int = Field(default=14, ge=1)
    removal_delay_seconds: int = Field(default=2, ge=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()

