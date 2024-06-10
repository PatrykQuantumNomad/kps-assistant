"""
Utils for processing terminal commands.

This module defines a CommandService class that provides methods to execute terminal commands,
validate kubectl and popeye commands, and handle command strings with markdown.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import asyncio
import re
import shlex
import subprocess
from typing import Dict, List, Tuple, Union

from ..exception.custom_exceptions import CommandExecutionError
from ..util.logger import AppLogger


class CommandService:
    """Utility class for processing terminal commands."""

    _command_registry: Dict[str, Tuple[str, List[int]]] = {
        "kubectl": (r"^kubectl\b", [0]),
        "popeye": (r"^popeye\b", [0, 1]),
    }

    @classmethod
    def register_command(
        cls, command_name: str, regex_pattern: str, success_codes: List[int]
    ) -> None:
        """
        Register a new command and its validation regex pattern.

        Args:
            command_name (str): The name of the command.
            regex_pattern (str): The regex pattern to validate the command.
        """
        cls._command_registry[command_name] = (regex_pattern, success_codes)

    @staticmethod
    async def execute_command(command: Union[str, List[str]]) -> str:
        """Execute a command in a subprocess and return its output.

        Args:
            command (Union[str, List[str]]): A command to be executed. If a string is given,
                                            it is split by spaces.
                                            If a list is given, it is assumed to already be split.
                                            Example: ["kubectl", "get", "pv", "|", "wc", "-l"]
                                            Example: ["kubectl", "get", "namespaces"]

        Returns:
            str: The output of the executed command if successful.

        Raises:
            CommandExecutionError: If an error occurs during command execution.
        """
        AppLogger.info("Running command %s", command)

        if isinstance(command, str):
            command = shlex.split(command)

        try:
            if "|" in command:
                return await CommandService._execute_piped_command(command)
            elif "&&" in command:
                return await CommandService._execute_conditional_command(command)
            else:
                return await CommandService._execute_single_command(command)
        except subprocess.CalledProcessError as exc:
            AppLogger.error("Command execution failed: %s", exc)
            raise CommandExecutionError(
                description=f"Error: Command '{' '.join(command)}' "
                f"returned non-zero exit status {exc.returncode}. "
                f"Error: {exc.stderr.decode().strip() if exc.stderr else ''}"
            ) from exc
        except Exception as exc:
            AppLogger.error("Unexpected error occurred while executing command: %s", exc)
            raise CommandExecutionError(
                description=f"Error: Unexpected error occurred while "
                f"executing command '{' '.join(command)}'. {str(exc)}"
            ) from exc

    @staticmethod
    async def _execute_piped_command(command: List[str]) -> str:
        """Execute a piped command in subprocesses and return its output.

        Args:
            command (List[str]): A command split into parts, potentially including pipes.

        Returns:
            str: The output of the executed command if successful.

        Raises:
            subprocess.CalledProcessError: If an error occurs during command execution.
        """
        command_parts = [part.split() for part in " ".join(command).split("|")]
        process1 = await asyncio.create_subprocess_exec(
            *command_parts[0], stdout=asyncio.subprocess.PIPE
        )
        stdout1, stderr1 = await process1.communicate()

        AppLogger.debug("Process return code %s", process1.returncode)

        if process1.returncode not in CommandService._get_success_codes(command_parts[0][0]):
            stderr_output1 = stderr1.decode().strip() if stderr1 else ""
            raise subprocess.CalledProcessError(
                process1.returncode, command_parts[0], stderr_output1
            )

        process2 = await asyncio.create_subprocess_exec(
            *command_parts[1], stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE
        )
        stdout2, stderr2 = await process2.communicate(input=stdout1)

        AppLogger.debug("Process return code %s", process2.returncode)

        if process2.returncode not in CommandService._get_success_codes(command_parts[1][0]):
            stderr_output2 = stderr2.decode().strip() if stderr2 else ""
            raise subprocess.CalledProcessError(
                process2.returncode, command_parts[1], stderr_output2
            )

        return stdout2.decode().strip()

    @staticmethod
    async def _execute_conditional_command(command: List[str]) -> str:
        """Execute a conditional command sequence.

        Args:
            command (List[str]): A command split into parts, potentially including '&&'.

        Returns:
            str: The output of the executed command if successful.

        Raises:
            subprocess.CalledProcessError: If an error occurs during command execution.
        """
        command_parts = [part.split() for part in " ".join(command).split("&&")]

        # Execute the first command
        process1 = await asyncio.create_subprocess_exec(
            *command_parts[0], stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        stdout1, stderr1 = await process1.communicate()

        AppLogger.debug("Process return code %s", process1.returncode)

        if process1.returncode not in CommandService._get_success_codes(command_parts[0][0]):
            stderr_output1 = stderr1.decode().strip() if stderr1 else ""
            raise subprocess.CalledProcessError(
                process1.returncode, command_parts[0], stderr_output1
            )

        # Execute the second command only if the first succeeded
        process2 = await asyncio.create_subprocess_exec(
            *command_parts[1], stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        stdout2, stderr2 = await process2.communicate()

        AppLogger.debug("Process return code %s", process2.returncode)

        if process2.returncode not in CommandService._get_success_codes(command_parts[1][0]):
            stderr_output2 = stderr2.decode().strip() if stderr2 else ""
            raise subprocess.CalledProcessError(
                process2.returncode, command_parts[1], stderr_output2
            )

        return stdout2.decode().strip()

    @staticmethod
    async def _execute_single_command(command: List[str]) -> str:
        """Execute a single command in a subprocess and return its output.

        Args:
            command (List[str]): A command split into parts.

        Returns:
            str: The output of the executed command if successful.

        Raises:
            subprocess.CalledProcessError: If an error occurs during command execution.
        """
        process = await asyncio.create_subprocess_exec(
            *command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()

        AppLogger.debug("Process return code %s", process.returncode)

        if process.returncode not in CommandService._get_success_codes(command[0]):
            stderr_output = stderr.decode().strip() if stderr else ""
            raise subprocess.CalledProcessError(process.returncode, command, stderr_output)

        return stdout.decode().strip()

    @staticmethod
    def _get_success_codes(command: str) -> List[int]:
        """Get the success codes for a command.

        Args:
            command (str): The command to get success codes for.

        Returns:
            List[int]: A list of success codes.
        """
        for _, (
            regex_pattern,
            success_codes,
        ) in CommandService._command_registry.items():
            if re.match(regex_pattern, command):
                return success_codes
        return [0]  # Default to only treating 0 as success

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
        command_str = await CommandService.remove_markdown(command)

        return shlex.split(command_str)

    @classmethod
    async def is_valid_command(cls, command: str) -> bool:
        """Check if a command is valid according to the registered commands.

        Args:
            command (str): The command string to check.

        Returns:
            bool: True if the command is valid, False otherwise.
        """
        command = await cls.remove_markdown(command)
        for command_name, (regex_pattern, _) in cls._command_registry.items():
            if re.match(regex_pattern, command):
                command_list = await cls.convert_command_to_list(command)
                if command_list and command_list[0] == command_name:
                    return True
        return False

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
    async def process_and_execute_command(content: str) -> str:
        """Converts a markdown content string to a command list and then executes the command.

        Args:
            content (str): Markdown content containing the command.
                        The content should include a command to be run,
                        enclosed within markdown-style code block delimiters ("```").

        Returns:
            str: The output of the executed command if successful.

        Raises:
            CommandExecutionError: If an error occurs during command execution.
        """
        # Convert the command content to a list
        command = await CommandService.convert_command_to_list(content)

        # Execute the command and return the output
        return await CommandService.execute_command(command)
