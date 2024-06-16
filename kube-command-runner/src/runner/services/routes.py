"""
Routes Module

This module defines the Routes class responsible for configuring and managing
API endpoints for the FastAPI application. It includes endpoints for executing
kubectl and popeye commands.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from fastapi import APIRouter, FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from ..util.logger import AppLogger
from .commands_processing_service import CommandProcessingService
from .commands_service import CommandService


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

        class Command(BaseModel):
            """Data model class for command router posts."""

            command: str

        @self.router.post("/command/kubectl", response_model=dict)
        async def execute_kubectl(command: Command) -> JSONResponse:
            """
            Endpoint for executing kubectl.

            Args:
                command (Command): Posted kubectl command

            Returns:
                Any: The result from execution of kubectl.
            """

            AppLogger.info("Processing: %s", command.command)

            if await CommandProcessingService.is_valid_command(command.command):
                AppLogger.info("Valid kubectl command in response: %s", command.command)

                inspect_result = await CommandProcessingService.inspect_kubectl_command(
                    command.command
                )
                update_for_yaml = await CommandProcessingService.ensure_output_yaml(command.command)

                response_text: str = await CommandService.process_and_execute_command(
                    update_for_yaml
                )

                # Apply yaml_to_markdown conversion only if the command supports -o yaml
                if inspect_result["supports_output_flag"]:
                    response_text = await CommandProcessingService.yaml_to_markdown(response_text)
                else:
                    # Apply describe_to_markdown conversion if it's a describe command
                    if command.command.startswith("kubectl describe"):
                        response_text = await CommandProcessingService.describe_to_markdown(
                            response_text
                        )

                return JSONResponse(content={"result": response_text})

            AppLogger.error("Received invalid kubectl command. Skipping execution.")
            raise HTTPException(status_code=400, detail="Invalid kubectl command.")

        @self.router.post("/command/popeye", response_model=dict)
        async def execute_popeye(command: Command) -> JSONResponse:
            """
            Endpoint for executing popeye.

            Args:
                command (Command): Posted popeye command

            Returns:
                Any: The result from execution of popeye.
            """

            AppLogger.info("Processing: %s", command.command)

            if await CommandProcessingService.is_valid_command(command.command):
                AppLogger.info("Processing: %s", command.command)
                response_text: str = await CommandService.process_and_execute_command(
                    command.command
                )
                return JSONResponse(content={"result": response_text})

            AppLogger.error("Received invalid popeye command. Skipping execution.")
            raise HTTPException(status_code=400, detail="Invalid popeye command.")
