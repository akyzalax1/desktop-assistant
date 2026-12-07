"""Тесты выполнения команд."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from models.command import Command, CommandType
from services.executor import CommandExecutor
from services.system_gateway import SystemGateway
from tests.helpers import FakeGateway


class FailingGateway(SystemGateway):
    def open_path(self, path: Path) -> None:
        raise OSError("Система недоступна")

    def shutdown(self, delay: int, force: bool) -> None:
        raise OSError("Система недоступна")

    def cancel_shutdown(self) -> None:
        raise OSError("Система недоступна")


class CommandExecutorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.folder = Path(self.directory.name) / "folder"
        self.folder.mkdir()
        self.file = Path(self.directory.name) / "file.txt"
        self.file.write_text("test", encoding="utf-8")
        self.gateway = FakeGateway()
        self.executor = CommandExecutor(self.gateway)

    def tearDown(self) -> None:
        self.directory.cleanup()

    def test_open_folder(self) -> None:
        result = self.executor.execute(
            Command(
                name="Папка",
                command_type=CommandType.OPEN_FOLDER,
                target=str(self.folder),
            )
        )
        self.assertTrue(result.success)
        self.assertEqual(self.gateway.opened, [self.folder])
        self.assertIn("Открыта папка", result.message)

    def test_open_file(self) -> None:
        result = self.executor.execute(
            Command(
                name="Файл",
                command_type=CommandType.OPEN_FILE,
                target=str(self.file),
            )
        )
        self.assertTrue(result.success)
        self.assertEqual(self.gateway.opened, [self.file])
        self.assertIn("Открыт файл", result.message)

    def test_open_missing_folder(self) -> None:
        result = self.executor.execute(
            Command(
                name="Папка",
                command_type=CommandType.OPEN_FOLDER,
                target=str(self.folder / "нет"),
            )
        )
        self.assertFalse(result.success)
        self.assertIn("не найдена", result.message)
        self.assertEqual(self.gateway.opened, [])

    def test_open_missing_file(self) -> None:
        result = self.executor.execute(
            Command(
                name="Файл",
                command_type=CommandType.OPEN_FILE,
                target=str(self.file) + ".нет",
            )
        )
        self.assertFalse(result.success)
        self.assertIn("не найден", result.message)

    def test_shutdown(self) -> None:
        result = self.executor.execute(
            Command(
                name="Выключение",
                command_type=CommandType.SHUTDOWN,
                options={"delay": 30, "force": True},
            )
        )
        self.assertTrue(result.success)
        self.assertEqual(self.gateway.shutdowns, [(30, True)])
        self.assertIn("30", result.message)

    def test_shutdown_immediate(self) -> None:
        result = self.executor.execute(
            Command(
                name="Выключение",
                command_type=CommandType.SHUTDOWN,
                options={"delay": 0},
            )
        )
        self.assertTrue(result.success)
        self.assertIn("выключается", result.message)

    def test_gateway_error_is_reported(self) -> None:
        executor = CommandExecutor(FailingGateway())
        result = executor.execute(
            Command(
                name="Папка",
                command_type=CommandType.OPEN_FOLDER,
                target=str(self.folder),
            )
        )
        self.assertFalse(result.success)
        self.assertIn("Система недоступна", result.message)


if __name__ == "__main__":
    unittest.main()
