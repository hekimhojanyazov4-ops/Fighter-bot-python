import logging
import mss
import numpy as np
import cv2

log = logging.getLogger(__name__)


class WindowCapture:
    """Captures only the selected game-window rectangle; never opens a GUI window."""

    def __init__(self, window):
        self.window = window
        self.sct = mss.mss()

    def read(self):
        try:
            # Refresh position and dimensions in case the user moved/resized the window.
            left = int(self.window.left)
            top = int(self.window.top)
            width = int(self.window.width)
            height = int(self.window.height)

            if width <= 0 or height <= 0 or getattr(self.window, "isMinimized", False):
                return None

            region = {
                "left": max(0, left),
                "top": max(0, top),
                "width": width,
                "height": height,
            }
            shot = self.sct.grab(region)
            bgra = np.asarray(shot)
            return cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR)
        except Exception:
            log.exception("Screen capture failed.")
            return None

    def close(self):
        self.sct.close()
