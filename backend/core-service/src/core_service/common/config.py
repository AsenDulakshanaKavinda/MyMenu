from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent.parent.parent
CONFIG_PATH = ROOT / "config" / "config.yaml"
ENV_PATH = ROOT / ".env"


# --------------------------------------------------
# Environment secrets (.env)
# --------------------------------------------------
class Secrets(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_PATH,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: Literal["local", "staging", "prod"] = "local"
    log_level: str = "INFO"

    database_url_async: str | None = None
    if database_url_async is None:
        database_url_async = "postgresql+asyncpg://admin:1234@localhost:5432/postgres"



# --------------------------------------------------
# Application configuration (config.yaml)
# --------------------------------------------------
class AppConfig(BaseModel):
    name: str
    version: str


class Config(BaseModel):
    config: AppConfig
    settings: Secrets


# --------------------------------------------------
# YAML loader
# --------------------------------------------------
def _yaml(path: Path) -> dict:
    resolved_path = path if path.is_absolute() else ROOT / path

    try:
        with resolved_path.open("r", encoding="utf-8") as file:
            data = yaml.safe_load(file)

    except FileNotFoundError:
        raise FileNotFoundError(f"Config file not found: {resolved_path}")

    if not isinstance(data, dict):
        raise TypeError(
            f"Invalid YAML configuration in {resolved_path}: expected a YAML mapping."
        )

    return data


# --------------------------------------------------
# Settings loader
# --------------------------------------------------
@lru_cache(maxsize=1)
def get_settings() -> Config:
    """
    Load application configuration from config.yaml
    and environment secrets from .env.

    Settings are cached after the first load.
    """

    yaml_config = _yaml(CONFIG_PATH)

    app = AppConfig(
        name=yaml_config["name"],
        version=yaml_config["version"],
    )

    secrets = Secrets()

    return Config(
        settings=secrets,
        config=app,
    )
