"""Главный контроллер приложения."""

from __future__ import annotations

import logging
import queue
import tkinter as tk
from tkinter import messagebox

from PIL import ImageTk

from config import APP_NAME, DB_PATH
from database.connection import Database
from database.schema import initialize_database
from logging_config import setup_logging
from models.command import Command, CommandType, ExecutionResult
from repositories.command_repository import CommandRepository
from repositories.run_repository import RunRepository
from repositories.settings_repository import SettingsRepository
from services.command_service import CommandService
from services.executor import CommandExecutor
from services.settings_service import SettingsService
from services.system_gateway import WindowsSystemGateway
from ui.avatar import render_tray_icon
from ui.character_window import CharacterWindow
from ui.commands_window import CommandsWindow
from ui.palette_window import PaletteWindow
from ui.settings_window import SettingsWindow
from ui.styles import apply_theme
from ui.tray import TrayController

logger = logging.getLogger(__name__)


class DesktopAssistantApp:
    """Связывает интерфейс, сервисы и базу данных."""

    def __init__(self) -> None:
        setup_logging()
        logger.info("Запуск %s", APP_NAME)

        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title(APP_NAME)
        apply_theme(self.root)

        self.database = Database(DB_PATH)
        with self.database.session() as connection:
            initialize_database(connection)

        self.command_repository = CommandRepository(self.database)
        self.run_repository = RunRepository(self.database)
        self.settings_repository = SettingsRepository(self.database)
        self.settings = SettingsService(self.settings_repository)
        self.executor = CommandExecutor(WindowsSystemGateway())
        self.command_service = CommandService(
            self.command_repository, self.run_repository, self.executor
        )

        self.palette_window: PaletteWindow | None = None
        self.commands_window: CommandsWindow | None = None
        self.settings_window: SettingsWindow | None = None

        self._queue: queue.Queue = queue.Queue()
        self._exiting = False
        self._icon_photo: ImageTk.PhotoImage | None = None

        self.character = CharacterWindow(self)
        self.tray = TrayController(self)
        self._update_window_icon()

        self.root.after(100, self._poll_queue)
        self.root.protocol("WM_DELETE_WINDOW", self.exit_app)

    # ---------------------------------------------------------------- запуск
    def run(self) -> None:
        self.character.show()
        self.tray.start()
        if not self.settings.was_greeting_shown():
            self.root.after(700, self._show_greeting)
        self.root.mainloop()

    def _show_greeting(self) -> None:
        name = self.settings.get_assistant_name()
        self.character.show_bubble(
            f"Привет! Я {name}. Нажми на меня, чтобы выполнить команду.",
            "info",
            8000,
        )
        self.settings.mark_greeting_shown()

    # -------------------------------------------------------------- сообщения
    def dispatch(self, callback) -> None:
        """Выполняет callback в главном потоке Tkinter."""
        self._queue.put(callback)

    def _poll_queue(self) -> None:
        while True:
            try:
                callback = self._queue.get_nowait()
            except queue.Empty:
                break
            try:
                callback()
            except Exception:  # noqa: BLE001 - фоновая ошибка не должна закрывать окно
                logger.exception("Ошибка при выполнении отложенного действия")
        self.root.after(100, self._poll_queue)

    # ---------------------------------------------------------------- окна
    def open_palette(self) -> None:
        if self.palette_window is not None and self.palette_window.winfo_exists():
            self.palette_window.deiconify()
            self.palette_window.lift()
            self.palette_window.search_entry.focus_set()
            return
        self.palette_window = PaletteWindow(self)

    def open_commands(self) -> None:
        if self.commands_window is not None and self.commands_window.winfo_exists():
            self.commands_window.deiconify()
            self.commands_window.lift()
            return
        self.commands_window = CommandsWindow(self)

    def open_settings(self) -> None:
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.settings_window.deiconify()
            self.settings_window.lift()
            return
        self.settings_window = SettingsWindow(self)

    def hide_to_tray(self) -> None:
        self.character.hide()
        self.tray.notify("Помощник свёрнут в трей. Нажмите на иконку, чтобы вернуть его.")

    def show_character(self) -> None:
        self.character.show()
        self.character.lift()

    # -------------------------------------------------------------- команды
    def execute_command(
        self, command: Command, parent: tk.Misc | None = None
    ) -> ExecutionResult | None:
        if command.id is None:
            return ExecutionResult(False, "Команда не сохранена", command.name)

        if command.command_type is CommandType.SHUTDOWN:
            if command.delay:
                details = f"Компьютер будет выключен через {command.delay} с."
            else:
                details = "Компьютер будет выключен сразу."
            confirmed = messagebox.askyesno(
                "Выключение компьютера",
                f"Выполнить команду «{command.name}»?\n\n{details}",
                parent=parent or self.character,
            )
            if not confirmed:
                return None

        result = self.command_service.execute(command.id)
        prefix = "✓ " if result.success else "! "
        self.character.show_bubble(
            prefix + result.message,
            "success" if result.success else "error",
        )
        return result

    def on_commands_changed(self) -> None:
        """Обновляет все представления после изменения списка команд."""
        self.character.refresh()
        if self.palette_window is not None and self.palette_window.winfo_exists():
            self.palette_window.refresh()
        if self.commands_window is not None and self.commands_window.winfo_exists():
            self.commands_window.refresh()

    def on_settings_changed(self) -> None:
        """Применяет настройки к окну персонажа и иконке."""
        self.character.apply_settings()
        self._update_window_icon()
        self.tray.update_icon(self.settings.get_character_path())
        for window in (self.palette_window, self.commands_window):
            if window is not None and window.winfo_exists():
                window.attributes("-topmost", self.settings.is_always_on_top())

    def _update_window_icon(self) -> None:
        image = render_tray_icon(self.settings.get_character_path(), 128)
        self._icon_photo = ImageTk.PhotoImage(image)
        try:
            self.root.iconphoto(True, self._icon_photo)
        except tk.TclError:
            logger.debug("Не удалось установить иконку окна", exc_info=True)

    # ---------------------------------------------------------------- выход
    def exit_app(self) -> None:
        if self._exiting:
            return
        parent = self.character if self.character.winfo_viewable() else None
        if not messagebox.askyesno(
            "Выход", "Завершить работу помощника?", parent=parent
        ):
            return

        self._exiting = True
        logger.info("Завершение работы")
        self.tray.stop()
        try:
            self.character.destroy()
        except tk.TclError:
            pass
        self.root.after(50, self.root.destroy)
