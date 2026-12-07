"""Всплывающее сообщение рядом с персонажем."""

from __future__ import annotations

import tkinter as tk

from config import (
    COLOR_ACCENT,
    COLOR_BORDER,
    COLOR_DANGER,
    COLOR_SURFACE,
    COLOR_TEXT,
)
from ui.styles import FONT_FAMILY


class SpeechBubble(tk.Toplevel):
    """Небольшое окно с подсказкой или результатом команды."""

    def __init__(
        self,
        parent: tk.Misc,
        anchor: tk.Misc,
        text: str,
        kind: str = "info",
        duration: int = 6000,
    ) -> None:
        super().__init__(parent)
        self.withdraw()
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.configure(bg=COLOR_BORDER)

        self._anchor = anchor
        self._after_id: str | None = None

        border_color = {
            "success": "#2f8f68",
            "error": COLOR_DANGER,
            "info": COLOR_ACCENT,
        }.get(kind, COLOR_ACCENT)

        inner = tk.Frame(self, bg=COLOR_SURFACE, padx=14, pady=10)
        inner.pack(fill="both", expand=True, padx=1, pady=1)

        accent = tk.Frame(inner, bg=border_color, width=3)
        accent.pack(side="left", fill="y", padx=(0, 10))

        message = tk.Label(
            inner,
            text=text,
            bg=COLOR_SURFACE,
            fg=COLOR_TEXT,
            font=(FONT_FAMILY, 10),
            justify="left",
            wraplength=250,
            anchor="w",
        )
        message.pack(side="left", fill="both", expand=True)

        close_button = tk.Label(
            inner,
            text="×",
            bg=COLOR_SURFACE,
            fg="#8b93a8",
            font=(FONT_FAMILY, 13),
            cursor="hand2",
            padx=4,
        )
        close_button.pack(side="right", anchor="n")
        close_button.bind("<Button-1>", lambda _event: self.close())
        message.bind("<Button-1>", lambda _event: self.close())

        self.update_idletasks()
        self._position()
        self.deiconify()
        self.lift()

        if duration > 0:
            self._after_id = self.after(duration, self.close)

    def _position(self) -> None:
        width = self.winfo_reqwidth()
        height = self.winfo_reqheight()
        self.update_idletasks()

        if self._anchor.winfo_viewable():
            anchor_x = self._anchor.winfo_rootx()
            anchor_y = self._anchor.winfo_rooty()
            anchor_width = self._anchor.winfo_width()
            x = anchor_x + anchor_width // 2 - width // 2
            y = anchor_y - height - 8
        else:
            x = (self.winfo_screenwidth() - width) // 2
            y = 80

        x = max(10, min(x, self.winfo_screenwidth() - width - 10))
        y = max(10, y)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def close(self) -> None:
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except tk.TclError:
                pass
            self._after_id = None
        try:
            self.destroy()
        except tk.TclError:
            pass
