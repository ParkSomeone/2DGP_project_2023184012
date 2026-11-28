from typing import Dict, Optional, Tuple

from pico2d import draw_circle, draw_line, draw_rectangle

from game_progress import CharacterType
from stage_config import SCREEN_HEIGHT, SCREEN_WIDTH
from stage_ui import draw_text


_BACKGROUND = (16, 21, 37)
_PANEL = (31, 39, 61)
_TEXT = (244, 232, 205)
_GOLD = (218, 174, 93)
_TEAL = (91, 190, 185)
_DISABLED = (91, 94, 103)

_TITLE_BUTTONS = (
    ("start", 0.49),
    ("settings", 0.37),
    ("exit", 0.25),
)
_CARD_CENTERS = (0.32, 0.68)
_CARD_WIDTH = 0.32
_CARD_HEIGHT = 0.54


def _rect(center_x, center_y, width, height):
    return (
        center_x - width / 2,
        center_y - height / 2,
        center_x + width / 2,
        center_y + height / 2,
    )


def _contains(bounds, x, y):
    left, bottom, right, top = bounds
    return left <= x <= right and bottom <= y <= top


def _line(x1, y1, x2, y2, color, alpha=255):
    draw_line(
        round(x1),
        round(y1),
        round(x2),
        round(y2),
        *color,
        alpha,
    )


def _circle(x, y, radius, color, alpha=255):
    draw_circle(round(x), round(y), max(1, round(radius)), *color, alpha)


def title_button_bounds() -> Dict[str, Tuple[float, float, float, float]]:
    width = SCREEN_WIDTH * 0.28
    height = SCREEN_HEIGHT * 0.075
    return {
        key: _rect(SCREEN_WIDTH * 0.5, SCREEN_HEIGHT * y, width, height)
        for key, y in _TITLE_BUTTONS
    }


def character_card_bounds() -> Dict[CharacterType, Tuple[float, float, float, float]]:
    width = SCREEN_WIDTH * _CARD_WIDTH
    height = SCREEN_HEIGHT * _CARD_HEIGHT
    return {
        "melee": _rect(
            SCREEN_WIDTH * _CARD_CENTERS[0],
            SCREEN_HEIGHT * 0.47,
            width,
            height,
        ),
        "ranged": _rect(
            SCREEN_WIDTH * _CARD_CENTERS[1],
            SCREEN_HEIGHT * 0.47,
            width,
            height,
        ),
    }


def hit_title_button(x, y) -> Optional[str]:
    for key, bounds in title_button_bounds().items():
        if _contains(bounds, x, y):
            if key == "settings":
                return None
            return key
    return None


def hit_character_card(x, y) -> Optional[CharacterType]:
    for character_type, bounds in character_card_bounds().items():
        if _contains(bounds, x, y):
            return character_type
    return None


def _centered_text(text, center_x, y, scale, color):
    draw_text(
        text,
        center_x - len(text) * scale * 3,
        y,
        scale,
        color,
    )


def draw_background():
    draw_rectangle(
        0,
        0,
        SCREEN_WIDTH,
        SCREEN_HEIGHT,
        *_BACKGROUND,
        255,
        True,
    )
    horizon = SCREEN_HEIGHT * 0.68
    for index in range(8):
        y = horizon - index * SCREEN_HEIGHT * 0.045
        _line(0, y, SCREEN_WIDTH, y, (34, 45, 67), 170)
    _line(
        SCREEN_WIDTH * 0.08,
        horizon,
        SCREEN_WIDTH * 0.5,
        SCREEN_HEIGHT * 0.12,
        (66, 76, 93),
        210,
    )
    _line(
        SCREEN_WIDTH * 0.92,
        horizon,
        SCREEN_WIDTH * 0.5,
        SCREEN_HEIGHT * 0.12,
        (66, 76, 93),
        210,
    )


def draw_loading():
    draw_background()
    _centered_text(
        "LOADING",
        SCREEN_WIDTH * 0.5,
        SCREEN_HEIGHT * 0.51,
        6,
        _TEXT,
    )
    _centered_text(
        "PREPARING YOUR ADVENTURE",
        SCREEN_WIDTH * 0.5,
        SCREEN_HEIGHT * 0.44,
        2,
        _GOLD,
    )


