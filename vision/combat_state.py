
from dataclasses import dataclass
from typing import Optional


@dataclass
class CombatState:
    player_1_health: Optional[float]
    player_2_health: Optional[float]
    moving_regions: list
    screen_width: int
    screen_height: int
    motion_state: str


class CombatStateAnalyzer:

    def build(
        self,
        frame,
        observation,
        characters,
        health
    ):
        height, width = frame.shape[:2]

        health = health or {}

        return CombatState(
            player_1_health=health.get("player_1"),
            player_2_health=health.get("player_2"),
            moving_regions=characters or [],
            screen_width=width,
            screen_height=height,
            motion_state=getattr(
                observation,
                "state",
                "unknown"
            )
        )
