"""
Full integration tests for the Routes module.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import os
import re
from datetime import datetime, timedelta, timezone

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from jwt import JWT, jwk_from_dict
from jwt.utils import get_int_from_datetime

from config import Settings
from src.runner.exception.fastapi_error_handler import ErrorHandler
from src.runner.services.routes import Routes
from src.runner.util.middleware import RequestIDMiddleware

jwt_instance = JWT()

payload = {
    "iat": get_int_from_datetime(datetime.now(timezone.utc)),
    "exp": get_int_from_datetime(datetime.now(timezone.utc) + timedelta(hours=1)),
    "auth_time": 1719144397,
    "jti": "cdc4a111-6984-42b6-b617-c30840524b9d",
    "iss": "https://login.kubert.tekstackapps.com/realms/ops",
    "aud": ["realm-management", "opencost", "grafana", "broker", "alertmanager"],
    "sub": "13f1c205-1d71-4c43-a7ac-c6eca676bb9e",
    "typ": "Bearer",
    "azp": "lobechat",
    "session_state": "470e155f-63e3-4d8c-9c9f-521c7f0d6a0f",
    "realm_access": {"roles": ["ops"]},
    "resource_access": {
        "realm-management": {
            "roles": [
                "view-realm",
                "view-identity-providers",
                "manage-identity-providers",
                "impersonation",
                "realm-admin",
                "create-client",
                "manage-users",
                "query-realms",
                "view-authorization",
                "query-clients",
                "query-users",
                "manage-events",
                "manage-realm",
                "view-events",
                "view-users",
                "view-clients",
                "manage-authorization",
                "manage-clients",
                "query-groups",
            ]
        },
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
        },
        "opencost": {"roles": ["Admin"]},
        "grafana": {"roles": ["Viewer", "Editor", "Admin"]},
        "broker": {"roles": ["read-token"]},
        "alertmanager": {"roles": ["Admin"]},
    },
    "scope": "openid groups profile email",
    "sid": "470e155f-63e3-4d8c-9c9f-521c7f0d6a0f",
    "email_verified": True,
    "preferred_username": "patryk@translucentcomputing.com",
    "email": "patryk@translucentcomputing.com",
}

payload_view = {
    "iat": get_int_from_datetime(datetime.now(timezone.utc)),
    "exp": get_int_from_datetime(datetime.now(timezone.utc) + timedelta(hours=1)),
    "auth_time": 1719144397,
    "jti": "cdc4a111-6984-42b6-b617-c30840524b9d",
    "iss": "https://login.kubert.tekstackapps.com/realms/ops",
    "aud": ["realm-management", "opencost", "grafana", "broker", "alertmanager"],
    "sub": "13f1c205-1d71-4c43-a7ac-c6eca676bb9e",
    "typ": "Bearer",
    "azp": "lobechat",
    "session_state": "470e155f-63e3-4d8c-9c9f-521c7f0d6a0f",
    "realm_access": {"roles": ["ops"]},
    "resource_access": {
        "lobechat": {
            "roles": [
                "kubert-assistant-helm-view",
                "kubert-assistant-kubectl-view",
                "kubert-assistant-opencost",
                "kubert-assistant-popeye",
            ]
        },
    },
    "scope": "openid groups profile email",
    "sid": "470e155f-63e3-4d8c-9c9f-521c7f0d6a0f",
    "email_verified": True,
    "preferred_username": "patryk@translucentcomputing.com",
    "email": "patryk@translucentcomputing.com",
}

key = jwk_from_dict({"kty": "oct", "k": "your-256-bit-secret"})

access_token = jwt_instance.encode(payload, key, alg="HS256")
access_token_view = jwt_instance.encode(payload_view, key, alg="HS256")

message = {
    "accessCode": "",
    "accessToken": access_token,
    "userId": "13f1c205-1d71-4c43-a7ac-c6eca676bb9e",
    "iat": get_int_from_datetime(datetime.now(timezone.utc)),
    "exp": get_int_from_datetime(datetime.now(timezone.utc) + timedelta(hours=1)),
}

message_view = {
    "accessCode": "",
    "accessToken": access_token_view,
    "userId": "13f1c205-1d71-4c43-a7ac-c6eca676bb9e",
    "iat": get_int_from_datetime(datetime.now(timezone.utc)),
    "exp": get_int_from_datetime(datetime.now(timezone.utc) + timedelta(hours=1)),
}

token = jwt_instance.encode(message, key, alg="HS256")
token_view = jwt_instance.encode(message_view, key, alg="HS256")


# Initialize the FastAPI app and Routes
app = FastAPI()
app.state.settings = Settings()
routes = Routes(app)

app.include_router(routes.get_router())
app.add_middleware(RequestIDMiddleware)

error_handler = ErrorHandler(app)
error_handler.register_default_handlers()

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
    response = client.post(
        "/command/kubectl", json={"command": "kubectl get ns"}, headers={"X-lobe-chat-auth": token}
    )

    assert response.status_code == 200

    # Check if the result contains expected elements
    result = response.json().get("result", "")

    # Define expected keywords to check in the result
    expected_keywords = ["metadata.name", "status.phase"]

    for keyword in expected_keywords:
        assert keyword in result


@pytest.mark.asyncio
async def test_execute_kubectl_invalid_command():
    """Full integration test for executing an invalid kubectl command."""
    response = client.post(
        "/command/kubectl", json={"command": "invalidcommand"}, headers={"X-lobe-chat-auth": token}
    )

    assert response.status_code == 400
    response_json = response.json()

    # Verify the static parts of the response
    assert response_json["code"] == 400
    assert response_json["name"] == "HTTPException"

    # Verify the description using a regex pattern
    pattern = re.compile(r"\[Request Id: [0-9a-f-]+\], Invalid command")
    assert pattern.match(response_json["description"]) is not None


@pytest.mark.asyncio
async def test_execute_kubectl_not_allowed_command():
    """Full integration test for executing an not allowed kubectl command."""
    response = client.post(
        "/command/kubectl", json={"command": "kubectl drain"}, headers={"X-lobe-chat-auth": token}
    )

    assert response.status_code == 403
    response_json = response.json()

    # Verify the static parts of the response
    assert response_json["code"] == 403
    assert response_json["name"] == "CommandNotAllowedError"

    # Verify the description using a regex pattern
    pattern = re.compile(r"\[Request Id: [0-9a-f-]+\], Command Not Allowed")
    assert pattern.match(response_json["description"]) is not None


@pytest.mark.asyncio
async def test_execute_kubectl_no_admin_role_command():
    """Full integration test for executing kubectl command with no admin role."""
    response = client.post(
        "/command/kubectl",
        json={"command": "kubectl create ns test"},
        headers={"X-lobe-chat-auth": token_view},
    )

    assert response.status_code == 403
    response_json = response.json()

    # Verify the static parts of the response
    assert response_json["code"] == 403
    assert response_json["name"] == "ForbiddenError"

    # Verify the description using a regex pattern
    pattern = re.compile(r"\[Request Id: [0-9a-f-]+\], Forbidden: insufficient roles")
    assert pattern.match(response_json["description"]) is not None


@pytest.mark.asyncio
async def test_execute_popeye_valid_command():
    """Full integration test for executing a valid popeye command."""
    response = client.post(
        "/command/popeye",
        json={"command": "popeye -n default --out score"},
        headers={"X-lobe-chat-auth": token},
    )

    assert response.status_code == 200
    result = response.json().get("result", "")

    # Check if the result contains a number
    assert re.search(r"\d+", result)


@pytest.mark.asyncio
async def test_execute_popeye_invalid_command():
    """Full integration test for executing an invalid popeye command."""
    response = client.post(
        "/command/popeye", json={"command": "invalidcommand"}, headers={"X-lobe-chat-auth": token}
    )

    assert response.status_code == 400
    response_json = response.json()

    # Verify the static parts of the response
    assert response_json["code"] == 400
    assert response_json["name"] == "HTTPException"

    # Verify the description using a regex pattern
    pattern = re.compile(r"\[Request Id: [0-9a-f-]+\], Invalid command")
    assert pattern.match(response_json["description"]) is not None


@pytest.mark.asyncio
async def test_execute_helm_valid_command():
    """Full integration test for executing a valid helm command."""
    response = client.post(
        "/command/helm",
        json={"command": "helm list -A"},  # Do all namespace to get some data for assertions
        headers={"X-lobe-chat-auth": token},
    )

    assert response.status_code == 200
    result = response.json().get("result", "")

    # Check for key columns in the markdown table header
    assert (
        "| app_version    | chart                              | name                     | namespace            |   revision | status   | updated                                 |"
        in result
    )

    # Check if the result is in markdown table format by checking for a typical row structure
    row_pattern = r"\| [\w\d\-\. ]+\s*\| [\w\d\-\. ]+\s*\| [\w\d\-\. ]+\s*\| [\w\d\-\. ]+\s*\| +\d+ +\| [\w\d\-\. ]+\s*\| [\w\d\-\.\: ]+ \|"
    assert re.search(row_pattern, result)

    # Check for the presence of some known values
    assert "cert-manager" in result
    assert "command-runner" in result
    assert "kubert-assistant" in result
    assert "kubert-observability" in result

    # Optionally, check the number of rows (just a simple example, this depends on your exact needs)
    num_rows = result.count("|")
    assert num_rows > 1  # Expect at least one row besides the header

    # If you need to verify specific rows, you can do so by more specific checks:
    # Example for checking specific row values:
    assert "| cert-manager" in result
    assert "| command-runner" in result


@pytest.mark.asyncio
async def test_execute_helm_invalid_command():
    """Full integration test for executing an invalid helm command."""
    response = client.post(
        "/command/helm", json={"command": "invalidcommand"}, headers={"X-lobe-chat-auth": token}
    )

    assert response.status_code == 400
    response_json = response.json()

    # Verify the static parts of the response
    assert response_json["code"] == 400
    assert response_json["name"] == "HTTPException"

    # Verify the description using a regex pattern
    pattern = re.compile(r"\[Request Id: [0-9a-f-]+\], Invalid command")
    assert pattern.match(response_json["description"]) is not None


@pytest.mark.asyncio
async def test_execute_cost_valid_command():
    """Full integration test for executing a valid cost command."""
    response = client.post(
        "/command/cost",
        json={"command": "kubectl cost namespace"},
        headers={"X-lobe-chat-auth": token},
    )

    assert response.status_code == 200
    result = response.json().get("result", "")

    # Check for key columns in the markdown table header
    assert (
        "| CLUSTER        | NAMESPACE               | MONTHLY RATE (ALL) | COST EFFICIENCY |"
        in result
    )

    # Check if the result is in markdown table format by checking for a typical row structure
    row_pattern = (
        r"\| [\w\d\-_\.\(\)\/ ]+\s*\| [\w\d\-_\.\(\)\/ ]+\s*\| +[\d\.\- ]+ \|\s*[\d\.\- ]+\s*\|"
    )
    assert re.search(row_pattern, result)

    # Check for the presence of some known values
    assert "kubert-observability" in result
    assert "kubert-security" in result

    # Optionally, check the number of rows (just a simple example, this depends on your exact needs)
    num_rows = result.count("|")
    assert num_rows > 1  # Expect at least one row besides the header

    # Optionally, check the presence of the SUMMED row
    assert "| SUMMED         |                         |" in result


@pytest.mark.asyncio
async def test_execute_cost_invalid_command():
    """Full integration test for executing an invalid cost command."""
    response = client.post(
        "/command/cost", json={"command": "invalidcommand"}, headers={"X-lobe-chat-auth": token}
    )

    assert response.status_code == 400
    response_json = response.json()

    # Verify the static parts of the response
    assert response_json["code"] == 400
    assert response_json["name"] == "HTTPException"

    # Verify the description using a regex pattern
    pattern = re.compile(r"\[Request Id: [0-9a-f-]+\], Invalid command")
    assert pattern.match(response_json["description"]) is not None
