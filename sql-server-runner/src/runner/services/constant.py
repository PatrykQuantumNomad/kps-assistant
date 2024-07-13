"""
Supported SQL commands and roles associated with the commands.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from typing import Any, Dict

# Combined SQL command dictionary
SQL_COMMANDS: Dict[str, Dict[str, Any]] = {
    "select": {
        "regex": r"^SELECT\b",
        "roles": ["kubert-assistant-sql-server-view", "kubert-assistant-sql-server-admin"],
        "allowed": True,
        "description": "Select data from a database",
    },
    "insert": {
        "regex": r"^INSERT\b",
        "roles": ["kubert-assistant-sql-server-admin"],
        "allowed": True,
        "description": "Insert new data into a database",
    },
    "update": {
        "regex": r"^UPDATE\b",
        "roles": ["kubert-assistant-sql-server-admin"],
        "allowed": True,
        "description": "Update existing data within a database",
    },
    "delete": {
        "regex": r"^DELETE\b",
        "roles": ["kubert-assistant-sql-server-admin"],
        "allowed": True,
        "description": "Delete data from a database",
    },
    "create": {
        "regex": r"^CREATE\b",
        "roles": ["kubert-assistant-sql-server-admin"],
        "allowed": True,
        "description": "Create new tables or databases",
    },
    "drop": {
        "regex": r"^DROP\b",
        "roles": ["kubert-assistant-sql-server-admin"],
        "allowed": True,
        "description": "Drop tables or databases",
    },
    "alter": {
        "regex": r"^ALTER\b",
        "roles": ["kubert-assistant-sql-server-admin"],
        "allowed": True,
        "description": "Alter tables or databases",
    },
}
