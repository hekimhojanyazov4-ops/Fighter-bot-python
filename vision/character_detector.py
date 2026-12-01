
import cv2
import numpy as np


class CharacterDetector:

    def __init__(self):
        self.previous = None

    def detect(self, frame):

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        small = cv2.resize(gray, (640, 360))

        if self.previous is None:
            self.previous = small
            return []

        diff = cv2.absdiff(
            self.previous,
            small
        )

        self.previous = small

        _, mask = cv2.threshold(
            diff,
            22,
            255,
            cv2.THRESH_BINARY
        )

        kernel = np.ones((5, 5), np.uint8)

        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_OPEN,
            kernel
        )

        mask = cv2.dilate(
            mask,
            kernel,
            iterations=2
        )

        contours, _ = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )

        original_h, original_w = frame.shape[:2]

        scale_x = original_w / 640
        scale_y = original_h / 360

        candidates = []

        for contour in contours:

            area = cv2.contourArea(contour)

            if area < 100:
                continue

            x, y, w, h = cv2.boundingRect(contour)

            # Ignore very small or screen-wide regions
            if w < 12 or h < 15:
                continue

            if w > 500 or h > 320:
                continue

            candidates.append({
                "x": int(x * scale_x),
                "y": int(y * scale_y),
                "width": int(w * scale_x),
                "height": int(h * scale_y),
                "area": float(area)
            })

        candidates.sort(
            key=lambda item: item["area"],
            reverse=True
        )

        # These are moving visual regions, not verified characters.
        return candidates[:10]
