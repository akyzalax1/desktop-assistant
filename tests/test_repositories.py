"""Тесты репозиториев."""

from __future__ import annotations

import unittest

from models.command import Command, CommandType, ExecutionResult
from repositories.command_repository import CommandRepository
from repositories.run_repository import RunRepository
from repositories.settings_repository import SettingsRepository
from tests.helpers import TemporaryDatabase


class CommandRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = TemporaryDatabase()
        self.repository = CommandRepository(self.temp.database)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_seed_commands_present(self) -> None:
        self.assertGreaterEqual(self.repository.count(), 1)

    def test_add_and_get(self) -> None:
        command = Command(
            name="Моя папка",
            command_type=CommandType.OPEN_FOLDER,
            target="C:/tmp",
            description="Описание",
            options={"delay": 0},
        )
        saved = self.repository.add(command)
        self.assertIsNotNone(saved.id)

        loaded = self.repository.get(saved.id)
        self.assertEqual(loaded.name, "Моя папка")
        self.assertEqual(loaded.target, "C:/tmp")
        self.assertEqual(loaded.options, {"delay": 0})

    def test_find_by_name_case_insensitive(self) -> None:
        self.repository.add(
            Command(name="Уникальная", command_type=CommandType.SHUTDOWN)
        )
        found = self.repository.find_by_name("уникальная")
        self.assertIsNotNone(found)

    def test_find_by_name_excludes_id(self) -> None:
        saved = self.repository.add(
            Command(name="Уникальная", command_type=CommandType.SHUTDOWN)
        )
        self.assertIsNone(self.repository.find_by_name("Уникальная", saved.id))

    def test_update(self) -> None:
        saved = self.repository.add(
            Command(name="Старое", command_type=CommandType.OPEN_FOLDER)
        )
        saved.name = "Новое"
        saved.target = "C:/tmp"
        updated = self.repository.update(saved)
        self.assertEqual(updated.name, "Новое")
        self.assertEqual(updated.target, "C:/tmp")

    def test_delete(self) -> None:
        saved = self.repository.add(
            Command(name="Удаляемая", command_type=CommandType.SHUTDOWN)
        )
        self.assertTrue(self.repository.delete(saved.id))
        self.assertIsNone(self.repository.get(saved.id))

    def test_delete_missing(self) -> None:
        self.assertFalse(self.repository.delete(99999))

    def test_search(self) -> None:
        self.repository.add(
            Command(name="Калькулятор", command_type=CommandType.OPEN_FILE)
        )
        results = self.repository.search("калькул")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].name, "Калькулятор")

    def test_search_empty_returns_all(self) -> None:
        self.assertEqual(
            len(self.repository.search("")), self.repository.count()
        )

    def test_next_sort_order(self) -> None:
        order = self.repository.next_sort_order()
        self.repository.add(
            Command(
                name="Сортировка", command_type=CommandType.SHUTDOWN,
                sort_order=order,
            )
        )
        self.assertEqual(self.repository.next_sort_order(), order + 1)


class SettingsRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = TemporaryDatabase()
        self.repository = SettingsRepository(self.temp.database)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_get_default(self) -> None:
        self.assertEqual(self.repository.get("unknown", "fallback"), "fallback")

    def test_set_and_get(self) -> None:
        self.repository.set("key", "value")
        self.assertEqual(self.repository.get("key"), "value")

    def test_set_updates(self) -> None:
        self.repository.set("key", "one")
        self.repository.set("key", "two")
        self.assertEqual(self.repository.get("key"), "two")

    def test_set_many(self) -> None:
        self.repository.set_many({"a": "1", "b": "2"})
        values = self.repository.get_all()
        self.assertEqual(values["a"], "1")
        self.assertEqual(values["b"], "2")


class RunRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = TemporaryDatabase()
        self.repository = RunRepository(self.temp.database)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_add_and_recent(self) -> None:
        result = ExecutionResult(True, "Готово", "Команда")
        saved = self.repository.add(result, None)
        self.assertIsNotNone(saved.id)
        self.assertTrue(saved.success)

        recent = self.repository.recent()
        self.assertEqual(len(recent), 1)
        self.assertEqual(recent[0].message, "Готово")

    def test_count_and_clear(self) -> None:
        self.repository.add(ExecutionResult(True, "1", "A"), None)
        self.repository.add(ExecutionResult(False, "2", "B"), None)
        self.assertEqual(self.repository.count(), 2)
        self.repository.clear()
        self.assertEqual(self.repository.count(), 0)


if __name__ == "__main__":
    unittest.main()
