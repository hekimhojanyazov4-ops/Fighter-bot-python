
from ai.actions import Action


class CombatStrategy:

    def __init__(self, reaction_delay=0.15):
        self.reaction_delay = reaction_delay

    def decide(self, state):

        p1 = state.player_1_health
        p2 = state.player_2_health

        if p1 is None or p2 is None:
            return Action("observe")

        if not state.moving_regions:
            return Action("observe")

        # Health information is available, but character positions
        # and combat states still require game-specific calibration.
        return Action("observe")
