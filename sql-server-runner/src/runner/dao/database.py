"""
This module provides a factory for creating a connection pool to SQL Server using SQLAlchemy.

Author: Patryk Golabek
Company: Translucent Computing Inc.
Copyright: 2024 Translucent Computing Inc.
"""

from threading import Lock
from typing import Any

from sqlalchemy import create_engine, engine
from sqlalchemy.engine.base import Engine
from sqlalchemy.orm import sessionmaker


class SQLServerEngineFactory:
    """
    A singleton factory class for creating a connection pool to SQL Server using
    SQLAlchemy and providing a session.
    """

    _instance = None
    _lock: Lock = Lock()

    def __new__(cls, *args: Any, **kwargs: Any):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(SQLServerEngineFactory, cls).__new__(cls)
        return cls._instance

    def __init__(
        self,
        db_user: str,
        db_pass: str,
        db_host: str,
        db_port: int,
        db_name: str,
        db_pool_size: int,
        db_pool_overflow: int,
        pool_timeout: int = 30,
        pool_recycle: int = 1800,
        drivername: str = "mssql+pytds",
    ):
        if not hasattr(self, "initialized"):  # Avoid re-initialization
            self.db_user = db_user
            self.db_pass = db_pass
            self.db_host = db_host
            self.db_port = db_port
            self.db_name = db_name
            self.db_pool_size = db_pool_size
            self.db_pool_overflow = db_pool_overflow
            self.pool_timeout = pool_timeout
            self.pool_recycle = pool_recycle
            self.drivername = drivername
            self.engine = self._create_engine()
            self.session_local = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
            self.initialized = True

    def _create_engine(self) -> Engine:
        """
        Create a connection pool to SQL Server using SQLAlchemy.

        Returns:
            Engine: The SQLAlchemy engine instance representing the connection pool.
        """
        connection_url = self._construct_connection_url()
        return self._create_sqlalchemy_engine(connection_url)

    def _construct_connection_url(self) -> engine.url.URL:
        """
        Construct the database connection URL using provided configurations.

        Returns:
            engine.url.URL: The constructed database connection URL.
        """
        try:
            return engine.url.URL.create(
                drivername=self.drivername,
                username=self.db_user,
                password=self.db_pass,
                database=self.db_name,
                host=self.db_host,
                port=self.db_port,
            )
        except Exception as exc:
            raise ValueError(f"Error constructing connection URL: {exc}") from exc

    def _create_sqlalchemy_engine(self, connection_url: engine.url.URL) -> Engine:
        """
        Create and return the SQLAlchemy engine with the specified connection URL and pool settings.

        Args:
            connection_url (engine.url.URL): The database connection URL.

        Returns:
            Engine: The SQLAlchemy engine instance.
        """
        # Validate pool settings
        if self.db_pool_size < 0:
            raise ValueError("Pool size cannot be negative.")
        if self.db_pool_overflow < 0:
            raise ValueError("Max overflow cannot be negative.")

        return create_engine(
            connection_url,
            connect_args={"timeout": 60},  # Increase timeout to 60 seconds
            pool_size=self.db_pool_size,
            max_overflow=self.db_pool_overflow,
            pool_timeout=self.pool_timeout,
            pool_recycle=self.pool_recycle,
        )

    def get_db(self):
        """
        Dependency function to get a database session.
        Yields:
            session: SQLAlchemy database session.
        """
        db = self.session_local()
        try:
            yield db
        finally:
            db.close()
