
from dataclasses import dataclass


@dataclass
class CombatState:

    player_1_health: float | None
    player_2_health: float | None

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

        return CombatState(
            player_1_health=health["player_1"],
            player_2_health=health["player_2"],
            moving_regions=characters,
            screen_width=width,
            screen_height=height,
            motion_state=observation.state
        )
