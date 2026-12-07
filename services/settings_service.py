"""Бизнес-логика работы с настройками."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, UnidentifiedImageError

from config import (
    DEFAULT_CHARACTER_PATH,
    DEFAULT_OPACITY,
    DEFAULT_SETTINGS,
    USER_CHARACTER_PATH,
)
from repositories.settings_repository import SettingsRepository


class SettingsService:
    """Предоставляет типизированный доступ к настройкам."""

    def __init__(self, repository: SettingsRepository) -> None:
        self.repository = repository

    def get_assistant_name(self) -> str:
        value = self.repository.get(
            "assistant_name", DEFAULT_SETTINGS["assistant_name"]
        )
        return (value or "").strip() or DEFAULT_SETTINGS["assistant_name"]

    def set_assistant_name(self, name: str) -> None:
        cleaned = name.strip()[:40]
        if not cleaned:
            cleaned = DEFAULT_SETTINGS["assistant_name"]
        self.repository.set("assistant_name", cleaned)

    def get_opacity(self) -> float:
        raw = self.repository.get("opacity", str(DEFAULT_OPACITY)) or ""
        try:
            value = float(raw)
        except ValueError:
            value = DEFAULT_OPACITY
        return min(1.0, max(0.4, value))

    def set_opacity(self, value: float) -> None:
        self.repository.set("opacity", f"{min(1.0, max(0.4, value)):.2f}")

    def is_always_on_top(self) -> bool:
        return self.repository.get("always_on_top", "1") == "1"

    def set_always_on_top(self, enabled: bool) -> None:
        self.repository.set("always_on_top", "1" if enabled else "0")

    def get_window_position(self) -> tuple[int, int] | None:
        raw_x = self.repository.get("window_x", "")
        raw_y = self.repository.get("window_y", "")
        if not raw_x or not raw_y:
            return None
        try:
            return int(raw_x), int(raw_y)
        except ValueError:
            return None

    def save_window_position(self, x: int, y: int) -> None:
        self.repository.set_many({"window_x": str(x), "window_y": str(y)})

    def reset_window_position(self) -> None:
        self.repository.set_many({"window_x": "", "window_y": ""})

    def get_character_path(self) -> Path | None:
        """Возвращает путь к пользовательскому изображению, если оно есть."""
        if USER_CHARACTER_PATH.is_file():
            return USER_CHARACTER_PATH
        return None

    def get_effective_character_path(self) -> Path:
        return self.get_character_path() or DEFAULT_CHARACTER_PATH

    def save_character_image(self, source: Path | str) -> Path:
        """Проверяет изображение и сохраняет его копию в каталог данных."""
        source_path = Path(source)
        if not source_path.is_file():
            raise ValueError("Файл изображения не найден")

        try:
            with Image.open(source_path) as image:
                image.load()
                prepared = image.convert("RGBA")
        except (UnidentifiedImageError, OSError) as error:
            raise ValueError("Не удалось прочитать изображение") from error

        USER_CHARACTER_PATH.parent.mkdir(parents=True, exist_ok=True)
        prepared.save(USER_CHARACTER_PATH, format="PNG")
        return USER_CHARACTER_PATH

    def reset_character_image(self) -> None:
        if USER_CHARACTER_PATH.exists():
            USER_CHARACTER_PATH.unlink()

    def was_greeting_shown(self) -> bool:
        return self.repository.get("greeting_shown", "0") == "1"

    def mark_greeting_shown(self) -> None:
        self.repository.set("greeting_shown", "1")

    def all(self) -> dict[str, str]:
        return self.repository.get_all()
