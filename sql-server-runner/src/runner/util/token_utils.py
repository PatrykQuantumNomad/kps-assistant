"""
Description Utility functions for validating and decoding JWT tokens.
Version 1.0.0
Date 2024-06-23
Copyright 2024 Translucent Computing Inc
"""

from datetime import datetime, timezone
from typing import Any, Optional

from fastapi import HTTPException
from jwt import JWT
from jwt.exceptions import JWTDecodeError

from ..util.logger import AppLogger


class DecodedToken:
    """
    Class representing a decoded JWT token.

    Attributes:
        accessToken (str): The access token.
        userId (str): The user ID.
        exp (int): The expiration time.
        azp (str): The authorized party.
    """

    def __init__(self, **kwargs: Any):
        self.accessToken = kwargs.get("accessToken")
        self.userId = kwargs.get("userId")
        self.exp = kwargs.get("exp")
        self.azp = kwargs.get("azp")


class DecodedAccessToken:
    """
    Class representing a decoded access token.

    Attributes:
        exp (int): The expiration time.
        azp (str): The authorized party.
        sub (str): The subject.
        roles (list): The client roles.
    """

    def __init__(self, expected_client: str, **kwargs: Any):
        self.exp = kwargs.get("exp")
        self.azp = kwargs.get("azp")
        self.sub = kwargs.get("sub")
        self.roles = kwargs.get("resource_access", {}).get(expected_client, {}).get("roles", [])


def validate_and_decode_token(
    token: str, expected_client: str, request_id: Optional[str], trace_id: Optional[str]
) -> DecodedAccessToken:
    """
    Validates and decodes a JWT token.

    This function decodes the provided JWT token, extracts and validates the `accessToken`
    field, and ensures it is not expired and matches the expected client.

    Parameters:
        token (str): The JWT token to be validated and decoded.
        expected_client (str): The expected client ID (azp) to validate against.
        requestId (Optional[str]): Unique id for the request
        traceId (Optional[str]): Trace id passed between services

    Returns:
        DecodedAccessToken: The decoded access token.

    Raises:
        HTTPException: If the token is invalid, missing required fields, expired, or has an invalid client.
    """

    instance = JWT()

    # Decode the outer JWT token
    try:
        decoded_token = instance.decode(message=token, do_verify=False, do_time_check=False)
    except JWTDecodeError as exc:
        AppLogger.error("[RequestId: %s], [TraceId: %s], Invalid JWT token", request_id, trace_id)
        raise HTTPException(status_code=401, detail="Invalid JWT token") from exc

    if not decoded_token:
        AppLogger.error("[RequestId: %s], [TraceId: %s], Invalid JWT token", request_id, trace_id)
        raise HTTPException(status_code=401, detail="Invalid JWT token")

    decoded_token_obj = DecodedToken(**decoded_token)

    # Extract the accessToken field from the outer token
    if not decoded_token_obj.accessToken:
        AppLogger.error(
            "[RequestId: %s], [TraceId: %s], Missing accessToken in JWT token", request_id, trace_id
        )
        raise HTTPException(status_code=401, detail="Missing accessToken in JWT token")

    # Decode the inner accessToken
    try:
        decoded_access_token = instance.decode(
            message=decoded_token_obj.accessToken, do_verify=False, do_time_check=False
        )
    except JWTDecodeError as exc:
        AppLogger.error(
            "[RequestId: %s], [TraceId: %s], Invalid accessToken in JWT token", request_id, trace_id
        )
        raise HTTPException(status_code=401, detail="Invalid accessToken in JWT token") from exc

    if not decoded_access_token:
        AppLogger.error(
            "[RequestId: %s], [TraceId: %s], Invalid accessToken in JWT token", request_id, trace_id
        )
        raise HTTPException(status_code=401, detail="Invalid accessToken in JWT token")

    decoded_access_token_obj = DecodedAccessToken(expected_client, **decoded_access_token)

    # Validate the expiration time of the accessToken
    if decoded_access_token_obj.exp and datetime.fromtimestamp(
        decoded_access_token_obj.exp, timezone.utc
    ) < datetime.now(timezone.utc):
        AppLogger.error(
            "[RequestId: %s], [TraceId: %s], Access token is expired", request_id, trace_id
        )
        raise HTTPException(status_code=401, detail="Access token is expired")

    # Validate the client (azp) in the accessToken
    if decoded_access_token_obj.azp != expected_client:
        AppLogger.error(
            "[RequestId: %s], [TraceId: %s], Invalid client in accessToken", request_id, trace_id
        )
        raise HTTPException(status_code=401, detail="Invalid client in accessToken")

    return decoded_access_token_obj
