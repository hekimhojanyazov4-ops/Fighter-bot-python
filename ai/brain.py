
from ai.strategy import CombatStrategy


class CombatBrain:
    def __init__(self, settings):
        self.settings = settings

        reaction_delay = settings.get(
            "reaction_delay", 0.15
        ) if isinstance(settings, dict) else 0.15

        self.strategy = CombatStrategy(
            reaction_delay=reaction_delay
        )

        self.frames_seen = 0

    def choose_action(self, combat_state):
        self.frames_seen += 1
        return self.strategy.decide(combat_state)
