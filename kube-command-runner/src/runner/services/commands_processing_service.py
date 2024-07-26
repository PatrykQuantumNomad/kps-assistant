"""
Utils for processing the commands.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import re
import shlex
from typing import Any, Dict, List, Union

import yaml
from tabulate import tabulate

from config import Settings

from ..exception.custom_exceptions import CommandNotAllowedError, ForbiddenError
from ..util.token_utils import DecodedAccessToken
from .constant import COMMANDS, IGNORED_FIELDS


class CommandProcessingService:
    """Utility class for processing terminal commands."""

    @staticmethod
    async def remove_markdown(command_string: str) -> str:
        """Clean the command string.
        Remove leading/trailing markdown delimiters (```), spaces and newlines.

        Args:
            command_string (str): The command string to clean.

        Returns:
            str: Cleaned command string.
        """
        return command_string.strip("` \n").strip()

    @staticmethod
    async def convert_command_to_list(command: str) -> List[str]:
        """Convert a command string to a command list.

        Args:
            command (str): String command with possible markdown delimiters (```),
                spaces and newlines.

        Returns:
            List[str]: A list where each item is a part of the command to be run.
        """

        # Clean the command string
        command_str = await CommandProcessingService.remove_markdown(command)

        return shlex.split(command_str)

    @classmethod
    async def is_valid_command(
        cls, command_list: List[str], access_token: Union[DecodedAccessToken, None]
    ) -> bool:
        """Check if a command is valid according to the registered commands.

        Args:
            command_list (List[str]): The command list to check.
            assecss_token (Union[DecodedAccessToken, None]): JWT to check for roles

        Returns:
            bool: True if the command is valid, False otherwise.
        """

        # Check if the user has the required roles for the main command
        for _, command_info in COMMANDS.get(command_list[0], {}).items():

            # check if it match the reg ex first
            if re.match(command_info["regex"], shlex.join(command_list)):

                # Check if the command currently allowed
                if not command_info["allowed"]:
                    raise CommandNotAllowedError()

                # Check if the user has roles for the command
                if (
                    access_token
                    and command_info["roles"]
                    and not any(role in access_token.roles for role in command_info["roles"])
                ):
                    raise ForbiddenError()

                # Valid
                return True

        return False

    @classmethod
    async def check_if_yaml_supported(cls, command_list: List[str]) -> bool:
        """Quick check for yaml support in kubectl command

        Args:
            command_list (List[str]): Split kubectl command to check

        Returns:
            bool: Does the command support yaml output
        """
        if len(COMMANDS[command_list[0]]) == 1:
            command = COMMANDS[command_list[0]][command_list[0]]
        else:
            command = COMMANDS[command_list[0]][command_list[1]]

        return command["yaml_supported"]

    @classmethod
    async def process_kubectl_command(cls, command_list: List[str]) -> List[str]:
        """
        Processes the kubectl command by adding necessary flags based on the command type.

        Args:
            command_list (List[str]): Split kubectl command.

        Returns:
            List[str]: The modified command string with additional flags added if applicable.
        """
        # Find the index of the pipe if it exists
        pipe_index = None
        if "|" in command_list:
            pipe_index = command_list.index("|")

        # Determine the relevant part of the command list to check and modify
        kubectl_command = command_list if pipe_index is None else command_list[:pipe_index]

        # Only process commands that start with "kubectl"
        if kubectl_command[0] != "kubectl":
            return command_list

        command = COMMANDS["kubectl"][kubectl_command[1]]

        if command["allowed"]:
            if (
                command["yaml_supported"]
                and "-o" not in kubectl_command
                and not any(part.startswith("--output=") for part in kubectl_command)
            ):
                kubectl_command.append("-o")
                kubectl_command.append("yaml")

            if kubectl_command[1] == "logs" and "--tail" not in kubectl_command:
                kubectl_command.append("--tail")
                kubectl_command.append("50")

        # Reconstruct the command list with the modified kubectl command
        if pipe_index is not None:
            command_list = kubectl_command + command_list[pipe_index:]

        return command_list

    @classmethod
    async def process_helm_command(cls, command_list: List[str]) -> List[str]:
        """
        Processes the kubectl command by adding necessary flags based on the command type.

        Args:
            command_list (List[str]): Split kubectl command.

        Returns:
            List[str]: The modified command string with additional flags added if applicable.
        """
        command = COMMANDS["helm"][command_list[1]]

        if command["allowed"]:
            if (
                command["yaml_supported"]
                and "-o" not in command_list
                and not any(part.startswith("--output=") for part in command_list)
            ):
                command_list.append("-o")
                command_list.append("yaml")

        return command_list

    @classmethod
    async def process_popeye_command(cls, command_list: List[str]) -> List[str]:
        """Process popeye command

        Args:
            command_list (List[str]): Split popeye command to inspect.

        Returns:
            List[str]: processed popeye command
        """
        if "--force-exit-zero" not in command_list:
            command_list.append("--force-exit-zero")

        return command_list

    @classmethod
    async def process_kubectl_cost_command(
        cls, command_list: List[str], settings: Settings
    ) -> List[str]:
        """
        Processes the kubectl cost command by adding necessary flags.

        Args:
            command_list (List[str]): Split kubectl cost command string to check and modify if necessary.

        Returns:
            List[str]: The modified command string with additional flags added.
        """
        # Fetch values from the settings
        service_port = settings.service_port
        service_name = settings.service_name
        kubecost_namespace = settings.kubecost_namespace

        if command_list[1] == "cost":
            # Add the specified flags if they are not already present
            required_flags = {
                "--service-port": service_port,
                "--service-name": service_name,
                "--kubecost-namespace": kubecost_namespace,
                "--allocation-path": "/allocation/compute",
            }
            # Iterate over the required flags and add them if they are not already present
            for flag, value in required_flags.items():
                if flag not in command_list:
                    command_list.extend([flag, value])
                else:
                    # Ensure the flag value is correct if the flag is present
                    flag_index = command_list.index(flag)
                    if command_list[flag_index + 1] != value:
                        command_list[flag_index + 1] = value

        return command_list

    @classmethod
    async def flatten_dict(
        cls, d: Dict[str, Any], parent_key: str = "", sep: str = "."
    ) -> Dict[str, Any]:
        """
        Flattens a nested dictionary.

        Args:
            d (Dict[str, Any]): The dictionary to flatten.
            parent_key (str): The base key string for the current level of recursion.
            sep (str): The separator between parent and child keys.

        Returns:
            Dict[str, Any]: The flattened dictionary.
        """
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if cls.is_ignored(new_key):
                continue
            if isinstance(v, dict):
                fd = await cls.flatten_dict(v, new_key, sep=sep)
                items.extend(fd.items())
            elif isinstance(v, list):
                for i, item in enumerate(v):
                    if isinstance(item, dict):
                        fd = await cls.flatten_dict(item, f"{new_key}{sep}{i}", sep=sep)
                        items.extend(fd.items())
                    else:
                        items.append((f"{new_key}{sep}{i}", item))
            else:
                items.append((new_key, v))
        return dict(items)

    @classmethod
    def is_ignored(cls, field: str) -> bool:
        """
        Check if a field should be ignored based on the IGNORED_FIELDS patterns.

        Args:
            field (str): The field to check.

        Returns:
            bool: True if the field matches any ignore pattern, False otherwise.
        """
        for pattern in IGNORED_FIELDS:
            if field == pattern or field.startswith(f"{pattern}."):
                return True
        return False

    @classmethod
    async def yaml_to_markdown(cls, yaml_str: str) -> str:
        """
        Converts a YAML string to a Markdown table, handling nested properties.

        Args:
            yaml_str (str): The YAML string to convert.

        Returns:
            str: The Markdown table representation of the YAML string.
        """
        if not yaml_str.strip():
            return ""

        data = yaml.safe_load(yaml_str)
        if isinstance(data, dict) and "items" in data:
            data = data["items"]

        if not isinstance(data, list):
            data = [data]

        headers = set()
        rows = []

        for item in data:
            flat_item = await cls.flatten_dict(item)
            headers.update(flat_item.keys())
            rows.append(flat_item)

        headers = sorted(headers)
        table_data = [[row.get(header, "") for header in headers] for row in rows]
        markdown_table = tabulate(table_data, headers, tablefmt="pipe")
        return markdown_table

    @classmethod
    async def to_markdown(cls, output: str) -> str:
        """
        Converts output to a Markdown code block.

        Args:
            output (str): The output of `kubectl describe` command.

        Returns:
            str: The Markdown representation of the describe output wrapped in a code block.
        """
        return f"```\n{output.strip()}\n```"

    @classmethod
    async def process_bash(cls, output: str) -> str:
        """
        Process the output of a bash command to remove ANSI escape sequences.

        Args:
            output (str): The string output from a bash command that
                may contain ANSI escape sequences.

        Returns:
            str: The processed string with ANSI escape sequences removed.
        """
        # Regex to match ANSI escape sequences
        ansi_escape = re.compile(r"\x1B\[[0-?]*[ -/]*[@-~]")

        # Remove ANSI escape sequences from the string
        return ansi_escape.sub("", output)

    @classmethod
    async def process_single_markdown_result(cls, output: str) -> str:
        """
        Process a markdown table with a single row into a row-based format.

        Args:
            output (str): The string containing a markdown table with a single row.

        Returns:
            str: The processed string in a row-based format,
                with each header-value pair on a new line.
        """
        # Split the markdown table into lines
        lines = output.strip().split("\n")

        if len(lines) - 2 > 1:  # Subtracting header and delimiter lines
            return output

        if lines[0] == "":
            return output

        # Extract headers and values
        headers = [header.strip() for header in re.split(r"\s*\|\s*", lines[0])[1:-1]]
        values = [value.strip() for value in re.split(r"\s*\|\s*", lines[2])[1:-1]]

        # Format the row-based output
        result = "\n".join(f"{header}: {value}" for header, value in zip(headers, values))

        return await cls.to_markdown(result)
