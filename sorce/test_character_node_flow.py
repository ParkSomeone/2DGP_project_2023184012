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

    def test_level_window_moves_without_losing_prior_paths(self):
        game_progress.reset()
        game_progress.record_stage_clear()
        self.assertEqual(tuple(game_progress.visible_levels()), (1, 2, 3, 4, 5))
        self.assertEqual(stage_node_mode.available_lanes(), (0, 1, 2, 3, 4))
        root_paths = game_progress.stage_paths[(1, 2)]
        self.assertTrue(game_progress.choose_next_lane(4))

        for stage in range(2, 7):
            game_progress.record_stage_clear()
            first_level = max(1, stage - 2)
            self.assertEqual(
                tuple(game_progress.visible_levels()),
                tuple(range(first_level, first_level + 5)),
            )
            self.assertEqual(game_progress.stage_paths[(1, 2)], root_paths)
            self.assertEqual(game_progress.cleared_lanes[stage], 4)

        game_progress.start_new_game()
        self.assertEqual(game_progress.stage_paths, {})
        self.assertEqual(game_progress.cleared_lanes, {})
        self.assertEqual(tuple(game_progress.visible_levels()), ())

    def test_boss_terminal_keeps_an_alternate_path_for_predecessor(self):
        game_progress.reset()
        with patch.object(game_progress, "randrange", return_value=4), patch.object(
            game_progress, "random", return_value=1.0
        ):
            for stage in range(1, 9):
                game_progress.record_stage_clear()
                if stage == 1:
                    self.assertTrue(game_progress.choose_next_lane(4))

        self.assertEqual(tuple(game_progress.visible_levels()), (6, 7, 8, 9, 10))
        self.assertIn((10, 4), game_progress.boss_nodes)
        self.assertEqual(game_progress.stage_paths[(9, 4)], ((10, 3), (10, 4)))
        self.assertTrue(game_progress.choose_next_lane(4))
        game_progress.record_stage_clear()

        self.assertEqual(game_progress.stage_paths[(10, 4)], ())
        self.assertFalse(game_progress.choose_next_lane(4))
        self.assertTrue(game_progress.choose_next_lane(3))

    def test_adjacent_connections_use_independent_quarter_probability(self):
        game_progress.reset()
        # Per level, the five lanes have 1 + 2 + 2 + 2 + 1 neighbors.
        rolls = [0.25, 0.249, 0.25, 0.249, 0.249, 0.25, 0.249, 0.25]
        with patch.object(game_progress, "random", side_effect=rolls * 3):
            game_progress.record_stage_clear()

        self.assertEqual(game_progress.stage_paths[(2, 0)], ((3, 0),))
        self.assertEqual(game_progress.stage_paths[(2, 1)], ((3, 0), (3, 1)))
        self.assertEqual(
            game_progress.stage_paths[(2, 2)], ((3, 1), (3, 2), (3, 3))
        )
        self.assertEqual(game_progress.stage_paths[(2, 3)], ((3, 3), (3, 4)))
        self.assertEqual(game_progress.stage_paths[(2, 4)], ((3, 4),))
        saved_paths = dict(game_progress.stage_paths)
        with patch.object(game_progress, "random", return_value=0.0):
            for _ in range(3):
                game_progress.record_stage_clear()
        for node, paths in saved_paths.items():
            if node[0] < 5:
                self.assertEqual(game_progress.stage_paths[node], paths)


if __name__ == "__main__":
    unittest.main()
