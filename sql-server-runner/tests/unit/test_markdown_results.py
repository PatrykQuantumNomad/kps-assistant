"""
Unit Tests for MarkdownTable and MarkdownList Classes

This module contains unit tests for the MarkdownTable and MarkdownList classes.
These tests ensure that the classes function as expected, covering initialization,
string representation, and equality checks.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from src.runner.models.markdown_results import MarkdownList, MarkdownTable


def test_markdown_table():
    """Test MarkdownTable class"""
    # Test initialization
    table = MarkdownTable(["id", "name"], [(1, "Alice"), (2, "Bob")])
    assert table.headers == ["id", "name"]
    assert table.rows == [(1, "Alice"), (2, "Bob")]

    # Test string representation
    expected_output = """| id | name  |
| -- | ----- |
| 1  | Alice |
| 2  | Bob   |"""
    assert str(table) == expected_output

    # Test equality
    table2 = MarkdownTable(["id", "name"], [(1, "Alice"), (2, "Bob")])
    assert table == table2

    table3 = MarkdownTable(["id", "name"], [(1, "Alice"), (3, "Charlie")])
    assert table != table3


def test_markdown_list():
    """Test MarkdownList class"""
    # Test initialization
    md_list = MarkdownList(["id", "name"], [(1, "Alice"), (2, "Bob")])
    assert md_list.headers == ["id", "name"]
    assert md_list.rows == [(1, "Alice"), (2, "Bob")]

    # Test string representation
    expected_output = """- id: 1, name: Alice
- id: 2, name: Bob"""
    assert str(md_list) == expected_output

    # Test equality
    md_list2 = MarkdownList(["id", "name"], [(1, "Alice"), (2, "Bob")])
    assert md_list == md_list2

    md_list3 = MarkdownList(["id", "name"], [(1, "Alice"), (3, "Charlie")])
    assert md_list != md_list3
