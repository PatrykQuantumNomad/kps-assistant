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

            # Validate if the command is allowed
            if await CommandProcessingService.is_valid_command(command.command):
                AppLogger.info("Valid kubectl command in response: %s", command.command)

                # Inspect the kubectl command to determine if it supports the '-o yaml' flag
                inspect_result = await CommandProcessingService.inspect_kubectl_command(
                    command.command
                )

                # Process the command to add necessary flags or modifications
                updates = await CommandProcessingService.process_kubectl_command(command.command)

                # Execute the processed command and get the response text
                response_text: str = await CommandService.process_and_execute_command(updates)

                # Convert the response to Markdown if the command supports the '-o yaml' flag
                if inspect_result["supports_output_flag"]:
                    response_text = await CommandProcessingService.yaml_to_markdown(response_text)
                    # Only for one record convert the yaml
                    response_text = await CommandProcessingService.process_single_markdown_result(
                        response_text
                    )
                else:
                    response_text = await CommandProcessingService.process_bash(response_text)

                    # Convert the response to Markdown for other commands
                    response_text = await CommandProcessingService.to_markdown(response_text)

                # Return the response in JSON format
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

        @self.router.post("/command/cost", response_model=dict)
        async def execute_cost(command: Command) -> JSONResponse:
            """
            Endpoint for executing kubectl cost.

            Args:
                command (Command): Posted kubectl cost command

            Returns:
                Any: The result from execution of kubectl cost.
            """

            AppLogger.info("Processing: %s", command.command)

            if await CommandProcessingService.is_valid_command(command.command):
                AppLogger.info("Processing: %s", command.command)

                updates = await CommandProcessingService.process_kubectl_cost_command(
                    command.command, self.state.settings
                )

                response_text: str = await CommandService.process_and_execute_command(updates)

                response_text = await CommandProcessingService.to_markdown(response_text)

                return JSONResponse(content={"result": response_text})

            AppLogger.error("Received invalid cost command. Skipping execution.")
            raise HTTPException(status_code=400, detail="Invalid cost command.")

        @self.router.post("/command/helm", response_model=dict)
        async def execute_helm(command: Command) -> JSONResponse:
            """
            Endpoint for executing helm.

            Args:
                command (Command): Posted helm cost command

            Returns:
                Any: The result from execution of helm.
            """

            AppLogger.info("Processing: %s", command.command)

            if await CommandProcessingService.is_valid_command(command.command):
                AppLogger.info("Processing: %s", command.command)

                response_text: str = await CommandService.process_and_execute_command(
                    command.command
                )

                response_text = await CommandProcessingService.to_markdown(response_text)

                return JSONResponse(content={"result": response_text})

            AppLogger.error("Received invalid helm command. Skipping execution.")
            raise HTTPException(status_code=400, detail="Invalid helm command.")
