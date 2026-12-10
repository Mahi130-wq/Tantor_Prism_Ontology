"""Application settings loaded from .env and config/prism.yaml."""

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT_DIR / "config"


class Settings(BaseSettings):
    """Environment-backed settings for Track A Auto Ontology."""

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    debug: bool = False
    log_level: str = "INFO"
    hospital_id: int = 12
    graph_version: str = "HCO-1.0-g20261210"

    source_mode: str = "excel"
    pg_url: str = ""
    iris_url: str = ""

    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_username: str = "neo4j"
    neo4j_password: str = ""
    neo4j_database: str = "neo4j"

    default_llm_provider: str = "groq"
    default_llm_model: str = "llama-3.3-70b-versatile"
    llm_temperature: float = 0.0

    groq_api_key: str = ""
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    tantor_llm_base_url: str = ""
    tantor_llm_api_key: str = ""

    artifacts_dir: Path = Field(default=ROOT_DIR / "artifacts" / "runs")
    ontology_output_dir: Path = Field(default=ROOT_DIR / "track_a" / "ontology")
    review_queue_dir: Path = Field(default=ROOT_DIR / "data" / "review")


def load_yaml_config(filename: str) -> dict[str, Any]:
    """Load a YAML file from the config/ directory."""
    path = CONFIG_DIR / filename
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
