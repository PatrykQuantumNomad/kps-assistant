import logging
import os
from unittest.mock import patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.runner import create_app


@pytest.fixture(scope="module")
def mock_env_vars():
    """Mock environment variables for testing."""
    env_vars = {
        "db_user": "test",
        "db_pass": "test",
        "db_name": "test",
        "export_bucket_name": "export-bucket",
        "sa_key_path": "sa-path",
    }
    with patch.dict(os.environ, env_vars):
        yield


@pytest.fixture
def app(mock_env_vars) -> FastAPI:
    """Create and return a FastAPI application instance."""
    return create_app()


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    """Create and return a test client for the FastAPI"""
    return TestClient(app)


def test_setup_settings(app: FastAPI):
    """Test if settings are correctly set."""
    assert hasattr(app.state, "settings")
    assert app.state.settings is not None


def test_logger_configurations(app: FastAPI):
    """Test if the logger configurations are set correctly."""
    app_logger = logging.getLogger("app")
    ta_logger = logging.getLogger("kubert")

    # Checking if the levels are set correctly
    log_level = app.state.settings.app_log_level.upper()
    assert app_logger.level == getattr(logging, log_level)
    assert ta_logger.level == getattr(logging, log_level)

    # Check the handlers for the loggers
    assert len(app_logger.handlers) > 0
    assert len(ta_logger.handlers) > 0


def test_healthcheck_endpoint(client: TestClient):
    """Test the healthcheck endpoint."""
    response = client.get("/healthcheck")
    assert response.status_code == 200
    assert response.json() == {"status": "Healthy"}


def test_root_endpoint(client: TestClient):
    """Test the default root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "Welcome to the Kubert Assistant SQL command runner!" in response.text
