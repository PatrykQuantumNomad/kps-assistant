"""
Integration tests for the CommandService class.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import pytest

from src.runner.exception.custom_exceptions import CommandExecutionError
from src.runner.services.commands_processing_service import CommandProcessingService
from src.runner.services.commands_service import CommandService
from src.runner.util.token_utils import DecodedAccessToken


@pytest.fixture
def access_token():
    """Fixture to create access token."""
    return DecodedAccessToken(
        expected_client="lobechat",
        exp=1719340107,
        sub="13f1c205-1d71-4c43-a7ac-c6eca676bb9e",
        resource_access={
            "lobechat": {
                "roles": [
                    "kubert-assistant-helm-view",
                    "kubert-assistant-admin",
                    "kubert-assistant-helm-admin",
                    "kubert-assistant-kubectl-view",
                    "kubert-assistant-kubectl-admin",
                    "kubert-assistant-opencost",
                    "kubert-assistant-popeye",
                ]
            }
        },
    )


@pytest.mark.asyncio
async def test_execute_single_command_success():
    """Integration test for successful execution of a single command."""
    command = ["echo", "Hello, World!"]
    expected_output = "Hello, World!"
    output = await CommandService.execute_command(command)
    assert output == expected_output


@pytest.mark.asyncio
async def test_execute_single_command_error():
    """Integration test for execution of a single command that results in an error."""
    command = ["cat", "non_existent_file"]
    with pytest.raises(CommandExecutionError) as excinfo:
        await CommandService.execute_command(command)
    assert "non-zero exit status" in str(excinfo.value.description)


@pytest.mark.asyncio
async def test_execute_piped_command_success():
    """Integration test for successful execution of a piped command."""
    command = ["echo", "Hello", "|", "grep", "Hello"]
    expected_output = "Hello"
    output = await CommandService.execute_command(command)
    assert output == expected_output


@pytest.mark.asyncio
async def test_execute_piped_command_error():
    """Integration test for execution of a piped command that results in an error."""
    command = ["cat", "non_existent_file", "|", "grep", "Hello"]
    with pytest.raises(CommandExecutionError) as excinfo:
        await CommandService.execute_command(command)
    assert "non-zero exit status" in str(excinfo.value.description)


@pytest.mark.asyncio
async def test_is_valid_command_kubectl(access_token):
    """Integration test for validation of a valid kubectl command."""
    command = ["kubectl", "get", "pods"]
    assert await CommandProcessingService.is_valid_command(command, access_token)


@pytest.mark.asyncio
async def test_is_valid_command_invalid(access_token):
    """Integration test for validation of an invalid command."""
    command = "invalidcommand"
    assert not await CommandProcessingService.is_valid_command(command, access_token)


@pytest.mark.asyncio
async def test_convert_command_to_list():
    """Integration test for converting a command string to a command list."""
    command = "kubectl get pods"
    expected_list = ["kubectl", "get", "pods"]
    command_list = await CommandProcessingService.convert_command_to_list(command)
    assert command_list == expected_list


@pytest.mark.asyncio
async def test_remove_markdown():
    """Integration test for removing markdown from a command string."""
    command_string = "```\nkubectl get pods\n```"
    cleaned_string = await CommandProcessingService.remove_markdown(command_string)
    assert cleaned_string == "kubectl get pods"
