from ai.actions import Action, NO_ACTION


class CombatBrain:
    """
    Safe starter policy.

    Until the game-specific screen layout and input mapping are calibrated,
    the brain observes only and does not invent attack/defence decisions.
    Replace this policy after collecting representative screenshots.
    """

    def __init__(self, settings):
        self.settings = settings
        self.frames_seen = 0

    def choose_action(self, observation):
        self.frames_seen += 1
        return NO_ACTION
