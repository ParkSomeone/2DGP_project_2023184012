from pico2d import close_canvas, open_canvas

import game_framework
import play_mode as start_mode
from stage_config import SCREEN_HEIGHT, SCREEN_WIDTH


def main():
    open_canvas(SCREEN_WIDTH, SCREEN_HEIGHT)
    try:
        game_framework.run(start_mode)
    finally:
        close_canvas()


if __name__ == "__main__":
    main()
