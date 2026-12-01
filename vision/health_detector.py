
import cv2
import numpy as np


class HealthDetector:

    def __init__(self, player_rois=None):
        self.player_rois = player_rois or {}

    def detect_bar(self, frame, roi):

        if roi is None:
            return None

        height, width = frame.shape[:2]

        x, y, w, h = roi

        x1 = int(x * width)
        y1 = int(y * height)
        x2 = int((x + w) * width)
        y2 = int((y + h) * height)

        x1 = max(0, min(width, x1))
        x2 = max(0, min(width, x2))
        y1 = max(0, min(height, y1))
        y2 = max(0, min(height, y2))

        crop = frame[y1:y2, x1:x2]

        if crop.size == 0:
            return None

        hsv = cv2.cvtColor(
            crop,
            cv2.COLOR_BGR2HSV
        )

        # Detect saturated, bright pixels.
        # Exact bar colors must be calibrated from your screenshot.
        mask = cv2.inRange(
            hsv,
            np.array([0, 65, 65]),
            np.array([179, 255, 255])
        )

        column_ratio = np.mean(mask > 0, axis=0)

        filled_columns = np.where(
            column_ratio > 0.30
        )[0]

        if len(filled_columns) == 0:
            return None

        fill_ratio = (
            len(filled_columns) / crop.shape[1]
        )

        return round(
            min(1.0, max(0.0, fill_ratio)),
            3
        )

    def analyze(self, frame):

        return {
            "player_1": self.detect_bar(
                frame,
                self.player_rois.get("player_1")
            ),
            "player_2": self.detect_bar(
                frame,
                self.player_rois.get("player_2")
            )
        }
