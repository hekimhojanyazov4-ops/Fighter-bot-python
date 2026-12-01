
import logging
import time
import pydirectinput

log = logging.getLogger(__name__)


class KeyboardController:
    def __init__(self, settings=None, dry_run=True):
        self.settings = settings or {}
        self.dry_run = dry_run
        self.held = set()

        pydirectinput.PAUSE = 0

    def execute(self, action):
        if action is None:
            self.release_all()
            return

        requested = set(getattr(action, "keys", ()))
        duration = getattr(action, "duration", 0.12)

        if not requested:
            self.release_all()
            return

        if self.dry_run:
            log.info(
                "[DRY RUN] Action=%s Keys=%s Duration=%.2f",
                action.name,
                requested,
                duration
            )
            return

        try:
            self.release_all()

            for key in requested:
                pydirectinput.keyDown(key)
                self.held.add(key)

            time.sleep(max(0.0, min(float(duration), 0.5)))

        except Exception:
            log.exception("Keyboard action failed")

        finally:
            self.release_all()

    def release_all(self):
        for key in list(self.held):
            try:
                if not self.dry_run:
                    pydirectinput.keyUp(key)
            except Exception:
                log.exception("Could not release key %s", key)
            finally:
                self.held.discard(key)
