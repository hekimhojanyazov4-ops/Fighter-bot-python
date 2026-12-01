import unittest
from unittest.mock import patch

import numpy as np

from vision.capture import WindowCapture


class FakeCapture:
    monitors = [
        {"left": 0, "top": 0, "width": 100, "height": 100},
    ]

    def __init__(self):
        self.region = None

    def grab(self, region):
        self.region = region
        return np.zeros(
            (region["height"], region["width"], 4),
            dtype=np.uint8,
        )

    def close(self):
        pass


class FakeWindow:
    left = -10
    top = 20
    width = 50
    height = 50
    isMinimized = False


class WindowCaptureTests(unittest.TestCase):
    def test_capture_clips_window_to_virtual_desktop(self):
        fake_capture = FakeCapture()
        with patch("vision.capture.mss.mss", return_value=fake_capture):
            capture = WindowCapture(FakeWindow())

        frame = capture.read()

        self.assertEqual(
            fake_capture.region,
            {"left": 0, "top": 20, "width": 40, "height": 50},
        )
        self.assertEqual(frame.shape, (50, 40, 3))
        self.assertIsNone(capture.last_error)

    def test_minimized_window_reports_reason_without_grabbing(self):
        fake_capture = FakeCapture()
        window = FakeWindow()
        window.isMinimized = True
        with patch("vision.capture.mss.mss", return_value=fake_capture):
            capture = WindowCapture(window)

        self.assertIsNone(capture.read())
        self.assertIn("minimized", capture.last_error)
        self.assertIsNone(fake_capture.region)


if __name__ == "__main__":
    unittest.main()
