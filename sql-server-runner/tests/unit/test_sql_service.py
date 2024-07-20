"""
Unit Tests for SQLService Classes

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

import pytest
from pytest_mock import MockerFixture
from sqlalchemy.engine.base import Engine
from sqlalchemy.exc import IntegrityError, OperationalError

from src.runner.services.sql_service import SQLService


@pytest.mark.asyncio
async def test_remove_markdown():
    """Test the remove_markdown method."""
    assert await SQLService.remove_markdown("```SELECT * FROM WHERE;```") == "SELECT * FROM WHERE;"


@pytest.mark.asyncio
async def test_remove_markdown_join_sql():
    markdwon_sql = "```SELECT TOP 5 Products.ProductName, SUM(Order_Details.Quantity) AS TotalSalesVolume\nFROM Products\nJOIN Order_Details ON Products.ProductID = Order_Details.ProductID\nJOIN Orders ON Order_Details.OrderID = Orders.OrderID\nWHERE Orders.OrderDate >= DATEADD(year, -1, GETDATE())\nGROUP BY Products.ProductName\nORDER BY TotalSalesVolume DESC;```"
    sql = "SELECT TOP 5 Products.ProductName, SUM(Order_Details.Quantity) AS TotalSalesVolume FROM Products JOIN Order_Details ON Products.ProductID = Order_Details.ProductID JOIN Orders ON Order_Details.OrderID = Orders.OrderID WHERE Orders.OrderDate >= DATEADD(year, -1, GETDATE()) GROUP BY Products.ProductName ORDER BY TotalSalesVolume DESC;"
    assert await SQLService.remove_markdown(markdwon_sql) == sql


@pytest.mark.asyncio
async def test_valid_sql(mocker: MockerFixture):
    """Test that valid SQL returns True."""
    mock_db = mocker.MagicMock()

    valid_sql = "SELECT 1;"
    assert await SQLService.is_valid_sql(mock_db, valid_sql) is True


@pytest.mark.asyncio
async def test_invalid_sql(mocker: MockerFixture):
    """Test the is_valid_sql function with invalid SQL."""

    mock_db = mocker.MagicMock()

    # Define the side effect function
    def side_effect(sql, *args, **kwargs):
        if "SET PARSEONLY ON" in str(sql):
            return
        if "SET PARSEONLY OFF" in str(sql):
            return
        raise OperationalError(None, None, "Mocked error")

    mock_db.execute.side_effect = side_effect

    # Test the function
    result = await SQLService.is_valid_sql(mock_db, "SELECT * FROM non_existent_table")
    assert not result


@pytest.mark.asyncio
async def test_sql_with_markdown(mocker: MockerFixture):
    """Test that SQL with markdown is cleaned and validated correctly."""

    mock_db = mocker.MagicMock()

    # Define a side effect that raises an error for invalid SQL
    def side_effect(sql, *args, **kwargs):
        if "SET PARSEONLY ON" in str(sql):
            return
        if "SET PARSEONLY OFF" in str(sql):
            return
        if "FROM WHERE" in str(sql):
            raise OperationalError(None, None, "Mocked error")

    # Apply the side effect to the mock
    mock_db.execute.side_effect = side_effect

    valid_sql_with_markdown = "SELECT 1;"
    assert await SQLService.is_valid_sql(mock_db, valid_sql_with_markdown) is True

    invalid_sql_with_markdown = "SELECT FROM WHERE;"
    assert await SQLService.is_valid_sql(mock_db, invalid_sql_with_markdown) is False


@pytest.mark.asyncio
async def test_process_and_execute_sql(mocker: MockerFixture):
    """Test the process_and_execute_sql method."""
    mock_sql = "SELECT * FROM users;"  # Example SQL for testing

    mock_db = mocker.MagicMock()

    # Mock SQLService.find_columns_to_exclude to return an empty list
    mocker.patch.object(SQLService, "find_columns_to_exclude", return_value=[])

    # Mock the keys() method on result_sql to return a list of column names
    mock_result_sql = mocker.MagicMock()
    mock_result_sql.keys.return_value = ["name", "age"]
    mock_db.execute.return_value = mock_result_sql

    # Test IntegrityError
    mock_db.execute.side_effect = IntegrityError(None, None, "Mocked IntegrityError")
    result = await SQLService.process_and_execute_sql(mock_db, mock_sql)
    assert "Integrity error occurred" in result

    # Test OperationalError
    mock_db.execute.side_effect = OperationalError(None, None, "Mocked OperationalError")
    result = await SQLService.process_and_execute_sql(mock_db, mock_sql)
    assert "Operational error occurred" in result

    # Test generic Exception
    mock_db.execute.side_effect = Exception("Unexpected error")
    result = await SQLService.process_and_execute_sql(mock_db, mock_sql)
    assert "An unexpected error occurred" in result

    # Test successful execution
    mock_db.execute.side_effect = None  # Reset the side effect
    mock_db.execute.return_value.fetchall.return_value = [
        ("John Doe", 25),
        ("Jane Smith", 30),
    ]
    result = await SQLService.process_and_execute_sql(mock_db, mock_sql)
    assert "John Doe" in result and "Jane Smith" in result


@pytest.mark.asyncio
async def test_convert_to_markdown_link():
    """Test the convert_to_markdown_link function."""
    url = "https://example.com/file"
    text = "My File"
    expected_result = '<a href="https://example.com/file" target="_blank">My File</a>'

    result = await SQLService.convert_to_markdown_link(url, text)
    assert result == expected_result
