import logging
import pygetwindow as gw
from config import WINDOW_TITLE_HINT

log = logging.getLogger(__name__)


def find_game_window(override=None):
    hint = (override or WINDOW_TITLE_HINT).strip().lower()
    try:
        windows = gw.getAllWindows()
    except Exception:
        log.exception("Could not enumerate desktop windows.")
        return None

    matches = []
    for window in windows:
        title = (window.title or "").strip()
        if title and hint in title.lower() and window.width > 0 and window.height > 0:
            matches.append(window)

    if not matches:
        log.error("No visible window title contains: %r", hint)
        log.info("Tip: set WINDOW_TITLE_HINT in config.py to the exact title fragment.")
        return None

    # Prefer the largest matching window.
    return max(matches, key=lambda w: w.width * w.height)
