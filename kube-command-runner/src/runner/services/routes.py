"""
Routes Module

This module defines the Routes class responsible for configuring and managing
API endpoints for the FastAPI application. It includes endpoints for executing
kubectl and popeye commands.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from fastapi import APIRouter, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from ..util.logger import AppLogger
from ..util.token_utils import DecodedAccessToken, validate_and_decode_token
from .commands_processing_service import CommandProcessingService
from .commands_service import CommandService


class Command(BaseModel):
    """Data model class for command router posts."""

    command: str


class Routes:
    """Contains route configuration and definition of routes."""

    def __init__(self, app: FastAPI):
        """
        Initializes a new Routes instance.

        Args:
            app (FastAPI): The main FastAPI app instance.
        """

        if not hasattr(app, "state") or not hasattr(app.state, "settings"):
            raise ValueError("The app settings are not set.")

        self.state = app.state

        self.router = APIRouter()
        self._configure_routes()

    def get_router(self) -> APIRouter:
        """
        Retrieves the router configured.

        Returns:
            APIRouter: The router configured with routes.
        """
        return self.router

    def _configure_routes(self):
        """Configures the routes and attaches them to the router."""

        async def process_security(request: Request, command: Command) -> DecodedAccessToken:
            # Retrieve headers from request
            headers = request.headers

            # Get trace header for logging
            trace_id = headers.get("x-lobe-trace")
            AppLogger.info("TraceId: %s, Processing: %s", trace_id, command.command)

            # Get the security header
            auth_header = headers.get("x-lobe-chat-auth")
            if not auth_header:
                raise HTTPException(
                    status_code=401, detail=f"TraceId: ${trace_id}, Missing security header"
                )

            # Validate the security header
            return validate_and_decode_token(auth_header, self.state.settings.keycloak_client)

        @self.router.post("/command/kubectl", response_model=dict)
        async def execute_kubectl(request: Request, command: Command) -> JSONResponse:
            """
            Endpoint for executing kubectl.

            Args:
                command (Command): Posted kubectl command

            Returns:
                Any: The result from execution of kubectl.
            """

            # Process security headers
            access_token = await process_security(request, command)

            # Parse the command into list
            command_list = await CommandProcessingService.convert_command_to_list(command.command)

            # Check if the command is valid
            if command_list and await CommandProcessingService.is_valid_command(
                command_list, access_token
            ):
                AppLogger.info("Valid kubectl command in response: %s", command.command)

                # Process the command to add necessary flags or modifications
                updated_command = await CommandProcessingService.process_kubectl_command(
                    command_list
                )

                # Execute the processed command and get the response text
                response_text: str = await CommandService.execute_command(updated_command)

                if await CommandProcessingService.check_if_yaml_supported(updated_command):
                    # Convert the yaml to markdown
                    response_text = await CommandProcessingService.yaml_to_markdown(response_text)
                    # Only for one record convert the yaml
                    response_text = await CommandProcessingService.process_single_markdown_result(
                        response_text
                    )
                else:
                    # Remove bash color strings
                    response_text = await CommandProcessingService.process_bash(response_text)

                    # Convert the response to Markdown for other commands
                    response_text = await CommandProcessingService.to_markdown(response_text)

                # Return the response in JSON format
                return JSONResponse(content={"result": response_text})

            AppLogger.error("Received invalid kubectl command. Skipping execution.")
            raise HTTPException(status_code=400, detail="Invalid kubectl command.")

        @self.router.post("/command/popeye", response_model=dict)
        async def execute_popeye(request: Request, command: Command) -> JSONResponse:
            """
            Endpoint for executing popeye.

            Args:
                command (Command): Posted popeye command

            Returns:
                Any: The result from execution of popeye.
            """

            # Process security headers
            access_token = await process_security(request, command)

            # Parse the command into list
            command_list = await CommandProcessingService.convert_command_to_list(command.command)

            # Check if the command is valid
            if command_list and await CommandProcessingService.is_valid_command(
                command_list, access_token
            ):
                AppLogger.info("Processing: %s", command.command)

                # process the command before executing
                updated_command = await CommandProcessingService.process_popeye_command(
                    command_list
                )

                # Execute the processed command and get the response text
                response_text: str = await CommandService.execute_command(updated_command)

                # Return the response in JSON format
                return JSONResponse(content={"result": response_text})

            AppLogger.error("Received invalid popeye command. Skipping execution.")
            raise HTTPException(status_code=400, detail="Invalid popeye command.")

        @self.router.post("/command/cost", response_model=dict)
        async def execute_cost(request: Request, command: Command) -> JSONResponse:
            """
            Endpoint for executing kubectl cost.

            Args:
                command (Command): Posted kubectl cost command

            Returns:
                Any: The result from execution of kubectl cost.
            """

            # Process security headers
            access_token = await process_security(request, command)

            # Parse the command into list
            command_list = await CommandProcessingService.convert_command_to_list(command.command)

            # Check if the command is valid
            if command_list and await CommandProcessingService.is_valid_command(
                command_list, access_token
            ):
                AppLogger.info("Processing: %s", command.command)

                # Process cost command
                updated_command = await CommandProcessingService.process_kubectl_cost_command(
                    command_list, self.state.settings
                )

                # Execute the cost command
                response_text: str = await CommandService.execute_command(updated_command)

                # Convert the output to markdown
                response_text = await CommandProcessingService.to_markdown(response_text)

                # Return the response in JSON format
                return JSONResponse(content={"result": response_text})

            AppLogger.error("Received invalid cost command. Skipping execution.")
            raise HTTPException(status_code=400, detail="Invalid cost command.")

        @self.router.post("/command/helm", response_model=dict)
        async def execute_helm(request: Request, command: Command) -> JSONResponse:
            """
            Endpoint for executing helm.

            Args:
                command (Command): Posted helm cost command

            Returns:
                Any: The result from execution of helm.
            """

            # Process security headers
            access_token = await process_security(request, command)

            # Parse the command into list
            command_list = await CommandProcessingService.convert_command_to_list(command.command)

            # Check if the command is valid
            if command_list and await CommandProcessingService.is_valid_command(
                command_list, access_token
            ):
                AppLogger.info("Processing: %s", command.command)

                # Execute helm command
                response_text: str = await CommandService.execute_command(command_list)

                # Convert output to markdown
                response_text = await CommandProcessingService.to_markdown(response_text)

                # Return the response in JSON format
                return JSONResponse(content={"result": response_text})

            AppLogger.error("Received invalid helm command. Skipping execution.")
            raise HTTPException(status_code=400, detail="Invalid helm command.")
