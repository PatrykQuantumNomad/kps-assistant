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

    keycloak_client_id: str = "lobechat"

    app_name: str = "sql-server-runner"
    app_version: str = "1.0.0"

    db_user: str
    db_pass: str
    db_name: str
    db_host: str = "localhost"
    db_port: int = 1433
    db_pool_size: int = 10
    db_pool_overflow: int = 5
    pool_timeout: int = 30
    pool_recycle: int = 1800

    export_bucket_name: str
    sa_key_path: str

    model_config = SettingsConfigDict(env_file=".env")
