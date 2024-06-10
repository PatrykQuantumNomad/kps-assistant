"""
Integration tests for the Routes module.

For integration tests, we still mock the CommandService methods to isolate the route
handling and ensure the tests focus on the route logic and its interaction with the service.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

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


@pytest.mark.asyncio
async def test_execute_kubectl_valid_command():
    """Integration test for executing a valid kubectl command."""

    async def mock_process_and_execute_command(command):
        return "kubectl output"

    async def mock_is_valid_command(command):
        return True

    CommandService.process_and_execute_command = mock_process_and_execute_command
    CommandService.is_valid_command = mock_is_valid_command

    response = client.post("/command/kubectl", json={"command": "kubectl get pods"})

    assert response.status_code == 200
    assert response.json() == {"result": "kubectl output"}


@pytest.mark.asyncio
async def test_execute_kubectl_invalid_command():
    """Integration test for executing an invalid kubectl command."""

    async def mock_is_valid_command(command):
        return False

    CommandService.is_valid_command = mock_is_valid_command

    response = client.post("/command/kubectl", json={"command": "invalid command"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid kubectl command."}


@pytest.mark.asyncio
async def test_execute_popeye_valid_command():
    """Integration test for executing a valid popeye command."""

    async def mock_process_and_execute_command(command):
        return "popeye output"

    async def mock_is_valid_command(command):
        return True

    CommandService.process_and_execute_command = mock_process_and_execute_command
    CommandService.is_valid_command = mock_is_valid_command

    response = client.post("/command/popeye", json={"command": "popeye check"})

    assert response.status_code == 200
    assert response.json() == {"result": "popeye output"}


@pytest.mark.asyncio
async def test_execute_popeye_invalid_command():
    """Integration test for executing an invalid popeye command."""

    async def mock_is_valid_command(command):
        return False

    CommandService.is_valid_command = mock_is_valid_command

    response = client.post("/command/popeye", json={"command": "invalid command"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid popeye command."}
