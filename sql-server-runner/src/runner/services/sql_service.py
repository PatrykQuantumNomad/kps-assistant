"""
SQL Service Module.

This module provides utility functions to validate, process, and execute SQL commands.
It also contains helper methods to clean and format SQL strings.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2023 Translucent Computing Inc.
"""

import csv
import re
import uuid
from typing import Any, List, Tuple, Union

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sqlalchemy import bindparam, text
from sqlalchemy.engine.row import Row
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError
from sqlalchemy.orm import Session

from ..exception.custom_exceptions import CommandNotAllowedError, ForbiddenError, SQLServiceError
from ..models.markdown_results import MarkdownList, MarkdownTable
from ..models.parse_sql import ParseSQL
from ..models.request import Command
from ..util.logger import AppLogger
from ..util.token_utils import DecodedAccessToken
from .constant import SQL_COMMANDS
from .upload_to_gcs import GoogleCloudStorageService


class SQLService:
    """Service class for handling SQL-related operations."""

    @classmethod
    async def remove_markdown(cls, message_string: str) -> str:
        """
        Clean the command string.
        Remove markdown code block delimiters (```), spaces, and newlines.

        Args:
            message_string (str): The message string to clean.

        Returns:
            str: Cleaned command string.
        """
        # Remove markdown code block delimiters
        if message_string.startswith("```") and message_string.endswith("```"):
            message_string = message_string[3:-3]

        # Replace newlines with spaces and then strip leading/trailing spaces
        return message_string.replace("\n", " ").strip()

    @classmethod
    def get_db_provider(cls, db: Session) -> str:
        """
        Determine the database provider based on the SQLAlchemy session.

        Args:
            db (Session): The SQLAlchemy session object.

        Returns:
            str: The name of the database provider.
        """
        return db.bind.dialect.name  # type: ignore

    @classmethod
    async def is_valid_sql(cls, db: Session, sql_message: str) -> bool:
        """
        Check if the provided SQL message is valid.

        Args:
            db (Session): The SQLAlchemy session to use for validation.
            sql_message (str): The SQL message string to validate.

        Returns:
            bool: True if the SQL is valid, False otherwise.
        """

        if sql_message.startswith("ERROR:"):
            return False

        try:
            # For SQLite, just execute a simple validation query
            if cls.get_db_provider(db) == "sqlite":
                db.execute(text(sql_message))
            else:
                # Use SET PARSEONLY ON to check the syntax without executing
                db.execute(text("SET PARSEONLY ON;"))
                db.execute(text(sql_message))
            return True
        except SQLAlchemyError as exc:
            AppLogger.exception(f"SQL parsing error: {exc}")
            return False
        finally:
            if cls.get_db_provider(db) != "sqlite":
                # Ensure to turn off PARSEONLY after validation
                try:
                    db.execute(text("SET PARSEONLY OFF;"))
                except SQLAlchemyError as exc:
                    AppLogger.exception(f"Failed to turn off PARSEONLY: {exc}")

    @classmethod
    async def is_sql_command_allowed(
        cls, sql_command: str, access_token: DecodedAccessToken
    ) -> bool:
        """
        Check if the provided SQL command is allowed for the user roles.

        Args:
            sql_command (str): The SQL command string to validate.
            access_token (DecodedAccessToken): Access token with roles.

        Returns:
            bool: True if the command is allowed, False otherwise.
        """
        for _, properties in SQL_COMMANDS.items():
            if re.match(properties["regex"], sql_command, re.IGNORECASE):
                # Check if the command currently allowed
                if not properties["allowed"]:
                    raise CommandNotAllowedError()

                if properties["roles"] and not any(
                    role in access_token.roles for role in properties["roles"]
                ):
                    raise ForbiddenError()

                return True
        return False

    @classmethod
    async def convert_to_markdown_link(cls, url: str, text: str) -> str:
        """
        Converts a URL into a Markdown link that opens in a new tab.

        Args:
            url (str): The URL to be converted.
            text (str): The text to be displayed for the link.

        Returns:
            str: The HTML formatted link.
        """
        return f'<a href="{url}" target="_blank">{text}</a>'

    @classmethod
    async def process_sql_command(
        cls, db: Session, command_payload: Command, export_bucket_name: str, sa_key_path: str
    ) -> str:
        """

        Args:
            db (Session): The SQLAlchemy session to use for validation.
            command_payload (Command): Command to execute with properties.
            export_bucket_name (str): Name of the Google bucket where the export is stored.
            sa_key_path (str): Service account key file path

        Returns:
            str: Results from the command execution
        """
        if command_payload.is_export:
            bucket_link = await cls.export_csv(
                db, command_payload.command, export_bucket_name, sa_key_path
            )
            return await cls.convert_to_markdown_link(bucket_link, "Export File")
        elif command_payload.is_image:
            bucket_link = await cls.export_image(
                db, command_payload.command, export_bucket_name, sa_key_path
            )
            return await cls.convert_to_markdown_link(bucket_link, "Export Image")
        else:
            return await cls.process_and_execute_sql(db, command_payload.command)

    @classmethod
    def markdown_results(
        cls,
        rows: List[Tuple[Any, ...]],
        columns: List[str],
        excluded_columns: List[str],
        output_format: str = "table",
    ) -> Union["MarkdownTable", "MarkdownList"]:
        """
        Generate a markdown table or List from the provided rows and columns,
        excluding specified columns.

        Args:
            rows (List[Tuple[Any, ...]]): A List of tuples, where each tuple
                represents a row of data.
            columns (List[str]): A List of column names corresponding
                to the data in the rows.
            excluded_columns (List[str]): A List of column names to be excluded from
                the markdown table or List.
            output_format (str): The desired output format. Can be "table" or "List".

        Returns:
            Union[MarkdownTable, MarkdownList]: A markdown table or List with
                the filtered columns and rows.

        Example:
            rows = [(1, 'John', 'Doe'), (2, 'Jane', 'Smith')]
            columns = ['ID', 'First Name', 'Last Name']
            excluded_columns = ['ID']
            table_or_list = markdown_table_results(rows, columns, excluded_columns,
                output_format="List")
        """
        # Filter out excluded columns
        filtered_columns: List[str] = [col for col in columns if col not in excluded_columns]

        # Adjust rows to exclude data of the excluded columns
        filtered_rows: List[Tuple[Any, ...]] = []
        for row in rows:
            filtered_row = tuple(
                value for key, value in zip(columns, row) if key not in excluded_columns
            )
            filtered_rows.append(filtered_row)

        if output_format == "table":
            return MarkdownTable(headers=filtered_columns, rows=filtered_rows)
        elif output_format == "List":
            return MarkdownList(headers=filtered_columns, rows=filtered_rows)
        else:
            raise ValueError(f"Unsupported output format: {output_format}")

    @classmethod
    async def find_columns_to_exclude(cls, db: Session, sql_message: str) -> List[str]:
        """
        Find columns in a table that have specific data types to be excluded.

        Given a SQL query, this method extracts the table name from the query and
        then retrieves the columns of that table with data types specified in the
        `excluded_data_types` List.

        Args:
            db (Session): The SQLAlchemy session object.
            sql_message (str): The SQL query from which the table name is to be extracted.

        Returns:
            List[str]: A List of column names that have the excluded data types.
        """
        # Extract the table name from the SQL (assuming the format "FROM TableName")
        table_name = ParseSQL().extract_tables(sql_message)[0]

        excluded_columns: List[str] = []

        dialect_name = cls.get_db_provider(db)
        if dialect_name == "sqlite":
            # Use PRAGMA table_info for SQLite
            result = db.execute(text(f"PRAGMA table_info({table_name})"))
            for row in result:
                if row.type.lower() in ["ntext", "image"]:
                    excluded_columns.append(row.name)
        else:
            # Define the data types to be excluded
            excluded_data_types: List[str] = ["ntext", "image"]

            # Construct the SQL query to fetch columns with the excluded data types
            exclusion_sql = """
            SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_NAME = :table_name 
            AND DATA_TYPE IN :excluded_data_types;
            """
            exclusion_sql = text(exclusion_sql)

            # Bind the parameters to the SQL query
            exclusion_sql = exclusion_sql.bindparams(
                bindparam("table_name", value=table_name),
                bindparam("excluded_data_types", value=excluded_data_types, expanding=True),
            )

            # Execute the SQL query
            result: Any = db.execute(exclusion_sql)
            excluded_columns = [row[0] for row in result.fetchall()]

        # Extract and return the column names from the result
        return excluded_columns

    @classmethod
    async def process_and_execute_sql(
        cls,
        db: Session,
        sql_message: str,
        output_format: str = "List",
    ) -> str:
        """
        Process and execute the provided SQL command using the given SQLAlchemy engine.

        Args:
            db (Session): The SQLAlchemy session to use for execution.
            sql_message (str): The SQL command to execute.
            output_format (str): The desired output format. Can be "table" or "List".

        Returns:
            str: String representation of the query results in markdown table format.
        """

        try:
            # Ensure that only the SQL command is executed without parsing
            if cls.get_db_provider(db) != "sqlite":
                db.execute(text("SET PARSEONLY OFF;"))

            # Find columns that should be excluded from the results
            excluded_columns = await cls.find_columns_to_exclude(db, sql_message)

            # Execute the provided SQL command
            result_sql: Any = db.execute(text(sql_message))

            # Fetch all rows from the executed SQL command
            rows: List[Row[Any]] = result_sql.fetchall()  # type: ignore

            # If there are rows in the result, format them in markdown table format
            if rows:
                markdown = cls.markdown_results(
                    rows, list(result_sql.keys()), excluded_columns, output_format  # type: ignore
                )
                return str(markdown)
            else:
                return "No rows returned."
        except IntegrityError as iexc:
            AppLogger.exception(f"Integrity error while executing SQL: {iexc}")
            return "Integrity error occurred. Please check your SQL command."
        except OperationalError as oexc:
            AppLogger.exception(f"Operational error while executing SQL: {oexc}")
            return "Operational error occurred. Please check your SQL command."
        except Exception as exc:
            AppLogger.exception(f"Unexpected error while executing SQL: {exc}")
            return "An unexpected error occurred. Please check your SQL command."

    @classmethod
    async def export_csv(
        cls, db: Session, sql_message: str, export_bucket_name: str, sa_key_path: str
    ) -> str:
        """
        Execute the SQL command, fetch the results, and write them to a file.

        Args:
            db (Session): The SQLAlchemy session to use for validation.
            sql_message (str): The raw SQL command to be executed.
            export_bucket_name (str): Name of the Google bucket where the export is stored.
            sa_key_path (str): Service account key file path

        Returns:
            str: The path to the created file with results.

        Raises:
            ValueError: If the SQL command is not valid.
            SQLServiceError: If there's an error during SQL execution or file writing.
        """

        # Define a unique file name
        file_name = f"sql_results_{uuid.uuid4()}.csv"
        file_path = f"/tmp/{file_name}"
        bucket_path = f"export_files/{file_name}"

        try:
            # Execute the SQL and fetch results
            result: Any = db.execute(text(sql_message))
            rows: List[Any] = result.fetchall()
            column_names: List[str] = list(result.keys())

            AppLogger.info(f"Writing SQL results to {file_path}")

            # Write the results to a CSV file
            with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
                csv_writer = csv.writer(csvfile)
                csv_writer.writerow(column_names)  # Write header
                csv_writer.writerows(rows)  # Write data rows

            AppLogger.info(
                f"Uploading SQL results from {file_path} to bucket {export_bucket_name}:{bucket_path}"
            )

            return GoogleCloudStorageService.upload_blob(
                export_bucket_name, file_path, bucket_path, sa_key_path
            )
        except IntegrityError as iexc:
            AppLogger.exception(f"Integrity error while executing SQL: {iexc}")
            raise SQLServiceError(
                description="Integrity error occurred. Please check your SQL command."
            ) from iexc
        except OperationalError as oexc:
            AppLogger.exception(f"Operational error while executing SQL: {oexc}")
            raise SQLServiceError(
                description="Operational error occurred. Please check your SQL command."
            ) from oexc
        except Exception as exc:
            AppLogger.exception(f"Unexpected error while executing SQL: {exc}")
            raise SQLServiceError(
                description="An unexpected error occurred. Please check your SQL command."
            ) from exc

    @classmethod
    async def export_image(
        cls, db: Session, sql_message: str, export_bucket_name: str, sa_key_path: str
    ) -> str:
        """
        Execute the SQL command, fetch the results, and write them to a PNG file.

        Args:
            db (Session): The SQLAlchemy session instance for database operations.
            sql_message (str): The raw SQL command to be executed.
            export_bucket_name (str): Name of the Google bucket where the export is stored.
            sa_key_path (str): Service account key file path

        Returns:
            str: The path to the created PNG file with results.

        Raises:
            ValueError: If the SQL command is not valid.
            SQLServiceError: If there's an error during SQL execution or file writing.
        """

        # Define a unique file name
        file_name = f"sql_results_{uuid.uuid4()}.png"
        file_path = f"/tmp/{file_name}"
        bucket_path = f"export_images/{file_name}"

        try:
            # Execute the SQL and fetch results
            result: Any = db.execute(text(sql_message))
            rows: List[Any] = result.fetchall()
            AppLogger.debug(f"Number of rows fetched: {len(rows)}")
            column_names: List[str] = list(result.keys())

            # Ensure we have exactly two columns for scatter plot
            if len(column_names) != 2:
                raise ValueError(
                    "The SQL results must have exactly two columns for a scatter plot."
                )

            # Convert the results to a pandas DataFrame
            df = pd.DataFrame(rows, columns=column_names)

            # Create a scatter plot
            plt.figure(figsize=(12, 8))

            sns.scatterplot(
                data=df,
                x=column_names[0],
                y=column_names[1],
                hue=column_names[1],
                palette="viridis",
                size=column_names[1],
            )

            plt.xlabel(column_names[0])
            plt.ylabel(column_names[1])
            plt.title(f"Scatter Plot of {column_names[0]} vs {column_names[1]}")
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()
            plt.grid(True)
            plt.savefig(file_path, dpi=300)

            return GoogleCloudStorageService.upload_blob(
                export_bucket_name, file_path, bucket_path, sa_key_path
            )
        except IntegrityError as iexc:
            AppLogger.exception(f"Integrity error while executing SQL: {iexc}")
            raise SQLServiceError(
                description="Integrity error occurred. Please check your SQL command."
            ) from iexc
        except OperationalError as oexc:
            AppLogger.exception(f"Operational error while executing SQL: {oexc}")
            raise SQLServiceError(
                description="Operational error occurred. Please check your SQL command."
            ) from oexc
        except Exception as exc:
            AppLogger.exception(f"Unexpected error while executing SQL: {exc}")
            raise SQLServiceError(
                description="An unexpected error occurred. Please check your SQL command."
            ) from exc
