"""
Unit tests for the RouteService module.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import json
from unittest.mock import AsyncMock, MagicMock, Mock, patch

import pytest
from fastapi import HTTPException, Request
from sqlalchemy.orm import Session

from src.runner.models.request import Command
from src.runner.services.routes_service import RouteService
from src.runner.util.token_utils import DecodedAccessToken


@pytest.fixture
def route_service():
    """Fixture to initialize RouteService with mock settings."""

    class MockSettings:
        keycloak_client_id = "mock_client"
        export_bucket_name = "test-bucket"
        sa_key_path = "/path/to/sa_key.json"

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
                    "kubert-assistant-sql-server-view",
                    "kubert-assistant-sql-server-admin",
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
            "src.runner.services.routes_service.SQLService.is_valid_sql",
            new_callable=AsyncMock,
        ) as is_valid_command_mock,
        patch(
            "src.runner.services.routes_service.SQLService.is_sql_command_allowed",
            new_callable=AsyncMock,
        ) as is_sql_command_allowed_mock,
        patch(
            "src.runner.services.routes_service.SQLService.process_sql_command",
            new_callable=AsyncMock,
        ) as process_sql_command_mock,
        patch(
            "src.runner.services.routes_service.SQLService.remove_markdown",
            new_callable=AsyncMock,
        ) as remove_markdown_mock,
        patch(
            "src.runner.services.routes_service.RouteService.process_security",
            new_callable=AsyncMock,
        ) as process_security_mock,
    ):

        # Setup mocks
        is_valid_command_mock.return_value = True
        is_sql_command_allowed_mock.return_value = True
        process_sql_command_mock.return_value = "Final processed result"
        remove_markdown_mock.return_value = "select * from people"
        process_security_mock.return_value = access_token

        command_paylod = Command(command="select * from people", is_export=False, is_image=False)

        # Mock the database session
        db = MagicMock(spec=Session)

        response = await route_service.execute_command(mock_request, command_paylod, db)

        assert response.status_code == 200
        body = json.loads(response.body)
        assert body == {"result": "Final processed result"}


@pytest.mark.asyncio
async def test_execute_command_invalid(route_service, access_token, mock_request):
    """Test executing an invalid command."""
    with (
        patch(
            "src.runner.services.routes_service.SQLService.is_valid_sql",
            new_callable=AsyncMock,
        ) as is_valid_command_mock,
        patch(
            "src.runner.services.routes_service.RouteService.process_security",
            new_callable=AsyncMock,
        ) as process_security_mock,
    ):

        # Setup mocks
        process_security_mock.return_value = access_token
        is_valid_command_mock.return_value = False

        # Mock the database session
        db = MagicMock(spec=Session)

        command_paylod = Command(command="invalid command", is_export=False, is_image=False)

        with pytest.raises(HTTPException) as exc_info:
            await route_service.execute_command(mock_request, command_paylod, db)

        assert exc_info.value.status_code == 400
        assert exc_info.value.detail == "Invalid command"
