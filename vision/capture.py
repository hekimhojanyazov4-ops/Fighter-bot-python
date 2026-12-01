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
        self.last_error = None

    def read(self):
        try:
            # Refresh position and dimensions in case the user moved/resized the window.
            left = int(self.window.left)
            top = int(self.window.top)
            width = int(self.window.width)
            height = int(self.window.height)

            if width <= 0 or height <= 0 or getattr(self.window, "isMinimized", False):
                self.last_error = "Window is minimized or has no drawable area."
                return None

            desktop = self.sct.monitors[0]
            desktop_left = desktop["left"]
            desktop_top = desktop["top"]
            desktop_right = desktop_left + desktop["width"]
            desktop_bottom = desktop_top + desktop["height"]
            right = min(left + width, desktop_right)
            bottom = min(top + height, desktop_bottom)
            left = max(left, desktop_left)
            top = max(top, desktop_top)

            if right <= left or bottom <= top:
                self.last_error = "Window is outside the visible desktop area."
                return None

            region = {
                "left": left,
                "top": top,
                "width": right - left,
                "height": bottom - top,
            }
            shot = self.sct.grab(region)
            bgra = np.asarray(shot)
            frame = cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR)
            self.last_error = None
            return frame
        except Exception as exc:
            self.last_error = str(exc)
            log.exception("Screen capture failed.")
            return None

    def close(self):
        self.sct.close()
