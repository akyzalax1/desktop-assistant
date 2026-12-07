"""Форма создания и редактирования команды."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from config import (
    COLOR_ACCENT,
    COLOR_BORDER,
    COLOR_MUTED,
    COLOR_SURFACE,
    COLOR_TEXT,
    MAX_SHUTDOWN_DELAY,
)
from errors import ValidationError
from models.command import Command, CommandType
from ui.styles import FONT_FAMILY, apply_dark_titlebar, center_window

TYPE_LABELS = {
    CommandType.OPEN_FOLDER: CommandType.OPEN_FOLDER.label,
    CommandType.OPEN_FILE: CommandType.OPEN_FILE.label,
    CommandType.SHUTDOWN: CommandType.SHUTDOWN.label,
}
LABEL_TYPES = {label: command_type for command_type, label in TYPE_LABELS.items()}


class CommandForm(tk.Toplevel):
    """Диалог добавления или изменения команды."""

    def __init__(self, app, command: Command | None = None, on_saved=None) -> None:
        super().__init__(app.root)
        self.app = app
        self.command = command.copy() if command else Command()
        self.on_saved = on_saved
        self._parent = app.commands_window or app.character

        self.title("Команда — " + ("редактирование" if command else "создание"))
        self.configure(bg=COLOR_SURFACE)
        self.resizable(False, False)
        if self._parent.winfo_viewable():
            self.transient(self._parent)
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.bind("<Escape>", lambda _event: self.close())
        self.bind("<Control-Return>", lambda _event: self.save())

        self._build()
        self._fill()
        center_window(self, 620, 610, anchor=self._parent)
        apply_dark_titlebar(self)
        self.grab_set()
        self.after(50, self.name_entry.focus_set)

    # ------------------------------------------------------------------- вид
    def _build(self) -> None:
        container = ttk.Frame(self, padding=22)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)

        ttk.Label(
            container,
            text="Редактирование команды" if self.command.id else "Новая команда",
            style="Title.TLabel",
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            container,
            text="Задайте название, тип и параметры действия",
            style="Subtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(2, 18))

        form = ttk.Frame(container)
        form.grid(row=2, column=0, sticky="nsew")
        form.columnconfigure(1, weight=1)

        # Название.
        ttk.Label(form, text="Название").grid(
            row=0, column=0, sticky="w", pady=(0, 6)
        )
        self.name_var = tk.StringVar()
        self.name_entry = ttk.Entry(form, textvariable=self.name_var)
        self.name_entry.grid(row=0, column=1, columnspan=2, sticky="ew",
                             pady=(0, 14))

        # Тип.
        ttk.Label(form, text="Тип команды").grid(
            row=1, column=0, sticky="w", pady=(0, 6)
        )
        self.type_var = tk.StringVar(value=TYPE_LABELS[CommandType.OPEN_FOLDER])
        self.type_combo = ttk.Combobox(
            form,
            textvariable=self.type_var,
            values=list(LABEL_TYPES.keys()),
            state="readonly",
        )
        self.type_combo.grid(row=1, column=1, columnspan=2, sticky="ew",
                             pady=(0, 14))
        self.type_combo.bind("<<ComboboxSelected>>", self._on_type_change)

        # Объект команды.
        self.target_label = ttk.Label(form, text="Папка")
        self.target_label.grid(row=2, column=0, sticky="w", pady=(0, 6))

        self.target_frame = ttk.Frame(form)
        self.target_frame.grid(row=2, column=1, columnspan=2, sticky="ew",
                               pady=(0, 14))
        self.target_frame.columnconfigure(0, weight=1)
        self.target_var = tk.StringVar()
        self.target_entry = ttk.Entry(
            self.target_frame, textvariable=self.target_var
        )
        self.target_entry.grid(row=0, column=0, sticky="ew")
        self.browse_button = ttk.Button(
            self.target_frame, text="Обзор…", command=self.browse
        )
        self.browse_button.grid(row=0, column=1, padx=(8, 0))

        # Параметры выключения.
        self.shutdown_frame = ttk.Frame(form)
        self.shutdown_frame.grid(row=3, column=1, columnspan=2, sticky="ew",
                                 pady=(0, 14))
        self.shutdown_frame.columnconfigure(1, weight=1)
        ttk.Label(self.shutdown_frame, text="Задержка, секунд").grid(
            row=0, column=0, sticky="w"
        )
        self.delay_var = tk.StringVar(value="60")
        self.delay_spin = ttk.Spinbox(
            self.shutdown_frame,
            from_=0,
            to=MAX_SHUTDOWN_DELAY,
            textvariable=self.delay_var,
            width=10,
        )
        self.delay_spin.grid(row=0, column=1, sticky="w", padx=(12, 0))
        self.force_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            self.shutdown_frame,
            text="Принудительно закрыть программы",
            variable=self.force_var,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(10, 0))
        ttk.Label(
            self.shutdown_frame,
            text="Перед выключением приложение попросит подтверждение.",
            style="Muted.TLabel",
        ).grid(row=2, column=0, columnspan=2, sticky="w", pady=(8, 0))

        # Описание.
        ttk.Label(form, text="Описание").grid(
            row=4, column=0, sticky="nw", pady=(0, 6)
        )
        text_frame = tk.Frame(
            form,
            bg=COLOR_SURFACE,
            highlightthickness=1,
            highlightbackground=COLOR_BORDER,
            highlightcolor=COLOR_ACCENT,
        )
        text_frame.grid(row=4, column=1, columnspan=2, sticky="ew")
        self.description_text = tk.Text(
            text_frame,
            height=3,
            wrap="word",
            bg=COLOR_SURFACE,
            fg=COLOR_TEXT,
            insertbackground=COLOR_TEXT,
            relief="flat",
            bd=0,
            padx=8,
            pady=6,
            font=(FONT_FAMILY, 10),
        )
        self.description_text.pack(fill="both", expand=True)

        ttk.Label(
            form,
            text="Необязательно: короткое пояснение для списка команд",
            style="Muted.TLabel",
        ).grid(row=5, column=1, columnspan=2, sticky="w", pady=(4, 0))

        # Кнопки.
        buttons = ttk.Frame(container)
        buttons.grid(row=3, column=0, sticky="ew", pady=(24, 0))
        ttk.Button(buttons, text="Отмена", command=self.close).pack(side="right")
        ttk.Button(
            buttons, text="Сохранить", style="Accent.TButton", command=self.save
        ).pack(side="right", padx=(0, 8))

        self._on_type_change()

    # ------------------------------------------------------------------ данные
    def _fill(self) -> None:
        if self.command.id is None:
            return
        self.name_var.set(self.command.name)
        self.type_var.set(TYPE_LABELS[self.command.command_type])
        self.target_var.set(self.command.target)
        self.delay_var.set(str(self.command.delay))
        self.force_var.set(self.command.force)
        self.description_text.insert("1.0", self.command.description)

    def _current_type(self) -> CommandType:
        return LABEL_TYPES[self.type_var.get()]

    def _on_type_change(self, _event=None) -> None:
        command_type = self._current_type()
        if command_type.needs_target:
            self.shutdown_frame.grid_remove()
            self.target_label.grid()
            self.target_frame.grid()
            self.target_label.configure(
                text="Папка" if command_type is CommandType.OPEN_FOLDER else "Файл"
            )
        else:
            self.target_frame.grid_remove()
            self.shutdown_frame.grid()
            self.target_label.grid_remove()

    def browse(self) -> None:
        command_type = self._current_type()
        current = self.target_var.get().strip()
        initial = str(Path(current).parent) if current else str(Path.home())

        if command_type is CommandType.OPEN_FOLDER:
            path = filedialog.askdirectory(
                parent=self, title="Выберите папку", initialdir=initial
            )
        else:
            path = filedialog.askopenfilename(
                parent=self, title="Выберите файл", initialdir=initial
            )
        if path:
            self.target_var.set(path)

    # ---------------------------------------------------------------- действия
    def save(self) -> None:
        command = Command(
            id=self.command.id,
            name=self.name_var.get(),
            command_type=self._current_type(),
            target=self.target_var.get(),
            description=self.description_text.get("1.0", "end").strip(),
            options={
                "delay": self.delay_var.get(),
                "force": bool(self.force_var.get()),
            },
        )
        try:
            saved = self.app.command_service.save(command)
        except ValidationError as error:
            messagebox.showerror("Проверьте данные", error.message, parent=self)
            self._focus_field(error.field)
            return

        self.command = saved
        self.app.on_commands_changed()
        if self.on_saved is not None:
            self.on_saved()
        self.close()

    def _focus_field(self, field: str) -> None:
        widget = {
            "name": self.name_entry,
            "target": self.target_entry,
            "delay": self.delay_spin,
            "description": self.description_text,
        }.get(field)
        if widget is not None:
            widget.focus_set()

    def close(self) -> None:
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()
