"""Конфигурация приложения «Компаньон».

Модуль определяет пути к ресурсам и данным, а также общие константы,
используемые остальными частями приложения.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

APP_NAME = "Компаньон"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Десктопный помощник с командами и персонажем"

# Цвет-ключ для прозрачного фона окна персонажа.
TRANSPARENT_COLOR = "#00ff01"

# Цвета интерфейса.
COLOR_BACKGROUND = "#171a23"
COLOR_SURFACE = "#222735"
COLOR_SURFACE_LIGHT = "#2c3346"
COLOR_ACCENT = "#7c5cff"
COLOR_ACCENT_HOVER = "#9278ff"
COLOR_INFO = "#4cc9f0"
COLOR_TEXT = "#f4f6ff"
COLOR_MUTED = "#a7afc4"
COLOR_SUCCESS = "#3ddc97"
COLOR_DANGER = "#ff6b6b"
COLOR_BORDER = "#353c52"


def _application_dir() -> Path:
    """Возвращает каталог, из которого запущено приложение."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def _resource_dir() -> Path:
    """Возвращает каталог со встроенными ресурсами."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent


def _is_writable(directory: Path) -> bool:
    """Проверяет, можно ли создавать файлы в каталоге."""
    try:
        directory.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=directory, delete=True):
            pass
        return True
    except OSError:
        return False


def _resolve_data_dir() -> Path:
    """Выбирает каталог для базы данных и пользовательских файлов."""
    override = os.getenv("DESKTOP_ASSISTANT_DATA_DIR")
    if override:
        directory = Path(override).expanduser()
        directory.mkdir(parents=True, exist_ok=True)
        return directory

    candidate = _application_dir() / "data"
    if _is_writable(candidate):
        return candidate

    fallback = Path(os.getenv("APPDATA", Path.home())) / "DesktopAssistant"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


BASE_DIR = _application_dir()
ASSETS_DIR = _resource_dir() / "assets"
DATA_DIR = _resolve_data_dir()

DB_PATH = DATA_DIR / "assistant.db"
LOG_PATH = DATA_DIR / "assistant.log"
USER_CHARACTER_PATH = DATA_DIR / "character.png"
DEFAULT_CHARACTER_PATH = ASSETS_DIR / "character_base.png"

# Параметры окна персонажа по умолчанию.
CHARACTER_WIDTH = 300
CHARACTER_HEIGHT = 390
DEFAULT_OPACITY = 0.96
DEFAULT_ALWAYS_ON_TOP = True

# Ограничения для команд.
MAX_COMMAND_NAME_LENGTH = 60
MAX_COMMAND_DESCRIPTION_LENGTH = 200
MAX_SHUTDOWN_DELAY = 600

# Настройки по умолчанию.
DEFAULT_SETTINGS = {
    "assistant_name": APP_NAME,
    "opacity": str(DEFAULT_OPACITY),
    "always_on_top": "1",
    "window_x": "",
    "window_y": "",
    "greeting_shown": "0",
}
