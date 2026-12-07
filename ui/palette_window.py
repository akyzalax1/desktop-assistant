"""Окно быстрого выполнения команд."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from config import (
    APP_NAME,
    COLOR_DANGER,
    COLOR_MUTED,
    COLOR_SUCCESS,
    COLOR_SURFACE,
)
from models.command import Command, CommandType
from ui.styles import apply_dark_titlebar, center_window


class PaletteWindow(tk.Toplevel):
    """Список команд с поиском и быстрым запуском."""

    def __init__(self, app) -> None:
        super().__init__(app.root)
        self.app = app
        self.title(f"Команды — {APP_NAME}")
        self.configure(bg=COLOR_SURFACE)
        self.minsize(520, 440)
        if app.character.winfo_viewable():
            self.transient(app.character)
        self.attributes("-topmost", app.settings.is_always_on_top())
        self.protocol("WM_DELETE_WINDOW", self.close)

        self._commands: dict[str, Command] = {}
        self._status_after: str | None = None
        self._default_status = ""

        self._build()
        self.refresh()
        center_window(self, 600, 500, anchor=app.character)
        apply_dark_titlebar(self)
        self.bind("<Escape>", lambda _event: self.close())
        self.bind("<Return>", self._on_return)
        self.after(60, self.search_entry.focus_set)

    def _build(self) -> None:
        container = ttk.Frame(self, padding=18)
        container.pack(fill="both", expand=True)

        header = ttk.Frame(container)
        header.pack(fill="x")
        ttk.Label(header, text="Что сделать?", style="Title.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            header,
            text="Выберите команду или найдите её по названию",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 14))

        search_frame = ttk.Frame(container)
        search_frame.pack(fill="x", pady=(0, 10))
        ttk.Label(search_frame, text="Поиск", style="Muted.TLabel").pack(
            side="left", padx=(0, 10)
        )
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_args: self.refresh())
        self.search_entry = ttk.Entry(
            search_frame, textvariable=self.search_var
        )
        self.search_entry.pack(side="left", fill="x", expand=True)

        tree_frame = ttk.Frame(container)
        tree_frame.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(
            tree_frame,
            columns=("name", "type"),
            show="headings",
            selectmode="browse",
            height=9,
        )
        self.tree.heading("name", text="Команда")
        self.tree.heading("type", text="Тип")
        self.tree.column("name", width=310, anchor="w")
        self.tree.column("type", width=210, anchor="w")
        self.tree.tag_configure(
            CommandType.SHUTDOWN.value, foreground="#ff9a9a"
        )
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(
            tree_frame, orient="vertical", command=self.tree.yview
        )
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<Double-1>", lambda _event: self.execute_selected())
        self.tree.bind("<<TreeviewSelect>>", lambda _event: self._update_buttons())

        self.status_label = ttk.Label(
            container, text="", style="Muted.TLabel", wraplength=540
        )
        self.status_label.pack(fill="x", pady=(10, 4))

        buttons = ttk.Frame(container)
        buttons.pack(fill="x", pady=(8, 0))

        ttk.Button(
            buttons, text="Управление командами",
            style="Ghost.TButton", command=self.app.open_commands,
        ).pack(side="left")
        ttk.Button(
            buttons, text="Настройки",
            style="Ghost.TButton", command=self.app.open_settings,
        ).pack(side="left", padx=(8, 0))

        ttk.Button(
            buttons, text="Закрыть", command=self.close
        ).pack(side="right")
        self.execute_button = ttk.Button(
            buttons, text="Выполнить",
            style="Accent.TButton", command=self.execute_selected,
        )
        self.execute_button.pack(side="right", padx=(0, 8))

    # ------------------------------------------------------------------ данные
    def refresh(self) -> None:
        selected = self.tree.selection()
        selected_id = selected[0] if selected else None

        commands = self.app.command_service.search(self.search_var.get())
        self._commands = {str(command.id): command for command in commands}

        self.tree.delete(*self.tree.get_children())
        for command in commands:
            self.tree.insert(
                "",
                "end",
                iid=str(command.id),
                values=(command.name, command.type_label),
                tags=(command.command_type.value,),
            )

        children = self.tree.get_children()
        if selected_id in children:
            self.tree.selection_set(selected_id)
        elif children:
            self.tree.selection_set(children[0])
            self.tree.focus(children[0])

        if not commands:
            if self.search_var.get().strip():
                self.set_status("Ничего не найдено", False)
            else:
                self.set_status(
                    "Команд пока нет. Нажмите «Управление командами», "
                    "чтобы добавить первую.",
                    False,
                )
        else:
            self._default_status = f"Всего команд: {len(commands)}"
            if self._status_after is None:
                self.status_label.configure(
                    text=self._default_status, style="Muted.TLabel"
                )
        self._update_buttons()

    def _update_buttons(self) -> None:
        state = "normal" if self.tree.selection() else "disabled"
        self.execute_button.configure(state=state)

    def _selected_command(self) -> Command | None:
        selection = self.tree.selection()
        if not selection:
            return None
        return self._commands.get(selection[0])

    # --------------------------------------------------------------- действия
    def execute_selected(self) -> None:
        command = self._selected_command()
        if command is None:
            return
        result = self.app.execute_command(command, parent=self)
        if result is None:
            return
        self.set_status(result.message, result.success)

    def _on_return(self, _event: tk.Event) -> None:
        self.execute_selected()

    def set_status(self, text: str, success: bool = True) -> None:
        if self._status_after is not None:
            try:
                self.after_cancel(self._status_after)
            except tk.TclError:
                pass
            self._status_after = None

        self.status_label.configure(
            text=text,
            style="Success.TLabel" if success else "Danger.TLabel",
        )
        self._status_after = self.after(7000, self._clear_status)

    def _clear_status(self) -> None:
        self._status_after = None
        self.status_label.configure(
            text=self._default_status, style="Muted.TLabel"
        )

    def close(self) -> None:
        self.app.palette_window = None
        self.destroy()
