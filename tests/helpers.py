"""Общие вспомогательные объекты для тестов."""

from __future__ import annotations

import tempfile
from pathlib import Path

from database.connection import Database
from database.schema import initialize_database
from services.system_gateway import SystemGateway


class FakeGateway(SystemGateway):
    """Подменяет системные действия и записывает вызовы."""

    def __init__(self) -> None:
        self.opened: list[Path] = []
        self.shutdowns: list[tuple[int, bool]] = []
        self.cancelled = 0

    def open_path(self, path: Path) -> None:
        self.opened.append(path)

    def shutdown(self, delay: int, force: bool) -> None:
        self.shutdowns.append((delay, force))

    def cancel_shutdown(self) -> None:
        self.cancelled += 1


class TemporaryDatabase:
    """Создаёт временную базу данных на время теста."""

    def __init__(self) -> None:
        self._directory = tempfile.TemporaryDirectory()
        self.path = Path(self._directory.name) / "test.db"
        self.database = Database(self.path)
        with self.database.session() as connection:
            initialize_database(connection)

    def cleanup(self) -> None:
        self._directory.cleanup()
