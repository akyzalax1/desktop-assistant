"""Окно персонажа — основной визуальный элемент помощника."""

from __future__ import annotations

import tkinter as tk

from PIL import ImageTk

from config import (
    CHARACTER_HEIGHT,
    CHARACTER_WIDTH,
    COLOR_ACCENT,
    COLOR_SURFACE,
    COLOR_TEXT,
    TRANSPARENT_COLOR,
)
from ui.avatar import render_avatar
from ui.speech_bubble import SpeechBubble
from ui.styles import FONT_FAMILY


class CharacterWindow(tk.Toplevel):
    """Нетипичное главное окно: изображение персонажа на рабочем столе."""

    def __init__(self, app) -> None:
        super().__init__(app.root)
        self.app = app
        self.withdraw()

        self.overrideredirect(True)
        self.configure(bg=TRANSPARENT_COLOR)
        self.attributes("-transparentcolor", TRANSPARENT_COLOR)
        self.attributes("-topmost", app.settings.is_always_on_top())
        self.attributes("-alpha", app.settings.get_opacity())

        self.canvas = tk.Canvas(
            self,
            width=CHARACTER_WIDTH,
            height=CHARACTER_HEIGHT,
            bg=TRANSPARENT_COLOR,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack()

        self._photo: ImageTk.PhotoImage | None = None
        self._bubble: SpeechBubble | None = None
        self._drag_start: tuple[int, int, int, int] | None = None
        self._moved = False

        self._build_menu()
        self._bind_events()
        self.refresh()
        self._place_window()

    # ------------------------------------------------------------------ вид
    def refresh(self) -> None:
        """Перерисовывает персонажа с учётом настроек и числа команд."""
        image = render_avatar(
            self.app.settings.get_character_path(),
            self.app.settings.get_assistant_name(),
            self.app.command_service.count(),
            CHARACTER_WIDTH,
            CHARACTER_HEIGHT,
        )
        self._photo = ImageTk.PhotoImage(image)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self._photo)

    def apply_settings(self) -> None:
        """Применяет изменённые настройки внешнего вида."""
        self.attributes("-topmost", self.app.settings.is_always_on_top())
        self.attributes("-alpha", self.app.settings.get_opacity())
        self.refresh()

    # ------------------------------------------------------------- положение
    def _place_window(self) -> None:
        position = self.app.settings.get_window_position()
        if position is None:
            x = self.winfo_screenwidth() - CHARACTER_WIDTH - 70
            y = self.winfo_screenheight() - CHARACTER_HEIGHT - 120
        else:
            x, y = position

        max_x = self.winfo_screenwidth() - CHARACTER_WIDTH
        max_y = self.winfo_screenheight() - CHARACTER_HEIGHT
        x = max(0, min(x, max_x))
        y = max(0, min(y, max_y))
        self.geometry(f"{CHARACTER_WIDTH}x{CHARACTER_HEIGHT}+{x}+{y}")

    def reset_position(self) -> None:
        self.app.settings.reset_window_position()
        self._place_window()

    # ---------------------------------------------------------------- события
    def _bind_events(self) -> None:
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_motion)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Button-3>", self._on_right_click)

    def _on_press(self, event: tk.Event) -> None:
        self._drag_start = (
            event.x_root,
            event.y_root,
            self.winfo_x(),
            self.winfo_y(),
        )
        self._moved = False

    def _on_motion(self, event: tk.Event) -> None:
        if self._drag_start is None:
            return
        start_x, start_y, window_x, window_y = self._drag_start
        delta_x = event.x_root - start_x
        delta_y = event.y_root - start_y
        if abs(delta_x) > 3 or abs(delta_y) > 3:
            self._moved = True
        self.geometry(f"+{window_x + delta_x}+{window_y + delta_y}")

    def _on_release(self, _event: tk.Event) -> None:
        if self._drag_start is None:
            return
        self._drag_start = None
        if self._moved:
            self.app.settings.save_window_position(self.winfo_x(), self.winfo_y())
        else:
            self.app.open_palette()

    def _on_right_click(self, event: tk.Event) -> None:
        try:
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()

    def _build_menu(self) -> None:
        self.menu = tk.Menu(
            self,
            tearoff=0,
            bg=COLOR_SURFACE,
            fg=COLOR_TEXT,
            activebackground=COLOR_ACCENT,
            activeforeground="#ffffff",
            bd=0,
            relief="flat",
            font=(FONT_FAMILY, 10),
        )
        self.menu.add_command(
            label="Выполнить команду", command=self.app.open_palette
        )
        self.menu.add_command(
            label="Управление командами", command=self.app.open_commands
        )
        self.menu.add_command(label="Настройки", command=self.app.open_settings)
        self.menu.add_separator()
        self.menu.add_command(
            label="Скрыть в трей", command=self.app.hide_to_tray
        )
        self.menu.add_command(label="Выход", command=self.app.exit_app)

    # -------------------------------------------------------------------- окно
    def show(self) -> None:
        self.deiconify()
        self.lift()

    def hide(self) -> None:
        self.withdraw()

    def show_bubble(self, text: str, kind: str = "info", duration: int = 6000) -> None:
        """Показывает сообщение рядом с персонажем."""
        if self._bubble is not None:
            self._bubble.close()
            self._bubble = None
        if not self.winfo_viewable():
            return
        self._bubble = SpeechBubble(self, self, text, kind, duration)
