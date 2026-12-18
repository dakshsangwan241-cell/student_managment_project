"""MySQL connection and transaction management."""

from contextlib import contextmanager
from typing import Generator

import mysql.connector
from mysql.connector.connection import MySQLConnection
from mysql.connector.cursor import MySQLCursorDict

from config import Config


class Database:
    def __init__(self) -> None:
        self.settings = {
            "host": Config.DB_HOST,
            "port": Config.DB_PORT,
            "user": Config.DB_USER,
            "password": Config.DB_PASSWORD,
            "database": Config.DB_NAME,
            "connection_timeout": Config.DB_CONNECTION_TIMEOUT,
            "charset": "utf8mb4",
            "use_unicode": True,
        }

    @contextmanager
    def connection(self) -> Generator[tuple[MySQLConnection, MySQLCursorDict], None, None]:
        connection = mysql.connector.connect(**self.settings)
        cursor = None
        try:
            cursor = connection.cursor(dictionary=True)
            yield connection, cursor
        finally:
            if cursor is not None:
                cursor.close()
            connection.close()

    @contextmanager
    def transaction(self) -> Generator[MySQLCursorDict, None, None]:
        connection = mysql.connector.connect(**self.settings)
        cursor = None
        try:
            cursor = connection.cursor(dictionary=True)
            yield cursor
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            if cursor is not None:
                cursor.close()
            connection.close()

    def test_connection(self) -> None:
        with self.connection() as (_, cursor):
            cursor.execute("SELECT 1")
            cursor.fetchone()