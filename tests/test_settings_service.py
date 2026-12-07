"""Тесты сервиса настроек."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from repositories.settings_repository import SettingsRepository
from services.settings_service import SettingsService
from tests.helpers import TemporaryDatabase


class SettingsServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = TemporaryDatabase()
        self.repository = SettingsRepository(self.temp.database)
        self.service = SettingsService(self.repository)
        self.directory = tempfile.TemporaryDirectory()
        self.character_path = Path(self.directory.name) / "character.png"

    def tearDown(self) -> None:
        self.temp.cleanup()
        self.directory.cleanup()

    def test_default_name(self) -> None:
        self.assertEqual(self.service.get_assistant_name(), "Компаньон")

    def test_set_name(self) -> None:
        self.service.set_assistant_name("Помощник")
        self.assertEqual(self.service.get_assistant_name(), "Помощник")

    def test_empty_name_uses_default(self) -> None:
        self.service.set_assistant_name("   ")
        self.assertEqual(self.service.get_assistant_name(), "Компаньон")

    def test_opacity_default(self) -> None:
        self.assertAlmostEqual(self.service.get_opacity(), 0.96)

    def test_opacity_clamped(self) -> None:
        self.service.set_opacity(2.0)
        self.assertEqual(self.service.get_opacity(), 1.0)
        self.service.set_opacity(0.1)
        self.assertEqual(self.service.get_opacity(), 0.4)

    def test_always_on_top(self) -> None:
        self.assertTrue(self.service.is_always_on_top())
        self.service.set_always_on_top(False)
        self.assertFalse(self.service.is_always_on_top())

    def test_window_position(self) -> None:
        self.assertIsNone(self.service.get_window_position())
        self.service.save_window_position(100, 200)
        self.assertEqual(self.service.get_window_position(), (100, 200))
        self.service.reset_window_position()
        self.assertIsNone(self.service.get_window_position())

    def test_greeting_flag(self) -> None:
        self.assertFalse(self.service.was_greeting_shown())
        self.service.mark_greeting_shown()
        self.assertTrue(self.service.was_greeting_shown())

    def test_save_character_image(self) -> None:
        source = Path(self.directory.name) / "source.png"
        Image.new("RGB", (40, 40), "red").save(source)

        with patch("services.settings_service.USER_CHARACTER_PATH",
                   self.character_path):
            saved = self.service.save_character_image(source)
            self.assertEqual(saved, self.character_path)
            self.assertTrue(self.character_path.is_file())

            self.assertEqual(
                self.service.get_character_path(), self.character_path
            )
            self.service.reset_character_image()
            self.assertFalse(self.character_path.exists())

    def test_save_invalid_image(self) -> None:
        source = Path(self.directory.name) / "bad.txt"
        source.write_text("not an image", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.service.save_character_image(source)

    def test_save_missing_image(self) -> None:
        with self.assertRaises(ValueError):
            self.service.save_character_image(
                Path(self.directory.name) / "missing.png"
            )

    def test_effective_character_path_uses_default(self) -> None:
        with patch("services.settings_service.USER_CHARACTER_PATH",
                   self.character_path):
            effective = self.service.get_effective_character_path()
            self.assertTrue(effective.name.endswith("character_base.png"))


if __name__ == "__main__":
    unittest.main()
