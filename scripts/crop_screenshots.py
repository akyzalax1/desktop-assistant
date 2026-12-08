"""Обрезка скриншотов интерфейса для отчёта.

Исходные снимки сделаны на экране 1920x1080, поэтому при вставке
в документ весь рабочий стол занимает слишком много места. Скрипт
оставляет только окно приложения с небольшими полями.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "screenshots"

CROPS = {
    "01_main_window.png": (1430, 350, 1850, 920),
    "02_palette.png": (680, 365, 1465, 1025),
    "03_commands.png": (135, 185, 1445, 1035),
    "04_settings.png": (610, 85, 1460, 1045),
    "05_command_form.png": (615, 225, 1460, 770),
}


def main() -> None:
    for name, box in CROPS.items():
        source = OUT / name
        target = OUT / f"crop_{name}"
        with Image.open(source) as image:
            cropped = image.crop(box)
            cropped.save(target, optimize=True)
        print(f"{target.name}: {cropped.size}")


if __name__ == "__main__":
    main()
