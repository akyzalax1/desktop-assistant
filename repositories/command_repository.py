"""Репозиторий команд."""

from __future__ import annotations

import json
import sqlite3
from typing import Any

from database.connection import Database
from models.command import Command, CommandType


def _row_to_command(row: sqlite3.Row) -> Command:
    try:
        options: dict[str, Any] = json.loads(row["options"] or "{}")
    except (TypeError, ValueError):
        options = {}
    return Command(
        id=row["id"],
        name=row["name"],
        command_type=CommandType(row["command_type"]),
        target=row["target"],
        description=row["description"],
        options=options,
        sort_order=row["sort_order"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


class CommandRepository:
    """Хранит команды помощника в SQLite."""

    def __init__(self, database: Database) -> None:
        self.database = database

    def list_all(self) -> list[Command]:
        with self.database.session() as connection:
            rows = connection.execute(
                """
                SELECT * FROM commands
                ORDER BY sort_order, name COLLATE NOCASE
                """
            ).fetchall()
        return [_row_to_command(row) for row in rows]

    def search(self, query: str) -> list[Command]:
        text = query.strip().casefold()
        commands = self.list_all()
        if not text:
            return commands
        return [
            command
            for command in commands
            if text in command.name.casefold()
            or text in command.target.casefold()
            or text in command.description.casefold()
        ]

    def get(self, command_id: int) -> Command | None:
        with self.database.session() as connection:
            row = connection.execute(
                "SELECT * FROM commands WHERE id = ?", (command_id,)
            ).fetchone()
        return _row_to_command(row) if row else None

    def find_by_name(self, name: str, exclude_id: int | None = None) -> Command | None:
        with self.database.session() as connection:
            row = connection.execute(
                """
                SELECT * FROM commands
                WHERE name_key = ? AND id != ?
                """,
                (name.casefold(), exclude_id or -1),
            ).fetchone()
        return _row_to_command(row) if row else None

    def add(self, command: Command) -> Command:
        options = json.dumps(command.options, ensure_ascii=False)
        with self.database.session() as connection:
            cursor = connection.execute(
                """
                INSERT INTO commands
                    (name, name_key, command_type, target, description, options,
                     sort_order, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
                """,
                (
                    command.name,
                    command.name.casefold(),
                    command.command_type.value,
                    command.target,
                    command.description,
                    options,
                    command.sort_order,
                ),
            )
            command.id = int(cursor.lastrowid)
            row = connection.execute(
                "SELECT * FROM commands WHERE id = ?", (command.id,)
            ).fetchone()
        return _row_to_command(row)

    def update(self, command: Command) -> Command:
        if command.id is None:
            raise ValueError("Нельзя обновить команду без идентификатора")

        options = json.dumps(command.options, ensure_ascii=False)
        with self.database.session() as connection:
            connection.execute(
                """
                UPDATE commands
                SET name = ?, name_key = ?, command_type = ?, target = ?,
                    description = ?, options = ?, sort_order = ?,
                    updated_at = datetime('now')
                WHERE id = ?
                """,
                (
                    command.name,
                    command.name.casefold(),
                    command.command_type.value,
                    command.target,
                    command.description,
                    options,
                    command.sort_order,
                    command.id,
                ),
            )
            row = connection.execute(
                "SELECT * FROM commands WHERE id = ?", (command.id,)
            ).fetchone()
        return _row_to_command(row)

    def delete(self, command_id: int) -> bool:
        with self.database.session() as connection:
            cursor = connection.execute(
                "DELETE FROM commands WHERE id = ?", (command_id,)
            )
        return cursor.rowcount > 0

    def count(self) -> int:
        with self.database.session() as connection:
            return int(
                connection.execute("SELECT COUNT(*) FROM commands").fetchone()[0]
            )

    def next_sort_order(self) -> int:
        with self.database.session() as connection:
            value = connection.execute(
                "SELECT COALESCE(MAX(sort_order), -1) + 1 FROM commands"
            ).fetchone()[0]
        return int(value)
