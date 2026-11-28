import unittest
from unittest.mock import patch

import game_progress
import play_mode
import stage_node_mode
from pico2d import SDL_BUTTON_LEFT, SDL_MOUSEBUTTONDOWN
from player import Player
from stage_config import SCREEN_HEIGHT


class CharacterNodeFlowTests(unittest.TestCase):
    def tearDown(self):
        game_progress.reset()
        play_mode._stage_events = []
        play_mode._outcome = None
        play_mode._survival_transitioned = False

    def test_player_loads_selected_character_sprite_and_skills(self):
        game_progress.select_character("ranged")
        with patch("player.load_image") as load_image:
            player = Player()

        self.assertEqual(player.character_type, "ranged")
        self.assertTrue(player.character.image_path.endswith(
            "character_type2.png"
        ))
        self.assertEqual(player.active_skills["w"].name, "산탄")
        self.assertEqual(player.active_skills["w"].projectile_count, 5)
        load_image.assert_called_once_with(player.character.image_path)

    def test_survived_event_routes_once_and_records_stage(self):
        play_mode._stage_events = [
            {"type": "monster_defeated"},
            {"type": "survived"},
        ]
        play_mode._outcome = "survived"

        with patch.object(play_mode.game_framework, "change_mode") as change:
            play_mode.update()
            play_mode.update()

        change.assert_called_once_with(stage_node_mode)
        self.assertEqual(game_progress.last_cleared_stage, 1)
        self.assertEqual(game_progress.current_stage, 2)
        self.assertEqual(
            play_mode._stage_events,
            [{"type": "monster_defeated"}],
        )

    def test_stage_node_only_allows_same_or_adjacent_lane(self):
        game_progress.reset()

        self.assertEqual(stage_node_mode.available_lanes(), (1, 2, 3))
        self.assertFalse(game_progress.choose_next_lane(4))
        self.assertTrue(game_progress.choose_next_lane(1))
        self.assertEqual(stage_node_mode.available_lanes(), (0, 1, 2))

    def test_clicking_available_node_starts_next_chase(self):
        game_progress.reset()
        game_progress.record_stage_clear()
        node_x, node_y = stage_node_mode._next_position(2)
        event = type(
            "MouseEvent",
            (),
            {
                "type": SDL_MOUSEBUTTONDOWN,
                "button": SDL_BUTTON_LEFT,
                "x": node_x,
                "y": SCREEN_HEIGHT - node_y,
            },
        )()

        with patch(
            "stage_node_mode.get_events", return_value=[event]
        ), patch.object(
            stage_node_mode.game_framework, "change_mode"
        ) as change:
            stage_node_mode.handle_events()

        self.assertEqual(game_progress.current_stage, 2)
        self.assertEqual(game_progress.current_lane, 2)
        change.assert_called_once_with(play_mode)


if __name__ == "__main__":
    unittest.main()
