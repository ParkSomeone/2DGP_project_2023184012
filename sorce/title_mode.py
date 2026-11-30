import character_select_mode
import game_framework
import game_progress
from menu_ui import draw_title, hit_title_button
from pico2d import (
    SDL_BUTTON_LEFT,
    SDL_MOUSEBUTTONDOWN,
    SDL_QUIT,
    clear_canvas,
    get_events,
    update_canvas,
)
from stage_config import SCREEN_HEIGHT


def init():
    pass


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        if event.type != SDL_MOUSEBUTTONDOWN or event.button != SDL_BUTTON_LEFT:
            continue

        button = hit_title_button(
            event.x,
            SCREEN_HEIGHT - event.y,
        )
        if button == "start":
            game_progress.start_new_game()
            game_framework.change_mode(character_select_mode)
            return
        if button == "exit":
            game_framework.quit()
            return


def update():
    pass


def render():
    clear_canvas()
    draw_title()
    update_canvas()


def finish():
    pass


def pause():
    pass


def resume():
    pass
