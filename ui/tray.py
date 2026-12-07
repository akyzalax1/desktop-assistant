"""Значок приложения в системном трее."""

from __future__ import annotations

import logging
import threading

import pystray

from config import APP_NAME
from ui.avatar import render_tray_icon

logger = logging.getLogger(__name__)


class TrayController:
    """Управляет иконкой в системном трее."""

    def __init__(self, app) -> None:
        self.app = app
        self.icon: pystray.Icon | None = None
        self.thread: threading.Thread | None = None

    def start(self) -> None:
        if self.icon is not None:
            return

        image = render_tray_icon(self.app.settings.get_character_path(), 64)
        menu = pystray.Menu(
            pystray.MenuItem(
                "Открыть помощника", lambda: self._dispatch(self.app.show_character),
                default=True,
            ),
            pystray.MenuItem(
                "Выполнить команду...",
                lambda: self._dispatch(self.app.open_palette),
            ),
            pystray.MenuItem(
                "Управление командами",
                lambda: self._dispatch(self.app.open_commands),
            ),
            pystray.MenuItem(
                "Настройки", lambda: self._dispatch(self.app.open_settings)
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Выход", lambda: self._dispatch(self.app.exit_app)),
        )

        self.icon = pystray.Icon(
            "desktop_assistant", image, f"{APP_NAME} — десктопный помощник", menu
        )
        self.thread = threading.Thread(
            target=self.icon.run, name="tray-icon", daemon=True
        )
        self.thread.start()

    def _dispatch(self, callback) -> None:
        self.app.dispatch(callback)

    def update_icon(self, character_path) -> None:
        if self.icon is not None:
            try:
                self.icon.icon = render_tray_icon(character_path, 64)
            except Exception:  # noqa: BLE001 - иконка не должна ронять приложение
                logger.exception("Не удалось обновить иконку трея")

    def notify(self, message: str, title: str = APP_NAME) -> None:
        if self.icon is None:
            return
        try:
            self.icon.notify(message, title)
        except Exception:  # noqa: BLE001 - уведомления могут быть недоступны
            logger.debug("Уведомление трея недоступно", exc_info=True)

    def stop(self) -> None:
        if self.icon is not None:
            try:
                self.icon.stop()
            except Exception:  # noqa: BLE001
                logger.debug("Ошибка остановки трея", exc_info=True)
            self.icon = None
