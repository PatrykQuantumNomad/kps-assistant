"""
Unit tests for the RouteService module.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import json
from unittest.mock import AsyncMock, Mock, patch

import pytest
from fastapi import HTTPException, Request

from src.runner.services.routes_service import RouteService
from src.runner.util.token_utils import DecodedAccessToken


@pytest.fixture
def route_service():
    """Fixture to initialize RouteService with mock settings."""

    class MockSettings:
        keycloak_client = "mock_client"
        build_type = "private"

    mock_settings = MockSettings()
    return RouteService(settings=mock_settings)


@pytest.fixture
def access_token():
    """Fixture to create access token."""
    return DecodedAccessToken(
        expected_client="lobechat",
        exp=1719340107,
        sub="13f1c205-1d71-4c43-a7ac-c6eca676bb9e",
        resource_access={
            "lobechat": {
                "roles": [
                    "kubert-assistant-helm-view",
                    "kubert-assistant-admin",
                    "kubert-assistant-helm-admin",
                    "kubert-assistant-kubectl-view",
                    "kubert-assistant-kubectl-admin",
                    "kubert-assistant-opencost",
                    "kubert-assistant-popeye",
                ]
            }
        },
    )


@pytest.fixture
def mock_request():
    """Fixture to create a mock request with necessary headers and state."""
    mock_request = AsyncMock(Request)
    mock_request.headers = {"x-lobe-chat-auth": "mock_token", "x-lobe-trace": "mock_trace_id"}
    mock_request.state.request_id = "mock_request_id"
    return mock_request


@pytest.mark.asyncio
async def test_process_security_valid_token(route_service, access_token, mock_request):
    """Test processing security with a valid token."""
    with patch(
        "src.runner.services.routes_service.validate_and_decode_token", new_callable=Mock
    ) as validate_and_decode_token_mock:
        validate_and_decode_token_mock.return_value = access_token

        await route_service.process_security(mock_request, "mock_command")

        validate_and_decode_token_mock.assert_called_once_with(
            "mock_token", "mock_client", "mock_request_id", "mock_trace_id"
        )


@pytest.mark.asyncio
async def test_process_security_missing_auth_header(route_service, mock_request):
    """Test processing security with a missing auth header."""
    mock_request.headers.pop("x-lobe-chat-auth")

    with pytest.raises(HTTPException) as exc_info:
        await route_service.process_security(mock_request, "mock_command")

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "TraceId: mock_trace_id, Missing security header"


@pytest.mark.asyncio
async def test_execute_command_valid(route_service, access_token, mock_request):
    """Test executing a valid command."""
    with (
        patch(
            "src.runner.services.routes_service.CommandProcessingService.convert_command_to_list",
            new_callable=AsyncMock,
        ) as convert_command_to_list_mock,
        patch(
            "src.runner.services.routes_service.CommandProcessingService.is_valid_command",
            new_callable=AsyncMock,
        ) as is_valid_command_mock,
        patch(
            "src.runner.services.routes_service.CommandProcessingService.check_if_yaml_supported",
            new_callable=AsyncMock,
        ) as check_if_yaml_supported_mock,
        patch(
            "src.runner.services.routes_service.CommandProcessingService.yaml_to_markdown",
            new_callable=AsyncMock,
        ) as yaml_to_markdown_mock,
        patch(
            "src.runner.services.routes_service.CommandProcessingService.process_single_markdown_result",
            new_callable=AsyncMock,
        ) as process_single_markdown_result_mock,
        patch(
            "src.runner.services.routes_service.validate_and_decode_token",
            new_callable=AsyncMock,
        ) as validate_and_decode_token_mock,
        patch(
            "src.runner.services.routes_service.CommandService.execute_command",
            new_callable=AsyncMock,
        ) as execute_command_mock,
    ):

        # Setup mocks
        validate_and_decode_token_mock.return_value = access_token
        convert_command_to_list_mock.return_value = ["kubectl", "get", "pods"]
        is_valid_command_mock.return_value = True
        execute_command_mock.return_value = "mock command output"
        check_if_yaml_supported_mock.return_value = True
        yaml_to_markdown_mock.return_value = "Processed markdown result"
        process_single_markdown_result_mock.return_value = "Final processed result"

        async def process_func(command_list):
            return command_list

        response = await route_service.execute_command(
            mock_request, "kubectl get pods", process_func
        )

        assert response.status_code == 200
        body = json.loads(response.body)
        assert body == {"result": "Final processed result"}


@pytest.mark.asyncio
async def test_execute_command_invalid(route_service, access_token, mock_request):
    """Test executing an invalid command."""
    with (
        patch(
            "src.runner.services.routes_service.CommandProcessingService.convert_command_to_list",
            new_callable=AsyncMock,
        ) as convert_command_to_list_mock,
        patch(
            "src.runner.services.routes_service.CommandProcessingService.is_valid_command",
            new_callable=AsyncMock,
        ) as is_valid_command_mock,
        patch(
            "src.runner.services.routes_service.validate_and_decode_token",
            new_callable=AsyncMock,
        ) as validate_and_decode_token_mock,
    ):

        # Setup mocks
        validate_and_decode_token_mock.return_value = access_token
        convert_command_to_list_mock.return_value = ["invalid", "command"]
        is_valid_command_mock.return_value = False

        async def process_func(command_list):
            return command_list

        with pytest.raises(HTTPException) as exc_info:
            await route_service.execute_command(mock_request, "invalid command", process_func)

        assert exc_info.value.status_code == 400
        assert exc_info.value.detail == "Invalid command"


@pytest.mark.asyncio
async def test_execute_command_no_yaml_support(route_service, access_token, mock_request):
    """Test executing a valid command without YAML support."""
    with (
        patch(
            "src.runner.services.routes_service.CommandProcessingService.convert_command_to_list",
            new_callable=AsyncMock,
        ) as convert_command_to_list_mock,
        patch(
            "src.runner.services.routes_service.CommandProcessingService.is_valid_command",
            new_callable=AsyncMock,
        ) as is_valid_command_mock,
        patch(
            "src.runner.services.routes_service.CommandProcessingService.check_if_yaml_supported",
            new_callable=AsyncMock,
        ) as check_if_yaml_supported_mock,
        patch(
            "src.runner.services.routes_service.CommandProcessingService.process_bash",
            new_callable=AsyncMock,
        ) as process_bash_mock,
        patch(
            "src.runner.services.routes_service.validate_and_decode_token",
            new_callable=AsyncMock,
        ) as validate_and_decode_token_mock,
        patch(
            "src.runner.services.routes_service.CommandService.execute_command",
            new_callable=AsyncMock,
        ) as execute_command_mock,
    ):

        # Setup mocks
        validate_and_decode_token_mock.return_value = access_token
        convert_command_to_list_mock.return_value = ["kubectl", "get", "nodes"]
        is_valid_command_mock.return_value = True
        execute_command_mock.return_value = "node output"
        check_if_yaml_supported_mock.return_value = False
        process_bash_mock.return_value = "Processed bash output"

        async def process_func(command_list):
            return command_list

        response = await route_service.execute_command(
            mock_request, "kubectl get nodes", process_func
        )

        assert response.status_code == 200
        body = json.loads(response.body)
        assert body == {"result": "```\nProcessed bash output\n```"}
