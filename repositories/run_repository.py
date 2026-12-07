"""Репозиторий журнала выполнения команд."""

from __future__ import annotations

from database.connection import Database
from models.command import CommandRun, ExecutionResult


class RunRepository:
    """Сохраняет историю выполненных команд."""

    def __init__(self, database: Database) -> None:
        self.database = database

    def add(self, result: ExecutionResult, command_id: int | None) -> CommandRun:
        with self.database.session() as connection:
            cursor = connection.execute(
                """
                INSERT INTO command_runs
                    (command_id, command_name, success, message)
                VALUES (?, ?, ?, ?)
                """,
                (
                    command_id,
                    result.command_name,
                    1 if result.success else 0,
                    result.message,
                ),
            )
            row = connection.execute(
                "SELECT * FROM command_runs WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
        return CommandRun(
            id=row["id"],
            command_id=row["command_id"],
            command_name=row["command_name"],
            success=bool(row["success"]),
            message=row["message"],
            executed_at=row["executed_at"],
        )

    def recent(self, limit: int = 20) -> list[CommandRun]:
        with self.database.session() as connection:
            rows = connection.execute(
                """
                SELECT * FROM command_runs
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            CommandRun(
                id=row["id"],
                command_id=row["command_id"],
                command_name=row["command_name"],
                success=bool(row["success"]),
                message=row["message"],
                executed_at=row["executed_at"],
            )
            for row in rows
        ]

    def count(self) -> int:
        with self.database.session() as connection:
            return int(
                connection.execute("SELECT COUNT(*) FROM command_runs").fetchone()[0]
            )

    def clear(self) -> None:
        with self.database.session() as connection:
            connection.execute("DELETE FROM command_runs")
