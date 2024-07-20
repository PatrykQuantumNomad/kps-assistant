"""
Route Service Module

This module defines the RouteService class responsible for processing security
and executing commands. It includes methods for validating security tokens and 
executing sql commands using specified processing functions.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from typing import Any

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..models.request import Command
from ..util.logger import AppLogger
from ..util.token_utils import DecodedAccessToken, validate_and_decode_token
from .sql_service import SQLService


class RouteService:
    """
    A service class responsible for processing security and executing commands.

    This class provides methods to validate security tokens from requests,
    and to execute various commands by utilizing the SQLService.
    """

    def __init__(self, settings: Any):
        """
        Initializes the RouteService with the given settings.

        Args:
            settings (Any): The application settings.
        """
        self.settings = settings

    async def process_security(self, request: Request, command: str) -> DecodedAccessToken:
        """
        Processes security headers and validates the token.

        Args:
            request (Request): The incoming HTTP request.
            command (str): The command to be processed.

        Returns:
            DecodedAccessToken: The decoded access token.

        Raises:
            HTTPException: If the security header is missing or invalid.
        """
        headers = request.headers

        # Retrieve request id for logging
        request_id = getattr(request.state, "request_id", None)
        # Retrieve trace header
        trace_id = headers.get("x-lobe-trace")

        AppLogger.info(
            "[RequestId: %s], [TraceId: %s], Processing: %s", request_id, trace_id, command
        )

        auth_header = headers.get("x-lobe-chat-auth")
        if not auth_header:
            AppLogger.error(
                "[RequestId: %s], [TraceId: %s],  Missing security header", request_id, trace_id
            )
            raise HTTPException(
                status_code=401, detail=f"TraceId: {trace_id}, Missing security header"
            )

        return validate_and_decode_token(
            auth_header, self.settings.keycloak_client_id, request_id, trace_id
        )

    async def execute_command(
        self,
        request: Request,
        command_payload: Command,
        db: Session,
    ) -> JSONResponse:
        """
        Executes a given command using the specified process function.

        Args:
            request (Request): The incoming HTTP request.
            command_payload (Command): The command payload with command to be executed.
            db (Session): The database session

        Returns:
            JSONResponse: The response containing the result of the command execution.

        Raises:
            HTTPException: If the command is invalid.
        """

        # check security headers first
        access_token = await self.process_security(request, command_payload.command)

        # remove any markdown in the command
        command_payload.command = await SQLService.remove_markdown(command_payload.command)

        # Check if the command is valid
        if await SQLService.is_valid_sql(db, command_payload.command):
            AppLogger.info("Valid command in response: %s", command_payload.command)

            if not await SQLService.is_sql_command_allowed(command_payload.command, access_token):
                raise HTTPException(status_code=400, detail="Command not allowed.")

            # Execute the command
            response_text = await SQLService.process_sql_command(
                db, command_payload, self.settings.export_bucket_name, self.settings.sa_key_path
            )

            return JSONResponse(content={"result": response_text})

        AppLogger.error("Received invalid command. Skipping execution.")
        raise HTTPException(status_code=400, detail="Invalid command")
