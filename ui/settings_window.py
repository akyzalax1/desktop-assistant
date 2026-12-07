"""Окно настроек помощника."""

from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from config import APP_NAME, APP_VERSION, COLOR_SURFACE
from ui.avatar import render_circle
from ui.styles import apply_dark_titlebar, center_window


class SettingsWindow(tk.Toplevel):
    """Настройки персонажа, имени и внешнего вида."""

    def __init__(self, app) -> None:
        super().__init__(app.root)
        self.app = app
        self.title(f"Настройки — {APP_NAME}")
        self.configure(bg=COLOR_SURFACE)
        self.resizable(False, False)
        if app.character.winfo_viewable():
            self.transient(app.character)
        self.protocol("WM_DELETE_WINDOW", self.close)

        self._pending_image: Path | None = None
        self._reset_image = False
        self._preview_photo: ImageTk.PhotoImage | None = None

        self._build()
        self._update_preview()
        center_window(self, 660, 720, anchor=app.character)
        apply_dark_titlebar(self)
        self.bind("<Escape>", lambda _event: self.close())

    def _build(self) -> None:
        container = ttk.Frame(self, padding=22)
        container.pack(fill="both", expand=True)

        ttk.Label(container, text="Настройки", style="Title.TLabel").pack(
            anchor="w"
        )
        ttk.Label(
            container,
            text="Внешний вид и поведение помощника",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 18))

        # Персонаж.
        ttk.Label(container, text="Персонаж", style="Heading.TLabel").pack(
            anchor="w"
        )
        character_frame = ttk.Frame(container)
        character_frame.pack(fill="x", pady=(8, 18))

        preview_bg = tk.Frame(character_frame, bg=COLOR_SURFACE, width=200,
                              height=200)
        preview_bg.pack(side="left")
        preview_bg.pack_propagate(False)
        self.preview_canvas = tk.Canvas(
            preview_bg, width=200, height=200, bg=COLOR_SURFACE,
            highlightthickness=0, bd=0,
        )
        self.preview_canvas.pack(fill="both", expand=True)

        controls = ttk.Frame(character_frame)
        controls.pack(side="left", fill="both", expand=True, padx=(20, 0))
        ttk.Button(
            controls, text="Выбрать изображение…", command=self.choose_image
        ).pack(anchor="w")
        ttk.Button(
            controls, text="Вернуть стандартного персонажа",
            style="Ghost.TButton", command=self.reset_image,
        ).pack(anchor="w", pady=(8, 0))
        ttk.Label(
            controls,
            text="Подойдёт PNG, JPG или BMP.\n"
                 "Изображение будет вписано в круг.",
            style="Muted.TLabel",
            justify="left",
        ).pack(anchor="w", pady=(14, 0))

        # Имя.
        ttk.Label(container, text="Имя помощника", style="Heading.TLabel").pack(
            anchor="w"
        )
        self.name_var = tk.StringVar(
            value=self.app.settings.get_assistant_name()
        )
        name_entry = ttk.Entry(container, textvariable=self.name_var)
        name_entry.pack(fill="x", pady=(8, 18))

        # Внешний вид.
        ttk.Label(container, text="Внешний вид", style="Heading.TLabel").pack(
            anchor="w"
        )

        opacity_frame = ttk.Frame(container)
        opacity_frame.pack(fill="x", pady=(8, 0))
        ttk.Label(opacity_frame, text="Прозрачность окна").pack(side="left")
        self.opacity_var = tk.DoubleVar(
            value=self.app.settings.get_opacity() * 100
        )
        self.opacity_label = ttk.Label(
            opacity_frame, text=f"{int(self.opacity_var.get())}%",
            style="Muted.TLabel",
        )
        self.opacity_label.pack(side="right")
        self.opacity_scale = ttk.Scale(
            container,
            from_=40,
            to=100,
            orient="horizontal",
            variable=self.opacity_var,
            command=self._on_opacity,
        )
        self.opacity_scale.pack(fill="x", pady=(6, 12))

        self.always_on_top_var = tk.BooleanVar(
            value=self.app.settings.is_always_on_top()
        )
        ttk.Checkbutton(
            container,
            text="Поверх остальных окон",
            variable=self.always_on_top_var,
        ).pack(anchor="w")

        # Положение.
        ttk.Label(container, text="Положение на экране", style="Heading.TLabel").pack(
            anchor="w", pady=(18, 0)
        )
        ttk.Button(
            container, text="Вернуть персонажа в правый нижний угол",
            style="Ghost.TButton", command=self.reset_position,
        ).pack(anchor="w", pady=(8, 0))

        # Кнопки.
        footer = ttk.Frame(container)
        footer.pack(fill="x", pady=(26, 0))
        ttk.Button(
            footer, text="Проверить", style="Ghost.TButton",
            command=self.test_character,
        ).pack(side="left")
        ttk.Button(footer, text="Отмена", command=self.close).pack(side="right")
        ttk.Button(
            footer, text="Сохранить", style="Accent.TButton",
            command=self.save,
        ).pack(side="right", padx=(0, 8))

        ttk.Label(
            container,
            text=f"{APP_NAME} {APP_VERSION} · вариант «Десктопный помощник»",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(18, 0))

    # ------------------------------------------------------------------ данные
    def _current_image(self) -> Path | None:
        if self._reset_image:
            return None
        if self._pending_image is not None:
            return self._pending_image
        return self.app.settings.get_character_path()

    def _update_preview(self) -> None:
        image = render_circle(self._current_image(), 180, COLOR_SURFACE)
        self._preview_photo = ImageTk.PhotoImage(image)
        self.preview_canvas.delete("all")
        self.preview_canvas.create_image(
            100, 100, anchor="center", image=self._preview_photo
        )

    def _on_opacity(self, _value=None) -> None:
        self.opacity_label.configure(text=f"{int(self.opacity_var.get())}%")

    def choose_image(self) -> None:
        path = filedialog.askopenfilename(
            parent=self,
            title="Выберите изображение персонажа",
            filetypes=[
                ("Изображения", "*.png *.jpg *.jpeg *.bmp *.gif"),
                ("Все файлы", "*.*"),
            ],
        )
        if not path:
            return
        try:
            with Image.open(path) as image:
                image.load()
        except OSError:
            messagebox.showerror(
                "Ошибка", "Не удалось открыть выбранное изображение", parent=self
            )
            return

        self._pending_image = Path(path)
        self._reset_image = False
        self._update_preview()

    def reset_image(self) -> None:
        self._pending_image = None
        self._reset_image = True
        self._update_preview()

    def reset_position(self) -> None:
        self.app.character.reset_position()
        messagebox.showinfo(
            "Положение", "Персонаж возвращён в правый нижний угол", parent=self
        )

    def test_character(self) -> None:
        self.app.character.show_bubble(
            "Привет! Так я буду сообщать о результате команды.", "info", 5000
        )

    def save(self) -> None:
        self.app.settings.set_assistant_name(self.name_var.get())
        self.app.settings.set_opacity(self.opacity_var.get() / 100)
        self.app.settings.set_always_on_top(bool(self.always_on_top_var.get()))

        if self._reset_image:
            self.app.settings.reset_character_image()
        elif self._pending_image is not None:
            try:
                self.app.settings.save_character_image(self._pending_image)
            except ValueError as error:
                messagebox.showerror("Ошибка", str(error), parent=self)
                return

        self.app.on_settings_changed()
        self.close()

    def close(self) -> None:
        self.app.settings_window = None
        self.destroy()
