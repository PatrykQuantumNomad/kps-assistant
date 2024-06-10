"""
Stress tests for the CommandService class to verify concurrent command execution.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

import asyncio

import pytest

from src.runner.services.commands_service import CommandService


@pytest.mark.asyncio
async def test_concurrent_command_execution():
    """Stress test to verify concurrent execution of multiple commands."""

    async def execute_echo_command(n):
        command = ["echo", f"Hello, World! {n}"]
        return await CommandService.execute_command(command)

    # Number of concurrent tasks to run
    num_tasks = 100

    # Create a list of tasks
    tasks = [execute_echo_command(i) for i in range(num_tasks)]

    # Gather and run all tasks concurrently
    results = await asyncio.gather(*tasks)

    # Verify that all tasks completed successfully
    for i, result in enumerate(results):
        assert result == f"Hello, World! {i}"


@pytest.mark.asyncio
async def test_concurrent_failing_command_execution():
    """Stress test to verify concurrent execution of multiple failing commands."""

    async def execute_failing_command(n):
        command = ["cat", f"non_existent_file_{n}"]
        try:
            await CommandService.execute_command(command)
        except Exception as e:
            return str(e.description)

    # Number of concurrent tasks to run
    num_tasks = 100

    # Create a list of tasks
    tasks = [execute_failing_command(i) for i in range(num_tasks)]

    # Gather and run all tasks concurrently
    results = await asyncio.gather(*tasks)

    # Verify that all tasks failed as expected
    for result in results:
        assert "non-zero exit status" in result


@pytest.mark.asyncio
async def test_concurrent_delayed_command_execution():
    """Stress test to verify concurrent execution of multiple delayed commands."""

    async def execute_sleep_command(n):
        command = ["sleep", "2", "&&", "echo", f"Task {n} completed"]
        return await CommandService.execute_command(command)

    # Number of concurrent tasks to run
    num_tasks = 20  # Adjust based on your system's capacity

    # Create a list of tasks
    tasks = [execute_sleep_command(i) for i in range(num_tasks)]

    # Gather and run all tasks concurrently
    results = await asyncio.gather(*tasks)

    # Verify that all tasks completed successfully
    for i, result in enumerate(results):
        assert result == f"Task {i} completed"


@pytest.mark.asyncio
async def test_concurrent_long_running_command_execution():
    """Stress test to verify concurrent execution of multiple long-running commands."""

    async def execute_long_running_command(n):
        command = ["sleep", "5", "&&", "echo", f"Long task {n} completed"]
        return await CommandService.execute_command(command)

    # Number of concurrent tasks to run
    num_tasks = 10  # Adjust based on your system's capacity

    # Create a list of tasks
    tasks = [execute_long_running_command(i) for i in range(num_tasks)]

    # Gather and run all tasks concurrently
    results = await asyncio.gather(*tasks)

    # Verify that all tasks completed successfully
    for i, result in enumerate(results):
        assert result == f"Long task {i} completed"
