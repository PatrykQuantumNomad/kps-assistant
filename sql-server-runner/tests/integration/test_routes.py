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
from sqlalchemy import Column, Integer, String, create_engine, text
from sqlalchemy.orm import sessionmaker

from config import Settings
from src.runner.exception.fastapi_error_handler import ErrorHandler
from src.runner.services.routes import Routes, get_db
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
                "kubert-assistant-sql-server-view",
                "kubert-assistant-sql-server-admin",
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
                "kubert-assistant-sql-server-view",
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


@pytest.fixture(scope="module", autouse=True)
def setup_env():
    # Set environment variables
    os.environ["DB_USER"] = "test_user"
    os.environ["DB_PASS"] = "test_pass"
    os.environ["DB_HOST"] = "test_host"
    os.environ["DB_NAME"] = "test_db"
    os.environ["DB_PORT"] = "1433"

    yield

    # Clean up environment variables after tests
    del os.environ["DB_USER"]
    del os.environ["DB_PASS"]
    del os.environ["DB_HOST"]
    del os.environ["DB_NAME"]
    del os.environ["DB_PORT"]


@pytest.fixture(scope="module")
def app() -> FastAPI:
    app = FastAPI()

    # Initialize settings
    app.state.settings = Settings()

    # Create a test database
    SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    # Create the 'people' table and add some initial data
    with engine.begin() as connection:
        connection.execute(text("DROP TABLE IF EXISTS people"))
        connection.execute(
            text(
                """
            CREATE TABLE people (
                id INTEGER PRIMARY KEY,
                first_name VARCHAR(50),
                last_name VARCHAR(50)
            )
        """
            )
        )
        connection.execute(
            text(
                """
            INSERT INTO people (first_name, last_name) VALUES
            ('John', 'Doe'),
            ('Jane', 'Smith')
        """
            )
        )

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # Add routes and middleware
    routes = Routes(app)
    app.include_router(routes.get_router())

    app.add_middleware(RequestIDMiddleware)

    error_handler = ErrorHandler(app)
    error_handler.register_default_handlers()

    return app


@pytest.fixture(scope="module")
def client(app: FastAPI) -> TestClient:
    return TestClient(app)


@pytest.mark.asyncio
async def test_execute_sql_valid_command(client: TestClient):
    """Full integration test for executing a valid sql command."""
    response = client.post(
        "/command/sql",
        json={"command": "select * from people", "is_export": False, "is_image": False},
        headers={"X-lobe-chat-auth": token},
    )

    assert response.status_code == 200

    # Check if the result contains expected elements
    result = response.json().get("result", "")

    expected_result = (
        "- id: 1, first_name: John, last_name: Doe\n- id: 2, first_name: Jane, last_name: Smith"
    )

    assert result == expected_result

    # Alternatively, you can check individual elements if the exact formatting might vary
    assert "id: 1, first_name: John, last_name: Doe" in result
    assert "id: 2, first_name: Jane, last_name: Smith" in result


@pytest.mark.asyncio
async def test_execute_sql_invalid_command(client: TestClient):
    """Full integration test for executing an invalid sql command."""
    response = client.post(
        "/command/sql",
        json={"command": "invalid command", "is_export": False, "is_image": False},
        headers={"X-lobe-chat-auth": token},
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
async def test_execute_sql_no_admin_role_command(client: TestClient):
    """Full integration test for executing sql command with no admin role."""
    response = client.post(
        "/command/sql",
        json={
            "command": "update people set first_name='test' where id=1",
            "is_export": False,
            "is_image": False,
        },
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
