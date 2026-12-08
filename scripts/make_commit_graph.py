"""Построение изображения с графом коммитов Git.

Запуск: python scripts/make_commit_graph.py
Результат: screenshots/git_graph.png
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "screenshots" / "git_graph.png"

BACKGROUND = (17, 20, 30)
PANEL = (24, 29, 42)
BORDER = (52, 60, 82)
TEXT = (226, 231, 243)
MUTED = (150, 159, 180)
ACCENT = (124, 92, 255)
GREEN = (61, 220, 151)


def _font(size: int) -> ImageFont.FreeTypeFont:
    candidates = (
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/consolab.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    )
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def main() -> None:
    result = subprocess.run(
        [
            "git",
            "log",
            "--graph",
            "--oneline",
            "--decorate",
            "--all",
            "--color=never",
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    lines = [line.rstrip() for line in result.stdout.splitlines() if line.strip()]
    if not lines:
        raise SystemExit("В репозитории нет коммитов")

    font = _font(22)
    small = _font(17)
    line_height = 38
    padding = 34
    header = 104
    width = 1120
    height = header + padding * 2 + line_height * len(lines) + 18

    image = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (18, 18, width - 18, height - 18),
        radius=18,
        fill=PANEL,
        outline=BORDER,
        width=2,
    )
    for index, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        draw.ellipse(
            (42 + index * 26, 42, 54 + index * 26, 54),
            fill=color,
        )

    draw.text(
        (130, 36),
        "desktop-assistant — история коммитов",
        font=font,
        fill=TEXT,
    )
    draw.text(
        (130, 68),
        "git log --graph --oneline --decorate --all",
        font=small,
        fill=MUTED,
    )

    y = header + padding
    for line in lines:
        graph, _, message = line.partition(" ")
        graph = graph or "*"
        message = message.strip()
        graph_width = draw.textlength(graph + " ", font=font)

        draw.text((padding, y), graph, font=font, fill=ACCENT)
        x = padding + graph_width

        if message.startswith("(") and ")" in message:
            end = message.index(")") + 1
            tag = message[:end]
            draw.text((x, y), tag, font=font, fill=GREEN)
            x += draw.textlength(tag + " ", font=font)
            message = message[end:].strip()

        draw.text((x, y), message, font=font, fill=TEXT)
        y += line_height

    OUT.parent.mkdir(exist_ok=True)
    image.save(OUT)
    print(f"Сохранено: {OUT} ({len(lines)} коммитов)")


if __name__ == "__main__":
    main()
