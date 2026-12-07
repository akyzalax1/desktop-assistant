"""Тема оформления интерфейса."""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import ttk

from config import (
    COLOR_ACCENT,
    COLOR_ACCENT_HOVER,
    COLOR_BACKGROUND,
    COLOR_BORDER,
    COLOR_DANGER,
    COLOR_MUTED,
    COLOR_SURFACE,
    COLOR_SURFACE_LIGHT,
    COLOR_TEXT,
)

FONT_FAMILY = "Segoe UI"


def apply_theme(root: tk.Misc) -> None:
    """Настраивает стили ttk для тёмной темы."""
    root.configure(bg=COLOR_BACKGROUND)
    root.option_add("*Font", (FONT_FAMILY, 10))
    root.option_add("*TCombobox*Listbox.background", COLOR_SURFACE)
    root.option_add("*TCombobox*Listbox.foreground", COLOR_TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", COLOR_ACCENT)
    root.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(
        ".", background=COLOR_BACKGROUND, foreground=COLOR_TEXT,
        font=(FONT_FAMILY, 10),
    )
    style.configure("TFrame", background=COLOR_BACKGROUND)
    style.configure("Surface.TFrame", background=COLOR_SURFACE)
    style.configure("Card.TFrame", background=COLOR_SURFACE_LIGHT)

    style.configure("TLabel", background=COLOR_BACKGROUND, foreground=COLOR_TEXT)
    style.configure("Surface.TLabel", background=COLOR_SURFACE, foreground=COLOR_TEXT)
    style.configure(
        "Title.TLabel", font=(FONT_FAMILY, 18, "bold"), foreground=COLOR_TEXT
    )
    style.configure(
        "Heading.TLabel", font=(FONT_FAMILY, 12, "bold"), foreground=COLOR_TEXT
    )
    style.configure(
        "Subtitle.TLabel", font=(FONT_FAMILY, 9), foreground=COLOR_MUTED
    )
    style.configure("Muted.TLabel", foreground=COLOR_MUTED)
    style.configure("Success.TLabel", foreground="#3ddc97")
    style.configure("Danger.TLabel", foreground=COLOR_DANGER)

    style.configure(
        "TButton",
        background=COLOR_SURFACE_LIGHT,
        foreground=COLOR_TEXT,
        borderwidth=0,
        focusthickness=0,
        padding=(12, 7),
    )
    style.map(
        "TButton",
        background=[("active", COLOR_BORDER), ("disabled", COLOR_SURFACE)],
        foreground=[("disabled", COLOR_MUTED)],
    )
    style.configure(
        "Accent.TButton", background=COLOR_ACCENT, foreground="#ffffff"
    )
    style.map(
        "Accent.TButton",
        background=[("active", COLOR_ACCENT_HOVER), ("disabled", COLOR_SURFACE)],
        foreground=[("disabled", COLOR_MUTED)],
    )
    style.configure(
        "Danger.TButton", background="#3a2430", foreground=COLOR_DANGER
    )
    style.map("Danger.TButton", background=[("active", "#4a2a38")])
    style.configure(
        "Ghost.TButton", background=COLOR_SURFACE, foreground=COLOR_MUTED
    )
    style.map("Ghost.TButton", background=[("active", COLOR_SURFACE_LIGHT)])

    style.configure(
        "TEntry",
        fieldbackground=COLOR_SURFACE,
        foreground=COLOR_TEXT,
        insertcolor=COLOR_TEXT,
        bordercolor=COLOR_BORDER,
        lightcolor=COLOR_BORDER,
        darkcolor=COLOR_BORDER,
        padding=7,
    )
    style.map("TEntry", bordercolor=[("focus", COLOR_ACCENT)])
    style.configure(
        "TCombobox",
        fieldbackground=COLOR_SURFACE,
        background=COLOR_SURFACE_LIGHT,
        foreground=COLOR_TEXT,
        arrowcolor=COLOR_MUTED,
        bordercolor=COLOR_BORDER,
        padding=6,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", COLOR_SURFACE)],
        foreground=[("readonly", COLOR_TEXT)],
        bordercolor=[("focus", COLOR_ACCENT)],
    )
    style.configure(
        "TSpinbox",
        fieldbackground=COLOR_SURFACE,
        foreground=COLOR_TEXT,
        arrowcolor=COLOR_MUTED,
        bordercolor=COLOR_BORDER,
        padding=6,
    )

    style.configure(
        "Treeview",
        background=COLOR_SURFACE,
        fieldbackground=COLOR_SURFACE,
        foreground=COLOR_TEXT,
        borderwidth=0,
        rowheight=32,
    )
    style.configure(
        "Treeview.Heading",
        background=COLOR_SURFACE_LIGHT,
        foreground=COLOR_MUTED,
        relief="flat",
        font=(FONT_FAMILY, 9, "bold"),
        padding=(8, 6),
    )
    style.map(
        "Treeview",
        background=[("selected", COLOR_ACCENT)],
        foreground=[("selected", "#ffffff")],
    )
    style.map("Treeview.Heading", background=[("active", COLOR_SURFACE_LIGHT)])

    style.configure(
        "TCheckbutton", background=COLOR_BACKGROUND, foreground=COLOR_TEXT
    )
    style.map(
        "TCheckbutton",
        background=[("active", COLOR_BACKGROUND)],
        foreground=[("disabled", COLOR_MUTED)],
    )
    style.configure("TScale", background=COLOR_BACKGROUND, troughcolor=COLOR_SURFACE)
    style.configure(
        "Vertical.TScrollbar",
        background=COLOR_SURFACE_LIGHT,
        troughcolor=COLOR_BACKGROUND,
        bordercolor=COLOR_BACKGROUND,
        arrowcolor=COLOR_MUTED,
    )
    style.configure(
        "Horizontal.TScrollbar",
        background=COLOR_SURFACE_LIGHT,
        troughcolor=COLOR_BACKGROUND,
        bordercolor=COLOR_BACKGROUND,
        arrowcolor=COLOR_MUTED,
    )


def apply_dark_titlebar(window: tk.Toplevel | tk.Tk) -> None:
    """Включает тёмную рамку окна в Windows 10/11."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        window.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
        if not hwnd:
            hwnd = window.winfo_id()

        enabled = ctypes.c_int(1)
        for attribute in (20, 19):
            result = ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, attribute, ctypes.byref(enabled), ctypes.sizeof(enabled)
            )
            if result == 0:
                break

        colors = (
            (35, 0x00352722),  # фон заголовка
            (36, 0x00FFF6F4),  # цвет текста
            (34, 0x00523C35),  # цвет рамки
        )
        for attribute, color in colors:
            value = ctypes.c_int(color)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, attribute, ctypes.byref(value), ctypes.sizeof(value)
            )
    except Exception:  # noqa: BLE001 - оформление не должно ломать приложение
        pass


def center_window(
    window: tk.Toplevel | tk.Tk,
    width: int,
    height: int,
    anchor: tk.Misc | None = None,
) -> None:
    """Размещает окно по центру экрана или рядом с другим окном."""
    window.update_idletasks()
    if anchor is not None and anchor.winfo_viewable():
        x = anchor.winfo_rootx() + anchor.winfo_width() + 18
        y = anchor.winfo_rooty() + 20
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        if x + width > screen_width - 20:
            x = anchor.winfo_rootx() - width - 18
        if y + height > screen_height - 40:
            y = max(20, screen_height - height - 60)
    else:
        x = (window.winfo_screenwidth() - width) // 2
        y = (window.winfo_screenheight() - height) // 2
    window.geometry(f"{width}x{height}+{max(0, x)}+{max(0, y)}")
