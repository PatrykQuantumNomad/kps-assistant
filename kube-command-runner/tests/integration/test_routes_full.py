"""
Full integration tests for the Routes module.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import os
import re

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.runner.services.routes import Routes

# Initialize the FastAPI app and Routes
app = FastAPI()
app.state.settings = {}  # Mock settings for the app
routes = Routes(app)
app.include_router(routes.get_router())

client = TestClient(app)


@pytest.fixture(autouse=True)
def set_https_proxy():
    """Fixture to set the HTTPS_PROXY environment variable before each test."""
    os.environ["HTTPS_PROXY"] = "localhost:8888"
    yield
    del os.environ["HTTPS_PROXY"]


@pytest.mark.asyncio
async def test_execute_kubectl_valid_command():
    """Full integration test for executing a valid kubectl command."""
    response = client.post("/command/kubectl", json={"command": "kubectl get ns"})

    assert response.status_code == 200

    # Check if the result contains expected elements
    result = response.json().get("result", "")

    # Define expected keywords to check in the result
    expected_keywords = ["NAME", "STATUS", "AGE", "Active"]

    for keyword in expected_keywords:
        assert keyword in result


@pytest.mark.asyncio
async def test_execute_kubectl_invalid_command():
    """Full integration test for executing an invalid kubectl command."""
    response = client.post("/command/kubectl", json={"command": "invalidcommand"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid kubectl command."}


@pytest.mark.asyncio
async def test_execute_popeye_valid_command():
    """Full integration test for executing a valid popeye command."""
    response = client.post("/command/popeye", json={"command": "popeye -n default --out score"})

    assert response.status_code == 200
    result = response.json().get("result", "")

    # Check if the result contains a number
    assert re.search(r"\d+", result)


@pytest.mark.asyncio
async def test_execute_popeye_invalid_command():
    """Full integration test for executing an invalid popeye command."""
    response = client.post("/command/popeye", json={"command": "invalidcommand"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid popeye command."}
