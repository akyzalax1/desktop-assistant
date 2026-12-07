"""Тесты сервиса команд."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from errors import ValidationError
from models.command import Command, CommandType
from repositories.command_repository import CommandRepository
from repositories.run_repository import RunRepository
from services.command_service import CommandService
from services.executor import CommandExecutor
from tests.helpers import FakeGateway, TemporaryDatabase


class CommandServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = TemporaryDatabase()
        self.directory = tempfile.TemporaryDirectory()
        self.folder = Path(self.directory.name) / "folder"
        self.folder.mkdir()
        self.file = Path(self.directory.name) / "file.txt"
        self.file.write_text("test", encoding="utf-8")

        self.repository = CommandRepository(self.temp.database)
        self.run_repository = RunRepository(self.temp.database)
        self.gateway = FakeGateway()
        self.service = CommandService(
            self.repository,
            self.run_repository,
            CommandExecutor(self.gateway),
        )

    def tearDown(self) -> None:
        self.temp.cleanup()
        self.directory.cleanup()

    def _command(self, name: str = "Тестовая", **kwargs) -> Command:
        values = {
            "name": name,
            "command_type": CommandType.OPEN_FOLDER,
            "target": str(self.folder),
        }
        values.update(kwargs)
        return Command(**values)

    def test_save_valid_folder(self) -> None:
        saved = self.service.save(self._command())
        self.assertIsNotNone(saved.id)
        self.assertEqual(saved.target, str(self.folder))

    def test_save_valid_file(self) -> None:
        saved = self.service.save(
            self._command(
                "Файл", command_type=CommandType.OPEN_FILE, target=str(self.file)
            )
        )
        self.assertEqual(saved.command_type, CommandType.OPEN_FILE)

    def test_save_trims_name_and_description(self) -> None:
        saved = self.service.save(
            self._command("  С пробелами  ", description="  описание  ")
        )
        self.assertEqual(saved.name, "С пробелами")
        self.assertEqual(saved.description, "описание")

    def test_empty_name_rejected(self) -> None:
        with self.assertRaises(ValidationError) as context:
            self.service.save(self._command("   "))
        self.assertEqual(context.exception.field, "name")

    def test_long_name_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            self.service.save(self._command("а" * 61))

    def test_duplicate_name_rejected(self) -> None:
        self.service.save(self._command("Одинаковая"))
        with self.assertRaises(ValidationError) as context:
            self.service.save(self._command("одинаковая"))
        self.assertEqual(context.exception.field, "name")

    def test_update_keeps_sort_order(self) -> None:
        saved = self.service.save(self._command("Первая"))
        saved.name = "Изменённая"
        updated = self.service.save(saved)
        self.assertEqual(updated.name, "Изменённая")
        self.assertEqual(updated.sort_order, saved.sort_order)

    def test_empty_target_rejected(self) -> None:
        with self.assertRaises(ValidationError) as context:
            self.service.save(self._command(target=""))
        self.assertEqual(context.exception.field, "target")

    def test_missing_target_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            self.service.save(
                self._command(target=str(self.folder / "нет-такой-папки"))
            )

    def test_folder_command_requires_directory(self) -> None:
        with self.assertRaises(ValidationError):
            self.service.save(self._command(target=str(self.file)))

    def test_file_command_requires_file(self) -> None:
        with self.assertRaises(ValidationError):
            self.service.save(
                self._command(
                    "Файл",
                    command_type=CommandType.OPEN_FILE,
                    target=str(self.folder),
                )
            )

    def test_shutdown_normalizes_options(self) -> None:
        saved = self.service.save(
            Command(
                name="Выключение",
                command_type=CommandType.SHUTDOWN,
                options={"delay": "30", "force": 1},
            )
        )
        self.assertEqual(saved.options, {"delay": 30, "force": True})
        self.assertEqual(saved.target, "")

    def test_shutdown_invalid_delay(self) -> None:
        with self.assertRaises(ValidationError) as context:
            self.service.save(
                Command(
                    name="Выключение",
                    command_type=CommandType.SHUTDOWN,
                    options={"delay": -1},
                )
            )
        self.assertEqual(context.exception.field, "delay")

    def test_shutdown_too_long_delay(self) -> None:
        with self.assertRaises(ValidationError):
            self.service.save(
                Command(
                    name="Выключение",
                    command_type=CommandType.SHUTDOWN,
                    options={"delay": 601},
                )
            )

    def test_shutdown_non_numeric_delay(self) -> None:
        with self.assertRaises(ValidationError):
            self.service.save(
                Command(
                    name="Выключение",
                    command_type=CommandType.SHUTDOWN,
                    options={"delay": "скоро"},
                )
            )

    def test_description_limit(self) -> None:
        with self.assertRaises(ValidationError) as context:
            self.service.save(self._command(description="а" * 201))
        self.assertEqual(context.exception.field, "description")

    def test_execute_logs_run(self) -> None:
        saved = self.service.save(self._command("Открыть"))
        result = self.service.execute(saved.id)
        self.assertTrue(result.success)
        self.assertEqual(len(self.gateway.opened), 1)
        self.assertEqual(self.run_repository.count(), 1)

    def test_execute_shutdown_logs_run(self) -> None:
        saved = self.service.save(
            Command(
                name="Выключение",
                command_type=CommandType.SHUTDOWN,
                options={"delay": 15, "force": True},
            )
        )
        result = self.service.execute(saved.id)
        self.assertTrue(result.success)
        self.assertEqual(self.gateway.shutdowns, [(15, True)])
        self.assertEqual(self.run_repository.count(), 1)

    def test_execute_missing_command(self) -> None:
        result = self.service.execute(99999)
        self.assertFalse(result.success)

    def test_delete(self) -> None:
        saved = self.service.save(self._command("Удалить"))
        self.assertTrue(self.service.delete(saved.id))
        self.assertIsNone(self.service.get(saved.id))

    def test_count(self) -> None:
        before = self.service.count()
        self.service.save(self._command("Новая"))
        self.assertEqual(self.service.count(), before + 1)

    def test_search(self) -> None:
        self.service.save(self._command("Поисковая команда"))
        results = self.service.search("Поисковая")
        self.assertEqual(len(results), 1)


if __name__ == "__main__":
    unittest.main()
