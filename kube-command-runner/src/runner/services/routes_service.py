"""
Route Service Module

This module defines the RouteService class responsible for processing security
and executing commands. It includes methods for validating security tokens and 
executing kubectl and popeye commands using specified processing functions.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from typing import Any, Callable, Coroutine, List, Union

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from ..util.logger import AppLogger
from ..util.token_utils import DecodedAccessToken, validate_and_decode_token
from .commands_processing_service import CommandProcessingService
from .commands_service import CommandService


class RouteService:
    """
    A service class responsible for processing security and executing commands.

    This class provides methods to validate security tokens from requests,
    and to execute various commands by utilizing the CommandProcessingService
    and CommandService classes.
    """

    def __init__(self, settings: Any):
        """
        Initializes the RouteService with the given settings.

        Args:
            settings (Any): The application settings.
        """
        self.settings = settings

    async def process_security(
        self, request: Request, command: str
    ) -> Union[DecodedAccessToken, None]:
        """
        Processes security headers and validates the token.

        Args:
            request (Request): The incoming HTTP request.
            command (str): The command to be processed.

        Returns:
            DecodedAccessToken (Union[DecodedAccessToken, None]): The decoded access token.
                None: For public build, since no token is used.

        Raises:
            HTTPException: If the security header is missing or invalid.
        """

        if self.settings.build_type == "public":
            # Skip security processing for public build
            return None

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
            auth_header, self.settings.keycloak_client, request_id, trace_id
        )

    async def execute_command(
        self,
        request: Request,
        command: str,
        process_func: Callable[..., Coroutine[Any, Any, List[str]]],
    ) -> JSONResponse:
        """
        Executes a given command using the specified process function.

        Args:
            request (Request): The incoming HTTP request.
            command (str): The command to be executed.
            process_func (Callable[..., Coroutine[Any, Any, List[str]]]): The function to
                process the command.

        Returns:
            JSONResponse: The response containing the result of the command execution.

        Raises:
            HTTPException: If the command is invalid.
        """

        # check security headers first
        access_token = await self.process_security(request, command)

        # Convert the command into a list
        command_list = await CommandProcessingService.convert_command_to_list(command)

        # Check if hte command is valid
        if command_list and await CommandProcessingService.is_valid_command(
            command_list, access_token
        ):
            AppLogger.info("Valid command in response: %s", command)

            # Execute any command  pre processing
            updated_command = await process_func(command_list)

            # Execute the command
            response_text = await CommandService.execute_command(updated_command)

            # Check if the command support YAML output
            if await CommandProcessingService.check_if_yaml_supported(updated_command):
                # Convert the YAML output to markdown
                response_text = await CommandProcessingService.yaml_to_markdown(response_text)
                # For single result convert to a row representation
                response_text = await CommandProcessingService.process_single_markdown_result(
                    response_text
                )
            else:
                # Remove any bash strings
                response_text = await CommandProcessingService.process_bash(response_text)
                # Convert to markdown
                response_text = await CommandProcessingService.to_markdown(response_text)

            return JSONResponse(content={"result": response_text})

        AppLogger.error("Received invalid command. Skipping execution.")
        raise HTTPException(status_code=400, detail="Invalid command")
