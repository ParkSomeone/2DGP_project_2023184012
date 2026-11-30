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
    get_canvas_height,
    get_canvas_width,
    get_events,
    update_canvas,
)

from stage_config import SCREEN_HEIGHT, SCREEN_WIDTH
from stage_ui import draw_text


def _canvas_size():
    try:
        return get_canvas_width(), get_canvas_height()
    except NameError:
        # pico2d initializes its canvas dimensions in open_canvas().
        return SCREEN_WIDTH, SCREEN_HEIGHT


def _node_position(node, first_level, width, height):
    level, lane = node
    return (
        round(width * (0.19 + lane * 0.17)),
        round(height * (0.18 + (level - first_level) * 0.145)),
    )


def _next_position(lane):
    return _node_position(
        (game_progress.current_stage, lane),
        game_progress.visible_levels().start,
        *_canvas_size(),
    )


def _node_radius(width, height):
    return max(1, round(min(width, height) * 0.033))


def available_lanes():
    return game_progress.available_lanes()


def init():
    pass


def handle_events():
    width, height = _canvas_size()
    radius = _node_radius(width, height)
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        if event.type != SDL_MOUSEBUTTONDOWN or event.button != SDL_BUTTON_LEFT:
            continue

        mouse_x, mouse_y = event.x, height - event.y
        for lane in available_lanes():
            node_x, node_y = _next_position(lane)
            if (node_x - mouse_x) ** 2 + (node_y - mouse_y) ** 2 <= radius ** 2:
                if game_progress.choose_next_lane(lane):
                    import play_mode

                    game_framework.change_mode(play_mode)
                return


def update():
    pass


def render():
    width, height = _canvas_size()
    font_scale = max(1, min(3, round(min(width / 1920, height / 1080) * 2)))
    radius = _node_radius(width, height)
    levels = game_progress.visible_levels()
    positions = {
        node: _node_position(node, levels.start, width, height)
        for node in game_progress.stage_paths if node[0] in levels
    }
    cleared = set(game_progress.cleared_lanes.items())
    available = {(game_progress.current_stage, lane) for lane in available_lanes()}
    last_cleared = game_progress.last_cleared_stage
    current_node = (last_cleared, game_progress.cleared_lanes.get(last_cleared))

    clear_canvas()
    draw_rectangle(0, 0, width, height, 20, 22, 38, 255, True)
    if last_cleared is not None:
        draw_text(
            f"STAGE {last_cleared:02d} COMPLETE",
            round(width * 0.36), round(height * 0.9), font_scale, (255, 229, 164),
        )
        draw_text(
            f"CHOOSE NEXT STAGE {game_progress.current_stage:02d}",
            round(width * 0.36), round(height * 0.84), font_scale, (238, 215, 164),
        )

    for level in levels:
        draw_text(
            f"LV {level:02d}",
            round(width * 0.035),
            _node_position((level, 0), levels.start, width, height)[1] - 4 * font_scale,
            font_scale, (150, 149, 158),
        )

    active_edges = []
    for node, position in positions.items():
        for downstream in game_progress.stage_paths[node]:
            if downstream not in positions:
                continue
            edge = (*position, *positions[downstream])
            if node in cleared and downstream in cleared:
                active_edges.append((edge, (111, 178, 145)))
            elif node == current_node and downstream in available:
                active_edges.append((edge, (226, 179, 95)))
            else:
                draw_line(*edge, 81, 80, 99, 255)

    for edge, color in active_edges:
        draw_line(*edge, *color, 255)

    for node, (x, y) in positions.items():
        label = str(node[1] + 1)
        if node in game_progress.boss_nodes:
            color, label = (206, 107, 119), "B"
        elif node in cleared:
            color = (111, 178, 145)
            if node[0] == 1:
                label = "ROOT"
        elif node in available:
            color = (226, 179, 95)
        else:
            color = (110, 108, 131)

        draw_circle(x, y, radius, *color, 255)
        draw_circle(x, y, max(1, round(radius * 0.78)), 36, 34, 52, 255)
        draw_text(
            label, x - (3 * len(label) * font_scale), y - 4 * font_scale,
            font_scale, color,
        )

    if game_progress.boss_nodes.intersection(positions):
        draw_text(
            "B: BOSS STAGE UNAVAILABLE", round(width * 0.36), round(height * 0.07),
            font_scale, (206, 107, 119),
        )
    update_canvas()


def pause():
    pass


def resume():
    pass


def finish():
    pass
