"""
Unit tests for the token utils module.

Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from jwt import JWT, jwk_from_dict
from jwt.exceptions import JWSDecodeError

from src.runner.util.token_utils import validate_and_decode_token

# Create a JWT instance
jwt_instance = JWT()

# Define a sample key for signing tokens
key = jwk_from_dict({"kty": "oct", "k": "your-256-bit-secret"})

request_id = "mock-request-id"
trace_id = "mock-trace-id"


# Helper function to create a JWT token
def create_token(payload):
    """
    Helper function to create a JWT token.

    Parameters:
        payload (dict): The payload to encode in the JWT token.

    Returns:
        str: The encoded JWT token.
    """
    token = jwt_instance.encode(payload, key, alg="HS256")
    return token


# Test cases
def test_valid_token():
    """
    Test case for validating a valid token.
    """
    exp_time = datetime.now(timezone.utc) + timedelta(hours=1)
    payload = {
        "accessToken": create_token(
            {
                "exp": int(exp_time.timestamp()),
                "azp": "expected_client",
                "resource_access": {"expected_client": {"roles": ["role1", "role2"]}},
            }
        ),
    }
    token = create_token(payload)

    # Validate and decode the token
    decoded_access_token = validate_and_decode_token(token, "expected_client", request_id, trace_id)

    assert decoded_access_token.exp == int(exp_time.timestamp())
    assert decoded_access_token.azp == "expected_client"
    assert decoded_access_token.roles == ["role1", "role2"]


def test_missing_access_token():
    """
    Test case for a token missing the accessToken field.
    """
    payload = {
        "other": "test",
    }
    token = create_token(payload)

    with pytest.raises(HTTPException) as excinfo:
        validate_and_decode_token(token, "expected_client", request_id, trace_id)

    assert excinfo.value.status_code == 401
    assert excinfo.value.detail == "Missing accessToken in JWT token"


def test_invalid_access_token():
    """
    Test case for an invalid accessToken field.
    """
    payload = {"accessToken": "invalid_access_token"}
    token = create_token(payload)

    with pytest.raises(HTTPException) as excinfo:
        validate_and_decode_token(token, "expected_client", request_id, trace_id)

    assert excinfo.value.status_code == 401
    assert excinfo.value.detail == "Invalid accessToken in JWT token"


def test_expired_token():
    """
    Test case for an expired token.
    """
    exp_time = datetime.now(timezone.utc) - timedelta(hours=1)
    payload = {"accessToken": create_token({"exp": exp_time.timestamp(), "azp": "expected_client"})}
    token = create_token(payload)

    with pytest.raises(HTTPException) as excinfo:
        validate_and_decode_token(token, "expected_client", request_id, trace_id)

    assert excinfo.value.status_code == 401
    assert excinfo.value.detail == "Access token is expired"


def test_invalid_client():
    """
    Test case for an invalid client (azp) in the token.
    """
    exp_time = datetime.now(timezone.utc) + timedelta(hours=1)
    payload = {"accessToken": create_token({"exp": exp_time.timestamp(), "azp": "invalid_client"})}
    token = create_token(payload)

    with pytest.raises(HTTPException) as excinfo:
        validate_and_decode_token(token, "expected_client", request_id, trace_id)

    assert excinfo.value.status_code == 401
    assert excinfo.value.detail == "Invalid client in accessToken"
