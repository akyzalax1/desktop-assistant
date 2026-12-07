"""Создание скриншотов интерфейса для отчёта.

Запуск: pythonw scripts/make_screenshots.py
Скриншоты сохраняются в каталог screenshots.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHOTS_DIR = ROOT / "screenshots"
SHOTS_DIR.mkdir(exist_ok=True)
os.environ["DESKTOP_ASSISTANT_DATA_DIR"] = str(SHOTS_DIR / "data")

sys.path.insert(0, str(ROOT))

from PIL import Image, ImageDraw, ImageGrab, ImageTk  # noqa: E402

from errors import ValidationError  # noqa: E402
from models.command import Command, CommandType  # noqa: E402
from ui.application import DesktopAssistantApp  # noqa: E402
from ui.command_form import CommandForm  # noqa: E402


def seed_demo_commands(app: DesktopAssistantApp) -> None:
    demo = [
        ("Папка проекта", CommandType.OPEN_FOLDER, str(ROOT),
         "Исходный код курсового проекта"),
        ("Блокнот", CommandType.OPEN_FILE,
         r"C:\Windows\System32\notepad.exe", "Быстро открыть заметки"),
    ]
    for name, command_type, target, description in demo:
        try:
            app.command_service.save(
                Command(
                    name=name,
                    command_type=command_type,
                    target=target,
                    description=description,
                )
            )
        except ValidationError:
            pass


def create_backdrop(app: DesktopAssistantApp):
    """Создаёт нейтральный фон вместо рабочего стола пользователя."""
    import tkinter as tk

    width = app.root.winfo_screenwidth()
    height = app.root.winfo_screenheight()

    image = Image.new("RGB", (width, height), "#10131f")
    draw = ImageDraw.Draw(image)
    top = (20, 24, 44)
    bottom = (11, 14, 24)
    for y in range(height):
        ratio = y / max(1, height - 1)
        color = tuple(
            int(top[index] + (bottom[index] - top[index]) * ratio)
            for index in range(3)
        )
        draw.line([(0, y), (width, y)], fill=color)

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    overlay_draw.ellipse(
        (width - 720, -260, width + 180, 620), fill=(124, 92, 255, 46)
    )
    overlay_draw.ellipse(
        (-320, height - 520, 520, height + 260), fill=(76, 201, 240, 32)
    )
    image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")

    window = tk.Toplevel(app.root)
    window.overrideredirect(True)
    window.geometry(f"{width}x{height}+0+0")
    window.configure(bg="#10131f")
    canvas = tk.Canvas(window, width=width, height=height, highlightthickness=0)
    canvas.pack()
    photo = ImageTk.PhotoImage(image)
    canvas.create_image(0, 0, anchor="nw", image=photo)
    window._backdrop_photo = photo  # type: ignore[attr-defined]
    window.lower()
    return window


def main() -> None:
    app = DesktopAssistantApp()
    seed_demo_commands(app)
    app.character.refresh()
    backdrop = create_backdrop(app)
    app.character.show()

    def grab(name: str) -> None:
        app.root.update()
        image = ImageGrab.grab()
        image.save(SHOTS_DIR / f"{name}.png")
        print(f"Скриншот: {name}.png")

    def step_main() -> None:
        app.character.show_bubble(
            "Привет! Я Компаньон. Нажми на меня, чтобы выполнить команду.",
            "info",
            0,
        )
        app.root.after(900, after_main)

    def after_main() -> None:
        grab("01_main_window")
        if app.character._bubble is not None:
            app.character._bubble.close()
        app.open_palette()
        app.root.after(900, after_palette)

    def after_palette() -> None:
        grab("02_palette")
        if app.palette_window is not None:
            app.palette_window.close()
        app.open_commands()
        app.root.after(900, after_commands)

    def after_commands() -> None:
        grab("03_commands")
        if app.commands_window is not None:
            app.commands_window.close()
        app.open_settings()
        app.root.after(900, after_settings)

    def after_settings() -> None:
        grab("04_settings")
        if app.settings_window is not None:
            app.settings_window.close()
        form = CommandForm(app)
        form.name_var.set("Открыть проект")
        form.type_var.set("Открыть папку")
        form._on_type_change()
        form.target_var.set(str(ROOT))
        form.description_text.insert("1.0", "Папка с исходным кодом приложения")
        app.root.after(900, lambda: after_form(form))

    def after_form(form: CommandForm) -> None:
        grab("05_command_form")
        form.close()
        app.root.after(300, finish)

    def finish() -> None:
        app.tray.stop()
        app.root.destroy()

    app.root.after(800, step_main)
    app.root.mainloop()


if __name__ == "__main__":
    main()
