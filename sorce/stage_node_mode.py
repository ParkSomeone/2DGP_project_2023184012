import game_framework
import game_progress
from pico2d import (
    SDL_BUTTON_LEFT,
    SDL_MOUSEBUTTONDOWN,
    SDL_QUIT,
    clear_canvas,
    draw_circle,
    draw_line,
    draw_rectangle,
    get_events,
    update_canvas,
)

from stage_config import SCREEN_HEIGHT, SCREEN_WIDTH
from stage_ui import draw_text


_LANE_COUNT = 5


def _lane_x(lane):
    return int(round(SCREEN_WIDTH * (0.14 + lane * 0.18)))


def _root_position():
    return _lane_x(game_progress.current_lane), int(round(SCREEN_HEIGHT * 0.30))


def _next_position(lane):
    return _lane_x(lane), int(round(SCREEN_HEIGHT * 0.66))


def available_lanes():
    return tuple(
        lane
        for lane in range(_LANE_COUNT)
        if abs(lane - game_progress.current_lane) <= 1
    )


def init():
    pass


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        if event.type != SDL_MOUSEBUTTONDOWN or event.button != SDL_BUTTON_LEFT:
            continue

        mouse_x = float(event.x)
        mouse_y = float(SCREEN_HEIGHT - event.y)
        for lane in available_lanes():
            node_x, node_y = _next_position(lane)
            radius = max(24, int(round(min(SCREEN_WIDTH, SCREEN_HEIGHT) * 0.035)))
            if (
                (node_x - mouse_x) ** 2 + (node_y - mouse_y) ** 2
                <= radius ** 2
            ):
                if game_progress.choose_next_lane(lane):
                    import play_mode

                    game_framework.change_mode(play_mode)
                return


def update():
    pass


def render():
    clear_canvas()
    scale = min(SCREEN_WIDTH / 1920, SCREEN_HEIGHT / 1080)
    font_scale = max(1, min(3, int(round(2 * scale))))

    draw_rectangle(
        0,
        0,
        SCREEN_WIDTH,
        SCREEN_HEIGHT,
        20,
        22,
        38,
        255,
        True,
    )

    cleared_stage = game_progress.last_cleared_stage
    if cleared_stage is None:
        cleared_stage = max(1, game_progress.current_stage - 1)
    heading = f"STAGE {cleared_stage:02d} COMPLETE"
    draw_text(
        heading,
        int(round(SCREEN_WIDTH * 0.36)),
        int(round(SCREEN_HEIGHT * 0.88)),
        font_scale,
        (255, 229, 164),
    )
    draw_text(
        f"CHOOSE NEXT STAGE {game_progress.current_stage:02d}",
        int(round(SCREEN_WIDTH * 0.36)),
        int(round(SCREEN_HEIGHT * 0.81)),
        font_scale,
        (238, 215, 164),
    )

    root_x, root_y = _root_position()
    for lane in available_lanes():
        node_x, node_y = _next_position(lane)
        draw_line(
            root_x,
            root_y,
            node_x,
            node_y,
            160,
            150,
            125,
            220,
        )

    radius = max(24, int(round(min(SCREEN_WIDTH, SCREEN_HEIGHT) * 0.035)))
    for lane in range(_LANE_COUNT):
        node_x, node_y = _next_position(lane)
        available = lane in available_lanes()
        color = (226, 179, 95) if available else (85, 84, 95)
        draw_circle(node_x, node_y, radius, *color, 255)
        draw_circle(node_x, node_y, max(5, radius - 7), 36, 34, 52, 255)
        draw_text(
            str(lane + 1),
            node_x - int(round(3 * font_scale)),
            node_y - int(round(4 * font_scale)),
            font_scale,
            (255, 239, 205) if available else (150, 149, 158),
        )

    draw_circle(root_x, root_y, radius, 111, 178, 145, 255)
    draw_circle(root_x, root_y, max(5, radius - 7), 36, 34, 52, 255)
    draw_text(
        "ROOT",
        root_x - int(round(15 * font_scale)),
        root_y - int(round(4 * font_scale)),
        font_scale,
        (236, 255, 222),
    )
    draw_text(
        "CLICK A CONNECTED NODE",
        int(round(SCREEN_WIDTH * 0.40)),
        int(round(SCREEN_HEIGHT * 0.12)),
        font_scale,
        (220, 212, 194),
    )
    update_canvas()


def pause():
    pass


def resume():
    pass


def finish():
    pass
