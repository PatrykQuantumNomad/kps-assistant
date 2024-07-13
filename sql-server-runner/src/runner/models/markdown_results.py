"""
Module for representing and manipulating markdown tables.

This module provides a class `MarkdownTable` that can be used to represent
a markdown table with headers and rows. It provides methods to compare tables
and to convert the table to a markdown string.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from typing import Any, Tuple, Union


class MarkdownTable:
    """
    A class to represent a markdown table.

    This class provides a structured representation of a markdown table with headers
    and rows. It supports equality checks and can be converted to a markdown string.

    Example:
        table = MarkdownTable(["id", "name"], [(1, 'Alice'), (2, 'Bob')])
        print(str(table))
    """

    def __init__(self, headers: list[str], rows: list[Tuple[Any, ...]]):
        """
        Initialize a new instance of the MarkdownTable class.

        Args:
            headers (list[str]): The headers (column names) of the table.
            rows (list[Tuple[Any, ...]]): The rows of the table. Each row is a tuple of cell values.
        """
        self.headers = headers
        self.rows = rows

    def __eq__(self, other: "MarkdownTable") -> bool:
        """
        Check if this table is equal to another table.

        Args:
            other (MarkdownTable): The other table to compare with.

        Returns:
            bool: True if the tables are equal, False otherwise.
        """
        if not isinstance(other, MarkdownTable):
            return NotImplemented
        return self.headers == other.headers and self.rows == other.rows

    def __str__(self) -> str:
        """
        Convert the table to a markdown string.

        Returns:
            str: The markdown representation of the table.
        """
        # Determine the maximum width for each column
        all_rows = [self.headers] + [list(map(str, row)) for row in self.rows]
        column_widths = [max(map(len, col)) for col in zip(*all_rows)]

        # Create a function to format each row
        def format_row(row: Union[Tuple[Any, ...], list[str]]) -> str:
            """
            Format a row as a markdown string.

            Args:
                row (Union[Tuple[Any, ...], list[str]]): The row to format.

            Returns:
                str: The formatted row as a markdown string.
            """
            return (
                "| "
                + " | ".join([str(val).ljust(width) for val, width in zip(row, column_widths)])
                + " |"
            )

        # Create markdown table header and rows
        header = format_row(self.headers)
        separator = "| " + " | ".join(["-" * width for width in column_widths]) + " |"
        table_rows = [format_row(row) for row in self.rows]

        return "\n".join([header, separator] + table_rows)


class MarkdownList:
    """
    A class to represent a markdown list of records.

    This class provides a structured representation of a markdown list with headers
    and rows. It supports equality checks and can be converted to a markdown string.

    Example:
        md_list = MarkdownList(["id", "name"], [(1, 'Alice'), (2, 'Bob')])
        print(str(md_list))
    """

    def __init__(self, headers: list[str], rows: list[Tuple[Any, ...]]):
        """
        Initialize a new instance of the MarkdownList class.

        Args:
            headers (list[str]): The headers (field names) of the records.
            rows (list[Tuple[Any, ...]]): The rows of the records.
                Each row is a tuple of field values.
        """
        self.headers = headers
        self.rows = rows

    def __eq__(self, other: "MarkdownList") -> bool:
        """
        Check if this list is equal to another list.

        Args:
            other (MarkdownList): The other list to compare with.

        Returns:
            bool: True if the lists are equal, False otherwise.
        """
        if not isinstance(other, MarkdownList):
            return NotImplemented
        return self.headers == other.headers and self.rows == other.rows

    def __str__(self) -> str:
        """
        Convert the list to a markdown string.

        Returns:
            str: The markdown representation of the list.
        """
        md_records: list[str] = []
        for row in self.rows:
            record: list[str] = []
            for header, value in zip(self.headers, row):
                record.append(f"{header}: {value}")
            md_records.append("- " + ", ".join(record))
        return "\n".join(md_records)
