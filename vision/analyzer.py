from dataclasses import dataclass
import cv2
import numpy as np


@dataclass
class Observation:
    state: str
    brightness: float
    motion: float
    width: int
    height: int
    confidence: float = 0.0


class FrameAnalyzer:
    """
    Conservative baseline analyzer.

    It measures frame brightness and visual change. It does NOT yet claim
    to identify Tekken characters, health bars, hit states, or round outcomes.
    Those need calibration against screenshots from the user's exact PC build.
    """

    def __init__(self):
        self.previous_gray = None

    def analyze(self, frame):
        height, width = frame.shape[:2]
        small = cv2.resize(frame, (320, 180))
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

        brightness = float(np.mean(gray)) / 255.0
        if self.previous_gray is None:
            motion = 0.0
        else:
            diff = cv2.absdiff(gray, self.previous_gray)
            motion = float(np.mean(diff)) / 255.0

        self.previous_gray = gray

        # No game-state label is inferred from uncalibrated pixels.
        state = "visual_activity" if motion > 0.012 else "low_activity"
        confidence = min(1.0, motion * 10.0)

        return Observation(
            state=state,
            brightness=brightness,
            motion=motion,
            width=width,
            height=height,
            confidence=confidence,
        )
