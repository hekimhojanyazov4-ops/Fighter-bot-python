import unittest
from unittest.mock import patch

from ai.actions import Action, NO_ACTION
from controller.keyboard import KeyboardController


class KeyboardControllerTests(unittest.TestCase):
    def test_releases_previous_keys_when_action_changes(self):
        with patch("controller.keyboard.pydirectinput.keyDown") as key_down:
            with patch("controller.keyboard.pydirectinput.keyUp") as key_up:
                controller = KeyboardController({}, dry_run=False)
                controller.execute(Action("attack", ("x", "z")))
                controller.execute(Action("move", ("left",)))
                controller.execute(NO_ACTION)

        self.assertEqual(
            [call.args[0] for call in key_down.call_args_list],
            ["x", "z", "left"],
        )
        self.assertCountEqual(
            [call.args[0] for call in key_up.call_args_list],
            ["x", "z", "left"],
        )
        self.assertEqual(controller.held, set())


if __name__ == "__main__":
    unittest.main()
