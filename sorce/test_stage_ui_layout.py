import unittest
from types import SimpleNamespace
from unittest.mock import patch

import stage_ui


class StageUILayoutTests(unittest.TestCase):
    def test_hud_draws_within_fhd_and_720p_canvas_bounds(self):
        player = SimpleNamespace(
            hp=75,
            max_hp=100,
            level=2,
            experience=25,
            potions=2,
            upgrade_tokens=1,
            cooldowns={"w": 0.0, "e": 1.5, "r": 0.0},
            state="AIM",
        )
        boss = SimpleNamespace(alive=True, hp=50, max_hp=100)

        for width, height in ((1920, 1080), (1280, 720)):
            rectangles = []
            text_calls = []
            with patch.object(stage_ui, "SCREEN_WIDTH", width), patch.object(
                stage_ui, "SCREEN_HEIGHT", height
            ), patch.object(
                stage_ui,
                "draw_rectangle",
                side_effect=lambda *args: rectangles.append(args[:4]),
            ), patch.object(
                stage_ui,
                "draw_text",
                side_effect=lambda text, x, y, scale, color: text_calls.append(
                    (text, x, y, scale, color)
                ),
            ):
                stage_ui.draw_hud(
                    player,
                    boss,
                    90,
                    [{"type": "monster_defeated"}],
                    "player_died",
                )

            for left, bottom, right, top in rectangles:
                self.assertGreaterEqual(left, 0)
                self.assertGreaterEqual(bottom, 0)
                self.assertLessEqual(right, width)
                self.assertLessEqual(top, height)
                self.assertLess(left, right)
                self.assertLess(bottom, top)
            for text, x, y, scale, color in text_calls:
                self.assertGreaterEqual(x, 0, text)
                self.assertLessEqual(x + len(text) * 6 * scale, width, text)
                self.assertGreaterEqual(y, 0, text)
                self.assertLess(y, height, text)
                self.assertEqual(len(color), 3)


if __name__ == "__main__":
    unittest.main()
