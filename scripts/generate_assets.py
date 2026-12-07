"""Генерация изображения персонажа по умолчанию.

Скрипт создаёт assets/character_base.png — мультяшного робота
с прозрачным фоном. Запуск: python scripts/generate_assets.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

SCALE = 4
SIZE = 280

OUTLINE = "#2b2d42"
BODY = "#f5f7ff"
SCREEN = "#1b2030"
EYE = "#4cc9f0"
ACCENT = "#7c5cff"
DANGER = "#ff6b6b"
CHEEK = "#ffb3c6"


def _box(*values: float) -> tuple[float, ...]:
    return tuple(value * SCALE for value in values)


def draw_character() -> Image.Image:
    image = Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    line = 10 * SCALE

    # Антенна.
    draw.line(_box(140, 46, 140, 22), fill=OUTLINE, width=6 * SCALE)
    draw.ellipse(_box(130, 8, 150, 28), fill=DANGER, outline=OUTLINE, width=4 * SCALE)

    # Уши.
    draw.rounded_rectangle(
        _box(36, 96, 58, 142), radius=10 * SCALE,
        fill=ACCENT, outline=OUTLINE, width=4 * SCALE,
    )
    draw.rounded_rectangle(
        _box(222, 96, 244, 142), radius=10 * SCALE,
        fill=ACCENT, outline=OUTLINE, width=4 * SCALE,
    )

    # Руки.
    draw.rounded_rectangle(
        _box(54, 184, 82, 246), radius=14 * SCALE,
        fill=BODY, outline=OUTLINE, width=4 * SCALE,
    )
    draw.rounded_rectangle(
        _box(198, 184, 226, 246), radius=14 * SCALE,
        fill=BODY, outline=OUTLINE, width=4 * SCALE,
    )

    # Тело.
    draw.rounded_rectangle(
        _box(80, 160, 200, 256), radius=30 * SCALE,
        fill=BODY, outline=OUTLINE, width=line,
    )

    # Голова.
    draw.rounded_rectangle(
        _box(54, 44, 226, 180), radius=46 * SCALE,
        fill=BODY, outline=OUTLINE, width=line,
    )

    # Экран лица.
    draw.rounded_rectangle(
        _box(78, 70, 202, 158), radius=28 * SCALE,
        fill=SCREEN, outline=OUTLINE, width=3 * SCALE,
    )

    # Глаза.
    for left in (103, 149):
        draw.ellipse(
            _box(left, 98, left + 28, 126), fill=EYE
        )
        draw.ellipse(
            _box(left + 7, 104, left + 13, 110), fill="#ffffff"
        )

    # Улыбка.
    draw.arc(
        _box(118, 112, 162, 150), start=20, end=160,
        fill=EYE, width=6 * SCALE,
    )

    # Щёки.
    draw.ellipse(_box(84, 124, 98, 136), fill=CHEEK)
    draw.ellipse(_box(182, 124, 196, 136), fill=CHEEK)

    # Живот.
    draw.ellipse(
        _box(127, 190, 153, 216), fill=ACCENT, outline=OUTLINE, width=3 * SCALE
    )

    # Ноги.
    draw.rounded_rectangle(
        _box(94, 246, 132, 268), radius=8 * SCALE,
        fill=BODY, outline=OUTLINE, width=4 * SCALE,
    )
    draw.rounded_rectangle(
        _box(148, 246, 186, 268), radius=8 * SCALE,
        fill=BODY, outline=OUTLINE, width=4 * SCALE,
    )

    return image.resize((SIZE, SIZE), Image.LANCZOS)


def main() -> None:
    target = Path(__file__).resolve().parent.parent / "assets" / "character_base.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    draw_character().save(target)
    print(f"Сохранено: {target}")


if __name__ == "__main__":
    main()
