import logging
import pydirectinput
from ai.actions import NO_ACTION
from config import CONTROLS

log = logging.getLogger(__name__)


class KeyboardController:
    def __init__(self, settings, dry_run=True):
        self.settings = settings
        self.dry_run = dry_run
        self.held = set()
        pydirectinput.PAUSE = 0

    def execute(self, action):
        if self.dry_run or not action.keys:
            return

        for key in action.keys:
            if key not in self.held:
                pydirectinput.keyDown(key)
                self.held.add(key)

    def release_all(self):
        if self.dry_run:
            self.held.clear()
            return
        for key in list(self.held):
            try:
                pydirectinput.keyUp(key)
            except Exception:
                log.exception("Could not release key %s", key)
        self.held.clear()
