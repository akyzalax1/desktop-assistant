"""Построение рисунков и диаграмм для отчёта.

Запуск: python scripts/make_diagrams.py

Скрипт создаёт:
- architecture.png — схема архитектуры приложения;
- mockup.png — макет интерфейса;
- class.png, activity.png — UML-диаграммы (если доступен PlantUML).

Результаты сохраняются в каталог screenshots.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)

TOOLS = ROOT / "scripts" / "tools"
PLANTUML_JAR = TOOLS / "plantuml.jar"
GRAPHVIZ_BIN = TOOLS / "graphviz" / "Graphviz-12.2.1-win64" / "bin"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

INK = "#1f2433"
MUTED = "#4a5266"
ACCENT = "#4f3fc4"
BLUE = "#dbe7ff"
YELLOW = "#ffedc2"
GREEN = "#d9f2e3"
GRAY = "#e7eaf1"
BORDER = "#9aa4b8"


def make_architecture() -> None:
    figure, ax = plt.subplots(figsize=(7.8, 5.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    figure.patch.set_facecolor("white")

    left, right = 2, 72

    def layer(y, title, items, color):
        ax.add_patch(
            FancyBboxPatch(
                (left, y - 7), right - left, 14,
                boxstyle="round,pad=0.4,rounding_size=1.2",
                facecolor=color, edgecolor=BORDER, linewidth=1.2,
            )
        )
        ax.text(left + 3, y + 3.6, title, fontsize=13,
                fontweight="bold", color=INK)
        ax.text(left + 2, y - 3.4, items, fontsize=10.4, color=MUTED,
                va="center")

    ax.text(37, 95, "Пользователь", ha="center", fontsize=13,
            fontweight="bold", color=INK)
    layer(80, "Слой интерфейса",
          "CharacterWindow · PaletteWindow\n"
          "CommandsWindow · SettingsWindow · TrayController",
          BLUE)
    layer(60, "Слой сервисов",
          "CommandService · SettingsService\nCommandExecutor", GREEN)
    layer(40, "Слой репозиториев",
          "CommandRepository · SettingsRepository\nRunRepository", YELLOW)
    layer(20, "Хранение данных", "SQLite · файл assistant.db", GRAY)

    ax.add_patch(
        FancyBboxPatch(
            (75, 40), 23, 36,
            boxstyle="round,pad=0.3,rounding_size=1",
            facecolor="#ece1ff", edgecolor="#a48ad6",
        )
    )
    ax.text(86.5, 64, "Windows API\nи файловая\nсистема", ha="center",
            va="center", fontsize=11, color=INK)
    ax.text(86.5, 47, "SystemGateway", ha="center", va="center",
            fontsize=10.5, color=INK)

    for start, end in [
        ((37, 92), (37, 87.2)),
        ((37, 73), (37, 67.2)),
        ((37, 53), (37, 47.2)),
        ((37, 33), (37, 27.2)),
        ((right, 60), (75, 60)),
    ]:
        ax.add_patch(
            FancyArrowPatch(
                start, end, arrowstyle="-|>", mutation_scale=14,
                linewidth=1.6, color=ACCENT,
            )
        )

    figure.savefig(OUT / "architecture.png", dpi=300, bbox_inches="tight")
    plt.close(figure)


def make_mockup() -> None:
    from PIL import Image, ImageDraw, ImageFont

    width, height = 1300, 820
    image = Image.new("RGB", (width, height), "#10131f")
    draw = ImageDraw.Draw(image)

    top = (24, 29, 52)
    bottom = (11, 14, 24)
    for y in range(height):
        ratio = y / (height - 1)
        color = tuple(
            int(top[i] + (bottom[i] - top[i]) * ratio) for i in range(3)
        )
        draw.line([(0, y), (width, y)], fill=color)

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse((width - 620, -220, width + 160, 560),
               fill=(124, 92, 255, 42))
    od.ellipse((-260, height - 460, 520, height + 220),
               fill=(76, 201, 240, 30))
    image = Image.alpha_composite(
        image.convert("RGBA"), overlay
    ).convert("RGB")
    draw = ImageDraw.Draw(image)

    def font(size, bold=False):
        candidates = (
            ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
            if bold else
            ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
        )
        for candidate in candidates:
            try:
                return ImageFont.truetype(candidate, size)
            except OSError:
                continue
        return ImageFont.load_default()

    # Окно команд (макет).
    wx, wy, ww, wh = 60, 60, 640, 600
    draw.rounded_rectangle((wx, wy, wx + ww, wy + wh), radius=18,
                           fill=(34, 39, 53), outline=(60, 68, 92), width=2)
    draw.rounded_rectangle((wx, wy, wx + ww, wy + 52), radius=18,
                           fill=(43, 49, 67))
    draw.rectangle((wx, wy + 32, wx + ww, wy + 52), fill=(43, 49, 67))
    draw.text((wx + 22, wy + 15), "Команды — Компаньон",
              font=font(18, True), fill=(244, 246, 255))
    draw.text((wx + ww - 38, wy + 11), "×", font=font(24),
              fill=(167, 175, 196))

    draw.text((wx + 24, wy + 82), "Что сделать?", font=font(28, True),
              fill=(244, 246, 255))
    draw.text((wx + 24, wy + 122),
              "Выберите команду или найдите её по названию",
              font=font(16), fill=(176, 184, 204))
    draw.rounded_rectangle((wx + 24, wy + 164, wx + ww - 24, wy + 210),
                           radius=8, fill=(34, 39, 53),
                           outline=(53, 60, 82))
    draw.text((wx + 38, wy + 178), "Поиск", font=font(15),
              fill=(132, 140, 160))

    rows = ["Документы", "Рабочий стол", "Блокнот", "Папка проекта",
            "Завершить работу"]
    for index, row in enumerate(rows):
        ry = wy + 234 + index * 54
        if index == 0:
            draw.rounded_rectangle((wx + 24, ry, wx + ww - 24, ry + 46),
                                   radius=6, fill=(124, 92, 255))
        draw.text((wx + 36, ry + 12), row, font=font(17),
                  fill=(255, 255, 255) if index == 0 else (228, 232, 242))
        types = ["Открыть папку", "Открыть папку", "Открыть файл",
                 "Открыть папку", "Выключить компьютер"]
        draw.text((wx + 330, ry + 13), types[index],
                  font=font(15),
                  fill=(255, 255, 255) if index == 0 else (178, 186, 206))

    draw.rounded_rectangle(
        (wx + ww - 190, wy + wh - 62, wx + ww - 24, wy + wh - 20),
        radius=8, fill=(124, 92, 255),
    )
    draw.text((wx + ww - 168, wy + wh - 52), "Выполнить",
              font=font(15, True), fill=(255, 255, 255))

    # Персонаж.
    sys.path.insert(0, str(ROOT))
    from ui.avatar import render_avatar

    avatar = render_avatar(None, "Компаньон", 5, 300, 390)
    avatar = avatar.convert("RGBA")
    pixels = avatar.load()
    for py in range(avatar.height):
        for px in range(avatar.width):
            if pixels[px, py][:3] == (0, 255, 1):
                pixels[px, py] = (0, 0, 0, 0)
    image.paste(avatar, (width - 350, 240), avatar)

    # Речевое облако.
    bubble = (width - 700, 105, width - 320, 200)
    draw.rounded_rectangle(bubble, radius=16, fill=(255, 255, 255))
    draw.polygon(
        [(width - 430, 200), (width - 385, 232), (width - 395, 196)],
        fill=(255, 255, 255),
    )
    draw.text((bubble[0] + 22, bubble[1] + 22), "Чем помочь?",
              font=font(22, True), fill=(31, 36, 48))
    draw.text((bubble[0] + 22, bubble[1] + 58),
              "Выберите команду или создайте новую",
              font=font(14), fill=(107, 114, 128))

    # Подписи.
    labels = [
        ((wx + 18, wy + wh + 24), "1 — окно команд"),
        ((width - 350, 680), "2 — персонаж"),
        ((width - 330, 50), "3 — подсказка"),
    ]
    for (lx, ly), text in labels:
        draw.ellipse((lx - 5, ly + 1, lx + 25, ly + 31), fill=(124, 92, 255))
        draw.text((lx + 10, ly + 16), text[0], font=font(14, True),
                  fill=(255, 255, 255), anchor="mm")
        draw.text((lx + 34, ly + 16), text[3:], font=font(14),
                  fill=(205, 211, 226), anchor="lm")

    image.save(OUT / "mockup.png")


def render_plantuml() -> None:
    """Рендерит UML-диаграммы, если рядом лежит PlantUML."""
    if not PLANTUML_JAR.exists():
        print("PlantUML не найден, UML-диаграммы пропущены")
        return

    java = shutil.which("java")
    if not java:
        print("Java не найдена, UML-диаграммы пропущены")
        return

    env = dict(os.environ)
    if GRAPHVIZ_BIN.exists():
        env["PATH"] = str(GRAPHVIZ_BIN) + os.pathsep + env.get("PATH", "")
        env["GRAPHVIZ_DOT"] = str(GRAPHVIZ_BIN / "dot.exe")

    sources = sorted((ROOT / "scripts" / "diagrams").glob("*.puml"))
    subprocess.run(
        [
            java,
            "-Dfile.encoding=UTF-8",
            "-jar",
            str(PLANTUML_JAR),
            "-charset",
            "UTF-8",
            "-tpng",
            "-o",
            str(OUT),
            *[str(path) for path in sources],
        ],
        check=True,
        env=env,
    )


def main() -> None:
    make_architecture()
    make_mockup()
    render_plantuml()
    print("Диаграммы сохранены в", OUT)


if __name__ == "__main__":
    main()
