"""Тесты моделей предметной области."""

from __future__ import annotations

import unittest

from models.command import Command, CommandType


class CommandTypeTests(unittest.TestCase):
    def test_labels(self) -> None:
        self.assertEqual(CommandType.OPEN_FOLDER.label, "Открыть папку")
        self.assertEqual(CommandType.OPEN_FILE.label, "Открыть файл")
        self.assertEqual(CommandType.SHUTDOWN.label, "Выключить компьютер")

    def test_needs_target(self) -> None:
        self.assertTrue(CommandType.OPEN_FOLDER.needs_target)
        self.assertTrue(CommandType.OPEN_FILE.needs_target)
        self.assertFalse(CommandType.SHUTDOWN.needs_target)

    def test_values(self) -> None:
        self.assertEqual(CommandType("open_folder"), CommandType.OPEN_FOLDER)
        self.assertEqual(CommandType("shutdown"), CommandType.SHUTDOWN)


class CommandModelTests(unittest.TestCase):
    def test_default_options(self) -> None:
        command = Command(name="Тест")
        self.assertEqual(command.delay, 60)
        self.assertFalse(command.force)

    def test_delay_and_force_from_options(self) -> None:
        command = Command(options={"delay": 30, "force": True})
        self.assertEqual(command.delay, 30)
        self.assertTrue(command.force)

    def test_invalid_delay_falls_back(self) -> None:
        command = Command(options={"delay": "abc"})
        self.assertEqual(command.delay, 60)

    def test_target_label_for_path(self) -> None:
        command = Command(
            command_type=CommandType.OPEN_FILE, target="C:/tmp/file.txt"
        )
        self.assertEqual(command.target_label, "C:/tmp/file.txt")

    def test_target_label_for_shutdown(self) -> None:
        command = Command(
            command_type=CommandType.SHUTDOWN,
            options={"delay": 45, "force": True},
        )
        self.assertEqual(command.target_label, "через 45 с (принудительно)")

    def test_copy_is_independent(self) -> None:
        command = Command(name="Тест", options={"delay": 10})
        copied = command.copy()
        copied.name = "Другое"
        copied.options["delay"] = 20
        self.assertEqual(command.name, "Тест")
        self.assertEqual(command.options["delay"], 10)

    def test_type_label(self) -> None:
        command = Command(command_type=CommandType.OPEN_FOLDER)
        self.assertEqual(command.type_label, "Открыть папку")


if __name__ == "__main__":
    unittest.main()
