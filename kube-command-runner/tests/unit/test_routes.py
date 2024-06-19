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

from src.runner.services.commands_processing_service import CommandProcessingService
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
        "src.runner.services.commands_service.CommandProcessingService.is_valid_command",
        new_callable=AsyncMock,
    ) as is_valid_command_mock:
        with patch(
            "src.runner.services.commands_service.CommandProcessingService.inspect_kubectl_command",
            new_callable=AsyncMock,
        ) as inspect_kubectl_command_mock:
            with patch(
                "src.runner.services.commands_service.CommandProcessingService.process_kubectl_command",
                new_callable=AsyncMock,
            ) as process_kubectl_command_mock:
                with patch(
                    "src.runner.services.commands_service.CommandService.process_and_execute_command",
                    new_callable=AsyncMock,
                ) as process_and_execute_command_mock:
                    with patch(
                        "src.runner.services.commands_service.CommandProcessingService.process_bash",
                        new_callable=AsyncMock,
                    ) as process_bash_mock:
                        with patch(
                            "src.runner.services.commands_service.CommandProcessingService.process_single_markdown_result",
                            new_callable=AsyncMock,
                        ) as process_single_markdown_result_mock:
                            yield (
                                is_valid_command_mock,
                                inspect_kubectl_command_mock,
                                process_kubectl_command_mock,
                                process_and_execute_command_mock,
                                process_bash_mock,
                                process_single_markdown_result_mock,
                            )


@pytest.mark.asyncio
async def test_execute_kubectl_valid_command(command_service_mock):
    """Test executing a valid kubectl command."""
    (
        is_valid_command_mock,
        inspect_kubectl_command_mock,
        ensure_output_yaml_mock,
        process_and_execute_command_mock,
        process_bash_mock,
        process_single_markdown_result_mock,
    ) = command_service_mock

    # Setup mocks
    is_valid_command_mock.return_value = True
    inspect_kubectl_command_mock.return_value = {"supports_output_flag": True}
    ensure_output_yaml_mock.return_value = "kubectl get pods -o yaml"
    process_and_execute_command_mock.return_value = '"mock": "test"'
    process_bash_mock.return_value = "Processed bash output"
    process_single_markdown_result_mock.return_value = "Processed markdown result"

    response = client.post("/command/kubectl", json={"command": "kubectl get pods"})

    assert response.status_code == 200
    assert response.json() == {"result": "Processed markdown result"}


def test_execute_kubectl_invalid_command(command_service_mock):
    """Test executing an invalid kubectl command."""
    is_valid_command_mock, _, _, _, _, _ = command_service_mock
    is_valid_command_mock.return_value = False

    response = client.post("/command/kubectl", json={"command": "invalid command"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid kubectl command."}


@pytest.mark.asyncio
async def test_execute_kubectl_command_without_yaml_support(command_service_mock):
    """Test executing a valid kubectl command without -o yaml support."""
    (
        is_valid_command_mock,
        inspect_kubectl_command_mock,
        process_kubectl_command_mock,
        process_and_execute_command_mock,
        process_bash_mock,
        process_single_markdown_result_mock,
    ) = command_service_mock

    # Setup mocks
    is_valid_command_mock.return_value = True
    inspect_kubectl_command_mock.return_value = {"supports_output_flag": False}
    process_kubectl_command_mock.return_value = "kubectl get nodes"
    process_and_execute_command_mock.return_value = "node output"
    process_bash_mock.return_value = "node output"
    process_single_markdown_result_mock.return_value = ""

    response = client.post("/command/kubectl", json={"command": "kubectl get nodes"})

    assert response.status_code == 200
    assert response.json() == {"result": "```\nnode output\n```"}


def test_execute_popeye_valid_command(command_service_mock):
    """Test executing a valid popeye command."""
    is_valid_command_mock, _, _, process_and_execute_command_mock, _, _ = command_service_mock
    is_valid_command_mock.return_value = True
    process_and_execute_command_mock.return_value = "popeye output"

    response = client.post("/command/popeye", json={"command": "popeye check"})

    assert response.status_code == 200
    assert response.json() == {"result": "popeye output"}


def test_execute_popeye_invalid_command(command_service_mock):
    """Test executing an invalid popeye command."""
    is_valid_command_mock, _, _, _, _, _ = command_service_mock
    is_valid_command_mock.return_value = False

    response = client.post("/command/popeye", json={"command": "invalid command"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid popeye command."}
