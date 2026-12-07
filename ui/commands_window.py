"""Окно управления командами."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from config import APP_NAME, COLOR_SURFACE
from models.command import Command, CommandType
from ui.command_form import CommandForm
from ui.styles import apply_dark_titlebar, center_window


class CommandsWindow(tk.Toplevel):
    """Таблица команд с операциями добавления, изменения и удаления."""

    def __init__(self, app) -> None:
        super().__init__(app.root)
        self.app = app
        self.title(f"Управление командами — {APP_NAME}")
        self.configure(bg=COLOR_SURFACE)
        self.minsize(860, 520)
        if app.character.winfo_viewable():
            self.transient(app.character)
        self.protocol("WM_DELETE_WINDOW", self.close)

        self._commands: dict[str, Command] = {}
        self._status_after: str | None = None

        self._build()
        self.refresh()
        center_window(self, 1040, 640, anchor=app.character)
        apply_dark_titlebar(self)
        self.bind("<Escape>", lambda _event: self.close())

    def _build(self) -> None:
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)

        header = ttk.Frame(container)
        header.pack(fill="x")
        title_block = ttk.Frame(header)
        title_block.pack(side="left")
        ttk.Label(
            title_block, text="Управление командами", style="Title.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            title_block,
            text="Создавайте команды и управляйте ими",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        ttk.Button(
            header, text="+ Добавить команду",
            style="Accent.TButton", command=self.add_command,
        ).pack(side="right")

        toolbar = ttk.Frame(container)
        toolbar.pack(fill="x", pady=(18, 10))
        ttk.Label(toolbar, text="Поиск", style="Muted.TLabel").pack(
            side="left", padx=(0, 10)
        )
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_args: self.refresh())
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True)

        tree_frame = ttk.Frame(container)
        tree_frame.pack(fill="both", expand=True)

        columns = ("name", "type", "target", "description")
        self.tree = ttk.Treeview(
            tree_frame, columns=columns, show="headings", selectmode="browse"
        )
        headings = {
            "name": "Название",
            "type": "Тип",
            "target": "Объект",
            "description": "Описание",
        }
        widths = {"name": 220, "type": 170, "target": 330, "description": 260}
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], anchor="w")

        self.tree.tag_configure(
            CommandType.SHUTDOWN.value, foreground="#ff9a9a"
        )
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(
            tree_frame, orient="vertical", command=self.tree.yview
        )
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<<TreeviewSelect>>", lambda _event: self._update_buttons())
        self.tree.bind("<Double-1>", lambda _event: self.edit_command())
        self.tree.bind("<Delete>", lambda _event: self.delete_command())
        self.tree.bind("<Return>", lambda _event: self.execute_selected())

        footer = ttk.Frame(container)
        footer.pack(fill="x", pady=(12, 0))

        self.status_label = ttk.Label(
            footer, text="", style="Muted.TLabel"
        )
        self.status_label.pack(side="left")

        ttk.Button(footer, text="Закрыть", command=self.close).pack(side="right")
        self.execute_button = ttk.Button(
            footer, text="Выполнить", style="Accent.TButton",
            command=self.execute_selected,
        )
        self.execute_button.pack(side="right", padx=(0, 8))
        self.delete_button = ttk.Button(
            footer, text="Удалить", style="Danger.TButton",
            command=self.delete_command,
        )
        self.delete_button.pack(side="right", padx=(0, 8))
        self.edit_button = ttk.Button(
            footer, text="Изменить", command=self.edit_command
        )
        self.edit_button.pack(side="right", padx=(0, 8))

        self._update_buttons()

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
                values=(
                    command.name,
                    command.type_label,
                    command.target_label,
                    command.description,
                ),
                tags=(command.command_type.value,),
            )

        children = self.tree.get_children()
        if selected_id in children:
            self.tree.selection_set(selected_id)
        elif children:
            self.tree.selection_set(children[0])
            self.tree.focus(children[0])

        self.status_label.configure(text=f"Всего команд: {len(commands)}")
        self._update_buttons()

    def _update_buttons(self) -> None:
        state = "normal" if self.tree.selection() else "disabled"
        self.execute_button.configure(state=state)
        self.edit_button.configure(state=state)
        self.delete_button.configure(state=state)

    def _selected_command(self) -> Command | None:
        selection = self.tree.selection()
        if not selection:
            return None
        return self._commands.get(selection[0])

    # --------------------------------------------------------------- действия
    def add_command(self) -> None:
        CommandForm(self.app, on_saved=self.refresh)

    def edit_command(self) -> None:
        command = self._selected_command()
        if command is None:
            return
        CommandForm(self.app, command=command, on_saved=self.refresh)

    def delete_command(self) -> None:
        command = self._selected_command()
        if command is None:
            return
        confirmed = messagebox.askyesno(
            "Удаление команды",
            f"Удалить команду «{command.name}»?",
            parent=self,
        )
        if not confirmed:
            return
        self.app.command_service.delete(command.id)
        self.app.on_commands_changed()
        self.refresh()

    def execute_selected(self) -> None:
        command = self._selected_command()
        if command is None:
            return
        result = self.app.execute_command(command, parent=self)
        if result is not None:
            self._set_status(result.message, result.success)

    def _set_status(self, text: str, success: bool) -> None:
        if self._status_after is not None:
            try:
                self.after_cancel(self._status_after)
            except tk.TclError:
                pass
        self.status_label.configure(
            text=text, style="Success.TLabel" if success else "Danger.TLabel"
        )
        self._status_after = self.after(7000, self.refresh)

    def close(self) -> None:
        self.app.commands_window = None
        self.destroy()
