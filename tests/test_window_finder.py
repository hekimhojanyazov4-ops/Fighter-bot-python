import unittest
from unittest.mock import patch

from vision.window_finder import find_game_window


class FakeWindow:
    title = "Tekken AI"
    width = 1280
    height = 720


class WindowFinderTests(unittest.TestCase):
    def test_default_hint_matches_tekken_ai_window_title(self):
        window = FakeWindow()
        with patch("vision.window_finder.gw.getAllWindows", return_value=[window]):
            self.assertIs(find_game_window(), window)


if __name__ == "__main__":
    unittest.main()
