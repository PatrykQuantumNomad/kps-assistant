"""
Request models

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from pydantic import BaseModel


class Command(BaseModel):
    """Data model class for command posts."""

    command: str
    is_image: bool
    is_export: bool
