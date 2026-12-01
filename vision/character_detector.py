
import cv2
import numpy as np


class CharacterDetector:
    def __init__(
        self,
        motion_threshold=22,
        minimum_area=100,
        max_candidates=10
    ):
        self.previous = None
        self.motion_threshold = motion_threshold
        self.minimum_area = minimum_area
        self.max_candidates = max_candidates

        self.processing_width = 640
        self.processing_height = 360

    def detect(self, frame):
        if frame is None or frame.size == 0:
            return []

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        small = cv2.resize(
            gray,
            (self.processing_width, self.processing_height)
        )

        if self.previous is None:
            self.previous = small
            return []

        diff = cv2.absdiff(self.previous, small)
        self.previous = small.copy()

        _, mask = cv2.threshold(
            diff,
            self.motion_threshold,
            255,
            cv2.THRESH_BINARY
        )

        kernel = np.ones((5, 5), np.uint8)

        # Remove isolated noise
        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_OPEN,
            kernel
        )

        # Join nearby motion regions
        mask = cv2.morphologyEx(
            mask,
            cv2.MORPH_CLOSE,
            kernel,
            iterations=2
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

        scale_x = original_w / self.processing_width
        scale_y = original_h / self.processing_height

        candidates = []

        for contour in contours:
            area = cv2.contourArea(contour)

            if area < self.minimum_area:
                continue

            x, y, w, h = cv2.boundingRect(contour)

            if w < 12 or h < 15:
                continue

            if w > 500 or h > 320:
                continue

            candidates.append({
                "x": int(x * scale_x),
                "y": int(y * scale_y),
                "width": int(w * scale_x),
                "height": int(h * scale_y),
                "area": float(area),
                "center_x": int((x + w / 2) * scale_x),
                "center_y": int((y + h / 2) * scale_y)
            })

        candidates.sort(
            key=lambda item: item["area"],
            reverse=True
        )

        return candidates[:self.max_candidates]

    def reset(self):
        self.previous = None
