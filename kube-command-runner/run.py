"""
Run FastAPI server.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from fastapi import FastAPI

from src.runner import create_app

# Create the FastAPI application instance
application: FastAPI = create_app()

if __name__ == "__main__":
    import os
    import sys

    import uvicorn

    try:
        # Retrieve settings from the application state
        settings = application.state.settings

        # Ensure log configuration file path is correct
        log_config_path = settings.logging_path
        if not os.path.exists(log_config_path):
            raise FileNotFoundError(f"Logging configuration file not found at {log_config_path}")

        # Run the FastAPI application with Uvicorn
        uvicorn.run(
            "run:application",
            reload=True,
            host=settings.host,
            port=settings.port,
            log_level=settings.server_log_level,
            log_config="logging.json",
            use_colors=True,
            timeout_keep_alive=300,
        )
    except Exception as e:
        print(f"Failed to start the FastAPI server: {e}", file=sys.stderr)
        sys.exit(1)
