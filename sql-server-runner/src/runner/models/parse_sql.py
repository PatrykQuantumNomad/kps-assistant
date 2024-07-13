"""
ParseSQL Module

This module provides the ParseSQL class, which is designed to parse SQL queries and extract 
relevant components such as table names. The class uses the `sqlparse` library to tokenize 
and analyze SQL queries.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

from typing import Generator

import sqlparse
from sqlparse.sql import Identifier, IdentifierList, Token, TokenList
from sqlparse.tokens import DML, Keyword


class ParseSQL:
    """
    A class to parse SQL queries and extract relevant components.

    This class provides methods to parse SQL queries, identify subselects,
    extract parts of the query after the "FROM" keyword, and extract table identifiers.

    Example:
        parser = ParseSQL()
        tables = parser.extract_tables("SELECT * FROM users JOIN orders ON users.id = orders.user_id;")
        print(tables)  # ['users', 'orders']
    """

    def __init__(self):
        """Initialize a new instance of the ParseSQL class."""

    def is_subselect(self, parsed: Token) -> bool:
        """
        Check if the given parsed token is a subselect.

        Args:
            parsed (Token): The parsed SQL token.

        Returns:
            bool: True if the token represents a subselect, False otherwise.
        """
        if not parsed.is_group:
            return False
        for item in parsed.tokens:
            if item.ttype is DML and item.value.upper() == "SELECT":
                return True
        return False

    def extract_from_part(self, parsed: TokenList) -> Generator[Token, None, None]:
        """
        Extract the part of the SQL query after the "FROM" keyword.

        Args:
            parsed (TokenList): The parsed SQL TokenList.

        Yields:
            Token: Tokens representing the part of the SQL after the "FROM" keyword.
        """
        from_seen = False
        for item in parsed.tokens:
            if from_seen:
                if self.is_subselect(item):
                    yield from self.extract_from_part(item)
                elif item.ttype is Keyword:
                    return
                else:
                    yield item
            elif item.ttype is Keyword and item.value.upper() == "FROM":
                from_seen = True

    def extract_table_identifiers(
        self, token_stream: Generator[Token, None, None]
    ) -> Generator[str, None, None]:
        """
        Extract table identifiers from the given token stream.

        Args:
            token_stream (Generator[Token, None, None]): Stream of SQL tokens.

        Yields:
            str: Table identifiers.
        """
        for item in token_stream:
            if isinstance(item, IdentifierList):
                for identifier in item.get_identifiers():
                    yield identifier.get_name()
            elif isinstance(item, Identifier):
                yield item.get_name()
            # It's a bug to check for Keyword here, but in the example
            # above some tables names are identified as keywords...
            elif item.ttype is Keyword:
                yield item.value

    def extract_tables(self, sql: str) -> list[str]:
        """
        Extract table names from the given SQL query.

        Args:
            sql (str): The SQL query.

        Returns:
            List[str]: List of table names.
        """
        stream = self.extract_from_part(sqlparse.parse(sql)[0])  # type: ignore
        return list(self.extract_table_identifiers(stream))
