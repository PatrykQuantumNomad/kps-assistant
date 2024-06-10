"""
Unit tests for the Routes module.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from unittest.mock import AsyncMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.runner.services.commands_service import CommandService
from src.runner.services.routes import Routes

# Initialize the FastAPI app and Routes
app = FastAPI()
app.state.settings = {}  # Mock settings for the app
routes = Routes(app)
app.include_router(routes.get_router())

client = TestClient(app)


@pytest.fixture
def command_service_mock():
    """Mock required functions"""
    with patch(
        "src.runner.services.commands_service.CommandService.is_valid_command",
        new_callable=AsyncMock,
    ) as is_valid_command_mock:
        with patch(
            "src.runner.services.commands_service.CommandService.process_and_execute_command",
            new_callable=AsyncMock,
        ) as process_and_execute_command_mock:
            yield is_valid_command_mock, process_and_execute_command_mock


@pytest.mark.asyncio
async def test_execute_kubectl_valid_command(command_service_mock):
    """Test executing a valid kubectl command."""
    is_valid_command_mock, process_and_execute_command_mock = command_service_mock
    is_valid_command_mock.return_value = True
    process_and_execute_command_mock.return_value = "kubectl output"

    response = client.post("/command/kubectl", json={"command": "kubectl get pods"})

    assert response.status_code == 200
    assert response.json() == {"result": "kubectl output"}


def test_execute_kubectl_invalid_command(command_service_mock):
    """Test executing an invalid kubectl command."""
    is_valid_command_mock, _ = command_service_mock
    is_valid_command_mock.return_value = False

    response = client.post("/command/kubectl", json={"command": "invalid command"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid kubectl command."}


def test_execute_popeye_valid_command(command_service_mock):
    """Test executing a valid popeye command."""
    is_valid_command_mock, process_and_execute_command_mock = command_service_mock
    is_valid_command_mock.return_value = True
    process_and_execute_command_mock.return_value = "popeye output"

    response = client.post("/command/popeye", json={"command": "popeye check"})

    assert response.status_code == 200
    assert response.json() == {"result": "popeye output"}


def test_execute_popeye_invalid_command(command_service_mock):
    """Test executing an invalid popeye command."""
    is_valid_command_mock, _ = command_service_mock
    is_valid_command_mock.return_value = False

    response = client.post("/command/popeye", json={"command": "invalid command"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid popeye command."}
