"""
Unit tests for the Routes module.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.runner.services.routes import Routes, get_db

# Initialize the FastAPI app and Routes
app = FastAPI()
app.state.settings = {}  # Mock settings for the app

# Create a test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

routes = Routes(app)
app.include_router(routes.get_router())

client = TestClient(app)


@pytest.fixture
def command_service_mock():
    """Mock the execute_command function in RouteService."""
    with patch(
        "src.runner.services.routes_service.RouteService.execute_command",
        new_callable=AsyncMock,
    ) as execute_command_mock:
        yield execute_command_mock


def test_execute_kubectl_valid_command(command_service_mock):
    """Test executing a valid kubectl command."""
    # Setup mocks
    command_service_mock.return_value = JSONResponse(
        content={"result": "Processed markdown result"}
    )

    response = client.post(
        "/command/sql",
        json={"command": "select * from people", "is_export": False, "is_image": False},
    )

    assert response.status_code == 200
    assert response.json() == {"result": "Processed markdown result"}


def test_execute_kubectl_invalid_command(command_service_mock):
    """Test executing an invalid kubectl command."""
    command_service_mock.side_effect = HTTPException(
        status_code=400, detail="Invalid kubectl command."
    )

    response = client.post(
        "/command/sql", json={"command": "invalid command", "is_export": False, "is_image": False}
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid kubectl command."}
