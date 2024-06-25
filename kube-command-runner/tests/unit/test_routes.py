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

from src.runner.services.routes import Routes

# Initialize the FastAPI app and Routes
app = FastAPI()
app.state.settings = {
    "service_port": 9003,
    "service_name": "opencost",
    "kubecost_namespace": "kubert-observability",
}  # Mock settings for the app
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

    response = client.post("/command/kubectl", json={"command": "kubectl get pods"})

    assert response.status_code == 200
    assert response.json() == {"result": "Processed markdown result"}


def test_execute_kubectl_invalid_command(command_service_mock):
    """Test executing an invalid kubectl command."""
    command_service_mock.side_effect = HTTPException(
        status_code=400, detail="Invalid kubectl command."
    )

    response = client.post("/command/kubectl", json={"command": "invalid command"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid kubectl command."}


def test_execute_popeye_valid_command(command_service_mock):
    """Test executing a valid popeye command."""
    command_service_mock.return_value = JSONResponse(content={"result": "popeye output"})

    response = client.post("/command/popeye", json={"command": "popeye check"})

    assert response.status_code == 200
    assert response.json() == {"result": "popeye output"}


def test_execute_popeye_invalid_command(command_service_mock):
    """Test executing an invalid popeye command."""
    command_service_mock.side_effect = HTTPException(
        status_code=400, detail="Invalid popeye command."
    )

    response = client.post("/command/popeye", json={"command": "invalid command"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid popeye command."}


def test_execute_cost_valid_command(command_service_mock):
    """Test executing a valid kubectl cost command."""
    command_service_mock.return_value = JSONResponse(content={"result": "cost output"})

    response = client.post(
        "/command/cost", json={"command": "kubectl cost --service-port 8080 --service-name other"}
    )

    assert response.status_code == 200
    assert response.json() == {"result": "cost output"}


def test_execute_helm_valid_command(command_service_mock):
    """Test executing a valid helm command."""
    command_service_mock.return_value = JSONResponse(content={"result": "helm output"})

    response = client.post("/command/helm", json={"command": "helm install chart"})

    assert response.status_code == 200
    assert response.json() == {"result": "helm output"}
