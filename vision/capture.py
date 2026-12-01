import cv2
import numpy as np
import mss


class ScreenCapture:

    def __init__(self, monitor=1):
        self.sct = mss.mss()
        self.monitor = self.sct.monitors[monitor]

    def get_frame(self):
        screenshot = self.sct.grab(self.monitor)

        frame = np.array(screenshot)

        frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGRA2BGR
        )

        return frame