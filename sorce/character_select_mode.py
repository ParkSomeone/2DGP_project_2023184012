import game_framework
import game_progress
import play_mode
from menu_ui import draw_character_select, hit_character_card
from pico2d import (
    SDL_BUTTON_LEFT,
    SDL_MOUSEBUTTONDOWN,
    SDL_QUIT,
    clear_canvas,
    get_events,
    update_canvas,
)
from stage_config import SCREEN_HEIGHT


_selection_confirmed = False


def init():
    global _selection_confirmed
    _selection_confirmed = False


def handle_events():
    global _selection_confirmed
    if _selection_confirmed:
        return

    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        if event.type != SDL_MOUSEBUTTONDOWN or event.button != SDL_BUTTON_LEFT:
            continue

        character_type = hit_character_card(
            event.x,
            SCREEN_HEIGHT - event.y,
        )
        if character_type is None:
            continue

        game_progress.select_character(character_type)
        _selection_confirmed = True
        game_framework.change_mode(play_mode)
        return


def update():
    pass


def render():
    clear_canvas()
    draw_character_select()
    update_canvas()


def finish():
    pass


def pause():
    pass


def resume():
    pass
