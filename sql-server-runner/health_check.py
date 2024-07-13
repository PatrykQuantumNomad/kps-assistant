"""
Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.

Description:
Script used only by Docker and Kubernetes health check.
"""

import logging
import os
import socket
import sys

import requests
from requests.adapters import HTTPAdapter
from requests.exceptions import HTTPError, RequestException
from urllib3.util.retry import Retry

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    stream=sys.stdout,  # Ensure logs are directed to stdout
)


def get_ip_address() -> str:
    """Get the IP address of the current machine."""
    hostname: str = socket.gethostname()
    return socket.gethostbyname(hostname)


def create_health_check_url(ip_address: str, port: str, endpoint: str) -> str:
    """Create the health check URL."""
    return f"http://{ip_address}:{port}{endpoint}"


def configure_session() -> requests.Session:
    """Configure the request session with retries."""
    session = requests.Session()
    retry = Retry(total=1, read=1, connect=1, backoff_factor=0, status_forcelist=[500, 502, 504])
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    return session


def check_health(session: requests.Session, url: str) -> bool:
    """Check the health of the service."""
    try:
        response = session.get(
            url,
            timeout=4,
            allow_redirects=False,
            headers={"Content-type": "application/json", "Accept": "text/plain"},
        )
        response.raise_for_status()
    except HTTPError as http_err:
        logging.error("HTTP error occurred: %s", http_err)
        return False
    except RequestException as err:
        logging.error("Request error occurred: %s", err)
        return False
    except Exception as err:
        logging.error("An unexpected error occurred: %s", err)
        return False
    else:
        response_json = response.json()
        status = response_json.get("status")
        return status == "Healthy"


def main():
    """Main function to run the health check."""
    HEALTHCHECK_PORT = os.getenv("PORT", "3000")
    HEALTHCHECK_ENDPOINT = "/healthcheck"
    ip_address = get_ip_address()
    health_check_url = create_health_check_url(ip_address, HEALTHCHECK_PORT, HEALTHCHECK_ENDPOINT)
    session = configure_session()

    if check_health(session, health_check_url):
        logging.info("Health check successful.")
        sys.exit(0)
    else:
        logging.error("Health check failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()
