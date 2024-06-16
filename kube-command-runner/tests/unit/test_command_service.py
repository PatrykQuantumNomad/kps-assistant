"""
Unit tests for the CommandService class.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import asyncio
from unittest.mock import AsyncMock, patch

import pytest

from src.runner.exception.custom_exceptions import CommandExecutionError
from src.runner.services.commands_processing_service import CommandProcessingService
from src.runner.services.commands_service import CommandService


@pytest.mark.asyncio
async def test_execute_single_command_success():
    """Test successful execution of a single command."""

    command = ["echo", "Hello, World!"]
    expected_output = "Hello, World!"

    with patch("asyncio.create_subprocess_exec", new_callable=AsyncMock) as mock_exec:
        mock_proc = AsyncMock()
        mock_proc.communicate.return_value = (expected_output.encode(), b"")
        mock_proc.returncode = 0
        mock_exec.return_value = mock_proc

        output = await CommandService.execute_command(command)
        assert output == expected_output


@pytest.mark.asyncio
async def test_execute_single_command_error():
    """Test execution of a single command that results in an error."""

    command = ["cat", "non_existent_file"]
    with patch("asyncio.create_subprocess_exec", new_callable=AsyncMock) as mock_exec:
        mock_proc = AsyncMock()
        mock_proc.communicate.return_value = (b"", b"File not found")
        mock_proc.returncode = 1
        mock_exec.return_value = mock_proc

        with pytest.raises(CommandExecutionError) as excinfo:
            await CommandService.execute_command(command)
        assert "non-zero exit status" in str(excinfo.value.description)


@pytest.mark.asyncio
async def test_execute_piped_command_success():
    """Test successful execution of a piped command."""

    command = ["echo", "Hello", "|", "grep", "Hello"]
    expected_output = "Hello"

    with patch("asyncio.create_subprocess_exec", new_callable=AsyncMock) as mock_exec:
        mock_proc1 = AsyncMock()
        mock_proc1.communicate.return_value = (expected_output.encode(), b"")
        mock_proc1.returncode = 0
        mock_proc2 = AsyncMock()
        mock_proc2.communicate.return_value = (expected_output.encode(), b"")
        mock_proc2.returncode = 0

        mock_exec.side_effect = [mock_proc1, mock_proc2]

        output = await CommandService.execute_command(command)
        assert output == expected_output


@pytest.mark.asyncio
async def test_execute_piped_command_error():
    """Test execution of a piped command that results in an error."""

    command = ["cat", "non_existent_file", "|", "grep", "Hello"]
    with patch("asyncio.create_subprocess_exec", new_callable=AsyncMock) as mock_exec:
        mock_proc1 = AsyncMock()
        mock_proc1.communicate.return_value = (b"", b"File not found")
        mock_proc1.returncode = 1
        mock_proc2 = AsyncMock()
        mock_proc2.communicate.return_value = (b"", b"")
        mock_proc2.returncode = 0

        mock_exec.side_effect = [mock_proc1, mock_proc2]

        with pytest.raises(CommandExecutionError) as excinfo:
            await CommandService.execute_command(command)
        assert "non-zero exit status" in str(excinfo.value.description)


@pytest.mark.asyncio
async def test_convert_command_to_list():
    """Test converting a command string to a command list."""

    command = "kubectl get pods"
    expected_list = ["kubectl", "get", "pods"]

    command_list = await CommandProcessingService.convert_command_to_list(command)
    assert command_list == expected_list


@pytest.mark.asyncio
async def test_is_valid_command_kubectl():
    """Test validation of a valid kubectl command."""

    command = "kubectl get pods"
    assert await CommandProcessingService.is_valid_command(command)


@pytest.mark.asyncio
async def test_is_valid_command_invalid():
    """Test validation of an invalid command."""

    command = "invalidcommand"
    assert not await CommandProcessingService.is_valid_command(command)


def test_remove_markdown():
    """Test removing markdown from a command string."""

    command_string = "```\nkubectl get pods\n```"
    cleaned_string = asyncio.run(CommandProcessingService.remove_markdown(command_string))
    assert cleaned_string == "kubectl get pods"


@pytest.mark.asyncio
async def test_process_and_execute_command():
    """Test processing and executing a markdown command."""

    content = "```\necho Hello, World!\n```"
    expected_output = "Hello, World!"

    with patch("asyncio.create_subprocess_exec", new_callable=AsyncMock) as mock_exec:
        mock_proc = AsyncMock()
        mock_proc.communicate.return_value = (expected_output.encode(), b"")
        mock_proc.returncode = 0
        mock_exec.return_value = mock_proc

        output = await CommandService.process_and_execute_command(content)
        assert output == expected_output
