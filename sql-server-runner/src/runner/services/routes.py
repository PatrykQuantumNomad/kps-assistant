"""
Routes Module

This module defines the Routes class responsible for configuring and managing
API endpoints for the FastAPI application.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from typing import Iterator

from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..models.request import Command
from .routes_service import RouteService


def get_db(request: Request) -> Iterator[Session]:
    """
    Dependency function to retrieve a database session from the singleton SQLServerEngineFactory.

    This function is intended to be used as a dependency in FastAPI routes to provide a database
    session for interacting with the SQL Server database. It retrieves the singleton instance of
    the SQLServerEngineFactory from the FastAPI app's state and yields a database session.

    The session is automatically closed after the request is completed.

    Args:
        request (Request): The FastAPI request object, which contains the application state.

    Returns:
        Session: A SQLAlchemy session object for interacting with the database.

    Yields:
        Session: The SQLAlchemy session object.
    """
    db_generator = request.app.state.db_factory.get_db()
    try:
        yield from db_generator
    finally:
        next(db_generator, None)  # Ensure the generator is closed properly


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

        @self.router.post("/command/sql", response_model=dict)
        async def execute_sql(request: Request, command_payload: Command, db: Session = Depends(get_db)) -> JSONResponse:  # type: ignore
            """Endpoint for executing SQL commands."""
            return await self.route_service.execute_command(request, command_payload, db)
