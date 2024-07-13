"""
This module provides a factory method to create an instance of the FastAPI application. 
It sets up logging and health check routes.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import logging
import logging.config
import platform
from typing import Any, Dict

import fastapi
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from prometheus_client import Gauge
from starlette_exporter import PrometheusMiddleware, handle_metrics
from starlette_exporter.optional_metrics import request_body_size, response_body_size

from config import Settings

from .dao.database import SQLServerEngineFactory
from .exception.fastapi_error_handler import ErrorHandler
from .services.routes import Routes
from .util.file_utils import load_json_file
from .util.log_filter import SuppressSpecificLogEntries
from .util.logger import AppLogger
from .util.middleware import RequestIDMiddleware, TimeoutMiddleware

INFO = Gauge(
    "fastapi_app_info",
    "FastAPI application information.",
    ["app_name", "python_version", "fastapi_version", "app_version"],
)


def setup_logging(fast_api: FastAPI):
    """
    Set up logging configurations for the app.

    Args:
        fast_api (FastAPI): The FastAPI instance.
    """
    try:
        # Load the logging configuration from JSON file
        logging_config: Dict[str, Any] = load_json_file(fast_api.state.settings.logging_path)

        # Apply the logging configuration
        logging.config.dictConfig(logging_config)
    except FileNotFoundError:
        logging.error("Logging configuration file not found.")
        return
    except ValueError:
        logging.error("Invalid logging configuration format.")
        return

    # Set the log level
    app_logger = logging.getLogger("app")
    app_logger.setLevel(fast_api.state.settings.app_log_level.upper())

    ta_logger = AppLogger.get_logger()
    ta_logger.setLevel(fast_api.state.settings.app_log_level.upper())

    # Add the filter to Uvicorn's access logger
    endpoints_to_suppress = ["/metrics"]
    uvicorn_access_logger = logging.getLogger("uvicorn.access")
    uvicorn_access_logger.addFilter(SuppressSpecificLogEntries(endpoints_to_suppress))


def setup_metrics(fast_api: FastAPI, app_name: str, app_version: str):
    """
    Set up Prometheus middleware for the app.

    Args:
        fast_api (FastAPI): The FastAPI instance.
    """

    # Set the labels with the appropriate values
    INFO.labels(
        app_name=app_name,
        python_version=platform.python_version(),
        fastapi_version=fastapi.__version__,
        app_version=app_version,
    ).inc()

    fast_api.add_middleware(
        PrometheusMiddleware,
        group_paths=False,
        prefix="http",
        app_name=app_name,
        optional_metrics=[response_body_size, request_body_size],
        skip_paths=["/healthcheck"],
        skip_methods=["OPTIONS"],
    )
    fast_api.add_route("/metrics", handle_metrics)  # type: ignore


def setup_error_handlers(fast_api: FastAPI):
    """
    Set up default error handlers for the app.

    Args:
        fast_api (FastAPI): The FastAPI instance.
    """
    error_handler = ErrorHandler(fast_api)
    error_handler.register_default_handlers()


def setup_routes(fast_api: FastAPI):
    """
    Set up general routes for the app.

    Args:
        fast_api (FastAPI): The FastAPI instance.
    """

    @fast_api.get("/healthcheck")
    def health_check():  # type: ignore
        return {"status": "Healthy"}

    @fast_api.get("/")
    def root():  # type: ignore
        html_content = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Welcome</title>
            </head>
            <body>
                <h1>Welcome to the Kubert Assistant SQL command runner!</h1>
            </body>
            </html>
            """
        return HTMLResponse(content=html_content)


def setup_command_integration(fast_api: FastAPI):
    """
    Set up command routes.

    Args:
        fast_api (FastAPI): The FastAPI instance.
    """
    command_routes = Routes(fast_api)
    fast_api.include_router(command_routes.get_router())


def setup_database(fast_api: FastAPI, settings: Settings):
    """
    Set up the database connection pool and session.

    Args:
        fast_api (FastAPI): The FastAPI instance.
        settings (Settings): The application settings.
    """
    # Create the database engine factory singleton
    db_factory = SQLServerEngineFactory(
        db_user=settings.db_user,
        db_pass=settings.db_pass,
        db_host=settings.db_host,
        db_port=settings.db_port,
        db_name=settings.db_name,
        db_pool_size=settings.db_pool_size,
        db_pool_overflow=settings.db_pool_overflow,
        pool_timeout=settings.pool_timeout,
        pool_recycle=settings.pool_recycle,
    )

    fast_api.state.db_factory = db_factory


def create_app() -> FastAPI:
    """
    Factory method to create and return a FastAPI application instance.

    Returns:
        FastAPI: A configured FastAPI application instance.
    """

    # Create the FastAPI application
    fast_api = FastAPI()

    # Set up the settings
    fast_api.state.settings = Settings()  # type: ignore

    # Configure the FastAPI application
    setup_logging(fast_api)
    setup_metrics(fast_api, fast_api.state.settings.app_name, fast_api.state.settings.app_version)
    setup_error_handlers(fast_api)

    # Basic routes
    setup_routes(fast_api)

    # Set up database
    setup_database(fast_api, fast_api.state.settings)

    # Set command routes
    setup_command_integration(fast_api)

    # Add TimeoutMiddleware with a timeout of 300 seconds (5 minutes)
    fast_api.add_middleware(TimeoutMiddleware, timeout=300)

    # Add request Id middleware
    fast_api.add_middleware(RequestIDMiddleware)

    return fast_api