def draw_title():
    draw_background()
    _centered_text(
        "ENDLESS CHASE",
        SCREEN_WIDTH * 0.5,
        SCREEN_HEIGHT * 0.74,
        7,
        _TEXT,
    )
    _centered_text(
        "SURVIVE THE NIGHT",
        SCREEN_WIDTH * 0.5,
        SCREEN_HEIGHT * 0.67,
        2,
        _TEAL,
    )

    labels = {
        "start": ("START GAME", True),
        "settings": ("SETTINGS - UNAVAILABLE", False),
        "exit": ("EXIT", True),
    }
    for key, bounds in title_button_bounds().items():
        label, enabled = labels[key]
        color = _GOLD if enabled else _DISABLED
        draw_rectangle(*bounds, *_PANEL, 240, True)
        draw_rectangle(*bounds, *color, 255)
        _centered_text(
            label,
            SCREEN_WIDTH * 0.5,
            bounds[1] + (bounds[3] - bounds[1]) * 0.36,
            3,
            color,
        )


def _draw_melee_icon(center_x, center_y, scale):
    _circle(center_x, center_y + scale * 28, scale * 17, _GOLD)
    draw_rectangle(
        center_x - scale * 16,
        center_y - scale * 30,
        center_x + scale * 16,
        center_y + scale * 10,
        127,
        91,
        66,
        255,
        True,
    )
    _line(
        center_x + scale * 12,
        center_y - scale * 4,
        center_x + scale * 52,
        center_y + scale * 48,
        (238, 222, 185),
    )
    _line(
        center_x + scale * 4,
        center_y + scale * 4,
        center_x + scale * 24,
        center_y - scale * 12,
        _GOLD,
    )


def _draw_ranged_icon(center_x, center_y, scale):
    _circle(center_x, center_y + scale * 28, scale * 17, _TEAL)
    _line(
        center_x,
        center_y + scale * 10,
        center_x,
        center_y - scale * 34,
        (73, 136, 133),
    )
    _line(
        center_x,
        center_y - scale * 2,
        center_x - scale * 24,
        center_y - scale * 30,
        (73, 136, 133),
    )
    _line(
        center_x,
        center_y - scale * 2,
        center_x + scale * 24,
        center_y - scale * 30,
        (73, 136, 133),
    )
    _line(
        center_x + scale * 36,
        center_y - scale * 30,
        center_x + scale * 36,
        center_y + scale * 36,
        _TEAL,
    )
    _line(
        center_x + scale * 36,
        center_y - scale * 30,
        center_x + scale * 52,
        center_y,
        _TEAL,
    )
    _line(
        center_x + scale * 52,
        center_y,
        center_x + scale * 36,
        center_y + scale * 36,
        _TEAL,
    )


def draw_character_select():
    draw_background()
    _centered_text(
        "CHOOSE YOUR FIGHTER",
        SCREEN_WIDTH * 0.5,
        SCREEN_HEIGHT * 0.82,
        5,
        _TEXT,
    )

    icons = {
        "melee": (_GOLD, "MELEE", "CLOSE-RANGE FIGHTER", _draw_melee_icon),
        "ranged": (_TEAL, "RANGED", "DISTANCE FIGHTER", _draw_ranged_icon),
    }
    for character_type, bounds in character_card_bounds().items():
        color, title, description, draw_icon = icons[character_type]
        draw_rectangle(*bounds, *_PANEL, 245, True)
        draw_rectangle(*bounds, *color, 255)
        center_x = (bounds[0] + bounds[2]) / 2
        center_y = (bounds[1] + bounds[3]) / 2
        draw_icon(center_x, center_y + SCREEN_HEIGHT * 0.055, SCREEN_HEIGHT / 1080)
        _centered_text(
            title,
            center_x,
            bounds[1] + SCREEN_HEIGHT * 0.085,
            4,
            color,
        )
        _centered_text(
            description,
            center_x,
            bounds[1] + SCREEN_HEIGHT * 0.045,
            2,
            _TEXT,
        )
        _centered_text(
            "CLICK TO SELECT",
            center_x,
            bounds[1] + SCREEN_HEIGHT * 0.015,
            2,
            color,
        )
