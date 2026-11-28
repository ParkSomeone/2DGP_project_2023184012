import ctypes
import os

from pico2d import close_canvas, open_canvas

import game_framework
import load_mode as start_mode
from stage_config import SCREEN_HEIGHT, SCREEN_WIDTH


def _prepare_window_dpi():
    if os.name == "nt":
        user32 = ctypes.windll.user32
        if not user32.IsProcessDPIAware() and not user32.SetProcessDPIAware():
            raise OSError(
                "Could not enable Windows DPI awareness for the game window."
            )


def main():
    _prepare_window_dpi()
    open_canvas(SCREEN_WIDTH, SCREEN_HEIGHT)
    try:
        game_framework.run(start_mode)
    finally:
        close_canvas()


if __name__ == "__main__":
    main()
