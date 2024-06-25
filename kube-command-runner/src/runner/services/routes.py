"""
Routes Module

This module defines the Routes class responsible for configuring and managing
API endpoints for the FastAPI application. It includes endpoints for executing
kubectl and popeye commands.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from typing import List

from fastapi import APIRouter, FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from .commands_processing_service import CommandProcessingService
from .routes_service import RouteService


class Command(BaseModel):
    """Data model class for command router posts."""

    command: str


class Routes:
    """Contains route configuration and definition of routes."""

    def __init__(self, app: FastAPI):
        """Initializes a new Routes instance."""
        if not hasattr(app, "state") or not hasattr(app.state, "settings"):
            raise ValueError("The app settings are not set.")

        self.state = app.state
        self.route_service = RouteService(self.state.settings)
        self.router = APIRouter()
        self._configure_routes()

    def get_router(self) -> APIRouter:
        """Retrieves the router configured."""
        return self.router

    def _configure_routes(self):
        """Configures the routes and attaches them to the router."""

        @self.router.post("/command/kubectl", response_model=dict)
        async def execute_kubectl(request: Request, command: Command) -> JSONResponse:  # type: ignore
            """Endpoint for executing kubectl."""
            return await self.route_service.execute_command(
                request, command.command, CommandProcessingService.process_kubectl_command
            )

        @self.router.post("/command/popeye", response_model=dict)
        async def execute_popeye(request: Request, command: Command) -> JSONResponse:  # type: ignore
            """Endpoint for executing popeye."""
            return await self.route_service.execute_command(
                request, command.command, CommandProcessingService.process_popeye_command
            )

        @self.router.post("/command/cost", response_model=dict)
        async def execute_cost(request: Request, command: Command) -> JSONResponse:  # type: ignore
            """Endpoint for executing kubectl cost."""

            async def process_kubectl_cost_command_wrapper(command_list: List[str]) -> List[str]:
                return await CommandProcessingService.process_kubectl_cost_command(
                    command_list, self.state.settings
                )

            return await self.route_service.execute_command(
                request, command.command, process_kubectl_cost_command_wrapper
            )

        @self.router.post("/command/helm", response_model=dict)
        async def execute_helm(request: Request, command: Command) -> JSONResponse:  # type: ignore
            """Endpoint for executing helm."""

            return await self.route_service.execute_command(
                request, command.command, CommandProcessingService.process_helm_command
            )
