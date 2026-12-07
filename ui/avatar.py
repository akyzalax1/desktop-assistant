"""Формирование изображений персонажа и иконок."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from config import (
    COLOR_BACKGROUND,
    COLOR_MUTED,
    COLOR_SURFACE,
    DEFAULT_CHARACTER_PATH,
    TRANSPARENT_COLOR,
)

_FONT_CANDIDATES = {
    False: [
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/DejaVuSans.ttf",
    ],
    True: [
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/DejaVuSans-Bold.ttf",
    ],
}


@lru_cache(maxsize=32)
def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in _FONT_CANDIDATES[bold]:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _gradient(size: int, top: tuple[int, int, int],
              bottom: tuple[int, int, int]) -> Image.Image:
    image = Image.new("RGB", (size, size), top)
    draw = ImageDraw.Draw(image)
    for y in range(size):
        ratio = y / max(1, size - 1)
        color = tuple(
            int(top[index] + (bottom[index] - top[index]) * ratio)
            for index in range(3)
        )
        draw.line([(0, y), (size, y)], fill=color)
    return image


def _circle_mask(size: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    return mask


def _cover(image: Image.Image, size: int) -> Image.Image:
    """Масштабирует изображение с заполнением квадрата и обрезкой."""
    width, height = image.size
    ratio = max(size / width, size / height)
    new_size = (max(1, int(width * ratio)), max(1, int(height * ratio)))
    resized = image.resize(new_size, Image.LANCZOS)
    left = (new_size[0] - size) // 2
    top = (new_size[1] - size) // 2
    return resized.crop((left, top, left + size, top + size))


def _fit(image: Image.Image, size: int) -> Image.Image:
    """Масштабирует изображение с сохранением пропорций."""
    image = image.copy()
    image.thumbnail((size, size), Image.LANCZOS)
    return image


def _is_default(path: Path | str | None) -> bool:
    if path is None:
        return True
    try:
        return Path(path).resolve() == DEFAULT_CHARACTER_PATH.resolve()
    except OSError:
        return False


def _character_layer(path: Path | str | None, diameter: int) -> Image.Image:
    source = Path(path) if path else DEFAULT_CHARACTER_PATH
    try:
        image = Image.open(source).convert("RGBA")
    except (OSError, ValueError):
        image = Image.open(DEFAULT_CHARACTER_PATH).convert("RGBA")

    if _is_default(source):
        fitted = _fit(image, int(diameter * 0.88))
        layer = Image.new("RGBA", (diameter, diameter), (0, 0, 0, 0))
        offset = ((diameter - fitted.width) // 2, (diameter - fitted.height) // 2)
        layer.paste(fitted, offset, fitted)
        return layer

    covered = _cover(image, diameter)
    covered.putalpha(_circle_mask(diameter))
    return covered


def _draw_circle(
    canvas: Image.Image,
    box: tuple[int, int, int, int],
    character_path: Path | str | None,
) -> None:
    left, top, right, bottom = box
    diameter = right - left
    gradient = _gradient(diameter, (108, 92, 231), (76, 201, 240))
    canvas.paste(gradient, (left, top), _circle_mask(diameter))
    character = _character_layer(character_path, diameter)
    canvas.paste(character, (left, top), character)

    draw = ImageDraw.Draw(canvas)
    draw.ellipse(box, outline=(255, 255, 255), width=5)
    draw.ellipse(
        (left + 5, top + 5, right - 5, bottom - 5),
        outline=(255, 255, 255, 90),
        width=1,
    )


def _plural_commands(count: int) -> str:
    if count % 10 == 1 and count % 100 != 11:
        word = "команда"
    elif count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        word = "команды"
    else:
        word = "команд"
    return f"{count} {word}"


def render_avatar(
    character_path: Path | str | None,
    name: str,
    command_count: int,
    width: int = 300,
    height: int = 390,
) -> Image.Image:
    """Собирает изображение окна персонажа."""
    canvas = Image.new("RGB", (width, height), TRANSPARENT_COLOR)
    diameter = 280
    left = (width - diameter) // 2
    _draw_circle(canvas, (left, 8, left + diameter, 8 + diameter), character_path)

    draw = ImageDraw.Draw(canvas)
    pill = (44, 302, width - 44, 374)
    draw.rounded_rectangle(pill, radius=26, fill="#ffffff")

    name_font = _font(20, bold=True)
    draw.text(
        (width // 2, 325), name or "Компаньон",
        font=name_font, fill="#1f2430", anchor="mm",
    )

    status = _plural_commands(command_count)
    status_font = _font(11)
    status_width = draw.textlength(status, font=status_font)
    dot_x = width // 2 - status_width / 2 - 12
    draw.ellipse((dot_x - 4, 351, dot_x + 4, 359), fill="#3ddc97")
    draw.text(
        (width // 2 + 6, 355), status,
        font=status_font, fill="#6b7280", anchor="mm",
    )
    return canvas


def render_circle(
    character_path: Path | str | None,
    size: int = 180,
    background: str = COLOR_SURFACE,
) -> Image.Image:
    """Рисует круглый портрет персонажа для предпросмотра."""
    canvas = Image.new("RGB", (size, size), background)
    diameter = size - 16
    left = (size - diameter) // 2
    _draw_circle(
        canvas, (left, 8, left + diameter, 8 + diameter), character_path
    )
    return canvas


def render_tray_icon(
    character_path: Path | str | None, size: int = 64
) -> Image.Image:
    """Создаёт иконку для системного трея."""
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    diameter = size - 4
    left = (size - diameter) // 2
    gradient = _gradient(diameter, (108, 92, 231), (76, 201, 240))
    canvas.paste(gradient, (left, 2), _circle_mask(diameter))
    character = _character_layer(character_path, diameter)
    canvas.paste(character, (left, 2), character)
    draw = ImageDraw.Draw(canvas)
    draw.ellipse((left, 2, left + diameter, 2 + diameter),
                 outline=(255, 255, 255), width=2)
    return canvas
