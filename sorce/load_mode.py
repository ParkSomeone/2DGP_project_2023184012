import game_framework
import game_progress
import title_mode
from menu_ui import draw_loading
from pico2d import SDL_QUIT, clear_canvas, get_events, update_canvas


_LOADING_DURATION = 3.0
_elapsed = 0.0
_transition_requested = False


def init():
    global _elapsed, _transition_requested
    game_progress.reset()
    _elapsed = 0.0
    _transition_requested = False


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
            return


def update():
    global _elapsed, _transition_requested
    if _transition_requested:
        return
    _elapsed += game_framework.frame_time
    if _elapsed >= _LOADING_DURATION:
        _transition_requested = True
        game_framework.change_mode(title_mode)


def render():
    clear_canvas()
    draw_loading()
    update_canvas()


def finish():
    pass


def pause():
    pass


def resume():
    pass
