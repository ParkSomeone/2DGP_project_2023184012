import unittest
from types import SimpleNamespace
from unittest.mock import patch

import character_select_mode
import game_progress
import load_mode
from pico2d import SDL_BUTTON_LEFT, SDL_MOUSEBUTTONDOWN
from menu_ui import (
    character_card_bounds,
    hit_character_card,
    hit_title_button,
    title_button_bounds,
)
from stage_config import SCREEN_HEIGHT, SCREEN_WIDTH


class StartFlowTests(unittest.TestCase):
    def tearDown(self):
        game_progress.reset()
        character_select_mode.init()

    def test_selecting_character_stores_choice(self):
        game_progress.select_character("ranged")
        self.assertEqual(game_progress.selected_character, "ranged")

    def test_clicking_character_card_stores_choice_and_enters_chase(self):
        bounds = character_card_bounds()["melee"]
        x = (bounds[0] + bounds[2]) / 2
        y = (bounds[1] + bounds[3]) / 2
        event = SimpleNamespace(
            type=SDL_MOUSEBUTTONDOWN,
            button=SDL_BUTTON_LEFT,
            x=x,
            y=SCREEN_HEIGHT - y,
        )
        character_select_mode.init()
        with patch(
            "character_select_mode.get_events", return_value=[event]
        ), patch(
            "character_select_mode.game_framework.change_mode"
        ) as change_mode:
            character_select_mode.handle_events()

        self.assertEqual(game_progress.selected_character, "melee")
        change_mode.assert_called_once_with(character_select_mode.play_mode)

    def test_character_cards_are_clickable_without_overlapping(self):
        cards = character_card_bounds()
        melee = cards["melee"]
        ranged = cards["ranged"]
        melee_center = ((melee[0] + melee[2]) / 2, (melee[1] + melee[3]) / 2)
        ranged_center = (
            (ranged[0] + ranged[2]) / 2,
            (ranged[1] + ranged[3]) / 2,
        )

        self.assertEqual(hit_character_card(*melee_center), "melee")
        self.assertEqual(hit_character_card(*ranged_center), "ranged")
        self.assertLess(melee[2], ranged[0])

    def test_settings_is_disabled(self):
        settings_bounds = title_button_bounds()["settings"]
        settings_center = (
            (settings_bounds[0] + settings_bounds[2]) / 2,
            (settings_bounds[1] + settings_bounds[3]) / 2,
        )
        self.assertIsNone(hit_title_button(*settings_center))

    def test_title_start_and_exit_buttons_are_actionable(self):
        bounds = title_button_bounds()
        start_center = (
            (bounds["start"][0] + bounds["start"][2]) / 2,
            (bounds["start"][1] + bounds["start"][3]) / 2,
        )
        exit_center = (
            (bounds["exit"][0] + bounds["exit"][2]) / 2,
            (bounds["exit"][1] + bounds["exit"][3]) / 2,
        )

        self.assertEqual(hit_title_button(*start_center), "start")
        self.assertEqual(hit_title_button(*exit_center), "exit")

    def test_loading_mode_changes_to_title_after_three_seconds_once(self):
        load_mode.init()
        with patch.object(load_mode.game_framework, "frame_time", 1.5):
            with patch.object(load_mode.game_framework, "change_mode") as change:
                load_mode.update()
                change.assert_not_called()
                load_mode.update()
                change.assert_called_once()
                load_mode.update()
                change.assert_called_once()

    def test_click_outside_cards_does_not_select_character(self):
        self.assertIsNone(
            hit_character_card(SCREEN_WIDTH * 0.5, SCREEN_HEIGHT * 0.5)
        )


if __name__ == "__main__":
    unittest.main()
