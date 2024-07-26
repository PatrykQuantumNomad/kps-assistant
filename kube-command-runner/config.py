"""
This module provides a Pydantic-based settings configuration.

It reads the configuration values from environment variables,
with a fallback to a `.env` file.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration settings."""

    host: str = "0.0.0.0"
    port: int = 3000

    server_log_level: str = "info"
    app_log_level: str = "debug"
    logging_path: str = "logging.json"

    service_port: str = "9003"
    service_name: str = "opencost"
    kubecost_namespace: str = "kubert-observability"
    keycloak_client: str = "lobechat"

    app_name: str = "command-runner"
    app_version: str = "1.0.0"

    build_type: str = "private"

    model_config = SettingsConfigDict(env_file=".env")
