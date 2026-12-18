"""Shared database operations for model classes."""

from typing import Any

from models.database import Database


class BaseModel:
    def __init__(self, database: Database | None = None) -> None:
        self.database = database or Database()

    def fetch_all(self, query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        with self.database.connection() as (_, cursor):
            cursor.execute(query, params)
            return list(cursor.fetchall())

    def fetch_one(self, query: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
        with self.database.connection() as (_, cursor):
            cursor.execute(query, params)
            return cursor.fetchone()

    def execute(self, query: str, params: tuple[Any, ...] = ()) -> int:
        with self.database.transaction() as cursor:
            cursor.execute(query, params)
            return int(cursor.lastrowid or cursor.rowcount)