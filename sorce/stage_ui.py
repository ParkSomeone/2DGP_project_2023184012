from pico2d import draw_rectangle

from stage_config import SCREEN_HEIGHT, SCREEN_WIDTH


_GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "10010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "10000", "11110", "00001", "00001", "11110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ":": ("00000", "00100", "00100", "00000", "00100", "00100", "00000"),
    "/": ("00001", "00010", "00100", "01000", "10000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "00110", "00110"),
    "%": ("11001", "11010", "00100", "01000", "10110", "00110", "00000"),
}


def draw_text(text, x, y, scale=2, color=(255, 242, 219)):
    r, g, b = color
    cursor_x = int(x)
    for character in text.upper():
        glyph = _GLYPHS.get(character)
        if glyph is None:
            cursor_x += scale * 4
            continue
        for row, bits in enumerate(glyph):
            for column, bit in enumerate(bits):
                if bit == "1":
                    left = cursor_x + column * scale
                    bottom = y + (6 - row) * scale
                    draw_rectangle(
                        left,
                        bottom,
                        left + scale,
                        bottom + scale,
                        r,
                        g,
                        b,
                        255,
                        True,
                    )
        cursor_x += scale * 6
    return cursor_x


def draw_bar(x, y, width, height, ratio, color):
    draw_rectangle(x, y, x + width, y + height, 23, 22, 38, 230, True)
    fill_width = max(0, min(width, int(width * ratio)))
    if fill_width:
        draw_rectangle(
            x,
            y,
            x + fill_width,
            y + height,
            color[0],
            color[1],
            color[2],
            255,
            True,
        )
    draw_rectangle(x, y, x + width, y + height, 218, 198, 160, 255)


def draw_centered_text(text, center_x, y, max_width, scale, color):
    fitted_scale = max(1, min(scale, max_width // max(1, len(text) * 6)))
    x = center_x - len(text) * 6 * fitted_scale // 2
    draw_text(text, x, y, fitted_scale, color)


def draw_hud(player, boss, remaining_time, events, outcome):
    scale = min(SCREEN_WIDTH / 1920, SCREEN_HEIGHT / 1080)
    font_scale = max(1, min(3, int(round(2 * scale))))
    margin_x = max(12, int(round(20 * scale)))
    margin_y = max(12, int(round(22 * scale)))
    panel_width = int(round(398 * scale))
    panel_height = int(round(82 * scale))
    panel_left = margin_x
    panel_top = SCREEN_HEIGHT - margin_y
    panel_bottom = panel_top - panel_height

    draw_rectangle(
        panel_left,
        panel_bottom,
        panel_left + panel_width,
        panel_top,
        28,
        27,
        45,
        205,
        True,
    )
    draw_text(
        "HP",
        panel_left + int(round(14 * scale)),
        SCREEN_HEIGHT - int(round(55 * scale)),
        font_scale,
        (255, 232, 210),
    )
    draw_bar(
        panel_left + int(round(52 * scale)),
        SCREEN_HEIGHT - int(round(58 * scale)),
        int(round(270 * scale)),
        max(8, int(round(18 * scale))),
        player.hp / player.max_hp,
        (203, 67, 83),
    )
    draw_text(
        f"LV {player.level}  XP {player.experience:03d}",
        panel_left + int(round(14 * scale)),
        SCREEN_HEIGHT - int(round(88 * scale)),
        font_scale,
        (238, 215, 164),
    )
    draw_text(
        f"Q {player.potions}  UPG {player.upgrade_tokens}",
        panel_left + int(round(210 * scale)),
        SCREEN_HEIGHT - int(round(88 * scale)),
        font_scale,
        (238, 215, 164),
    )

    timer = max(0, int(remaining_time))
    minutes, seconds = divmod(timer, 60)
    timer_width = int(round(216 * scale))
    timer_height = int(round(53 * scale))
    timer_left = SCREEN_WIDTH - margin_x - timer_width
    timer_bottom = SCREEN_HEIGHT - margin_y - timer_height
    draw_rectangle(
        timer_left,
        timer_bottom,
        SCREEN_WIDTH - margin_x,
        SCREEN_HEIGHT - margin_y,
        28,
        27,
        45,
        205,
        True,
    )
    draw_text(
        f"STAGE {minutes:02d}:{seconds:02d}",
        timer_left + int(round(18 * scale)),
        timer_bottom + int(round(17 * scale)),
        font_scale,
        (255, 232, 210),
    )

    controls_y = max(12, int(round(34 * scale)))
    controls_left = margin_x
    draw_text(
        "W E R AIM",
        controls_left,
        controls_y,
        font_scale,
        (230, 215, 190),
    )
    for index, key in enumerate(("w", "e", "r")):
        x = margin_x + int(round(148 * scale)) + index * int(
            round(110 * scale)
        )
        cooldown = player.cooldowns[key]
        label = "READY" if cooldown <= 0 else f"{cooldown:.1f}"
        draw_text(
            f"{key.upper()} {label}",
            x,
            controls_y,
            font_scale,
            (255, 221, 150) if cooldown <= 0 else (176, 171, 181),
        )

    if boss.alive:
        boss_bar_width = int(round(162 * scale))
        boss_x = SCREEN_WIDTH - margin_x - boss_bar_width - int(
            round(64 * scale)
        )
        boss_y = SCREEN_HEIGHT - margin_y - int(round(90 * scale))
        draw_text(
            "BOSS",
            boss_x,
            boss_y,
            font_scale,
            (255, 211, 157),
        )
        draw_bar(
            boss_x + int(round(72 * scale)),
            boss_y,
            boss_bar_width,
            max(8, int(round(14 * scale))),
            boss.hp / boss.max_hp,
            (180, 51, 91),
        )

    if player.state == "AIM":
        prompt = "AIM - CLICK FIRE / RIGHT CLICK CANCEL"
        draw_centered_text(
            prompt,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - int(round(62 * scale)),
            SCREEN_WIDTH - 2 * margin_x,
            font_scale,
            (255, 229, 164),
        )
    elif events:
        prompt = "EVENTS READY"
        draw_centered_text(
            prompt,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - int(round(62 * scale)),
            SCREEN_WIDTH - 2 * margin_x,
            font_scale,
            (235, 219, 180),
        )

    if outcome:
        message = {
            "survived": "STAGE COMPLETE",
            "player_died": "GAME OVER",
            "boss_defeated": "BOSS DEFEATED",
        }[outcome]
        box_width = min(
            int(round(560 * scale)),
            SCREEN_WIDTH - 2 * margin_x,
        )
        box_height = int(round(102 * scale))
        box_left = (SCREEN_WIDTH - box_width) // 2
        box_bottom = (SCREEN_HEIGHT - box_height) // 2
        draw_rectangle(
            box_left,
            box_bottom,
            box_left + box_width,
            box_bottom + box_height,
            28,
            27,
            45,
            225,
            True,
        )
        draw_centered_text(
            message,
            SCREEN_WIDTH // 2,
            box_bottom + int(round(55 * scale)),
            box_width - int(round(32 * scale)),
            font_scale,
            (255, 229, 164),
        )
        result_hint = "RESULT EVENT QUEUED - ESC TO EXIT"
        draw_centered_text(
            result_hint,
            SCREEN_WIDTH // 2,
            box_bottom + int(round(20 * scale)),
            box_width - int(round(32 * scale)),
            font_scale,
            (232, 215, 187),
        )
