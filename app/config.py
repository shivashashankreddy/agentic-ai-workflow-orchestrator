"""Application configuration for local-first execution."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings with safe local defaults."""

    app_name: str = "Enterprise Agentic AI Workflow Orchestrator"
    app_version: str = "0.1.0"
    audit_log_dir: Path = Field(default=Path("audit-logs"))
    evaluation_results_dir: Path = Field(default=Path("evaluation-results"))
    synthetic_ticket_dir: Path = Field(default=Path("data/synthetic_tickets"))
    synthetic_policy_dir: Path = Field(default=Path("data/synthetic_policies"))
    human_review_threshold: float = 0.72

    model_config = SettingsConfigDict(env_file=".env", env_prefix="ORCHESTRATOR_")


@lru_cache
def get_settings() -> Settings:
    return Settings()

