GAME_TITLE = "Tekken 3"

BOT_SETTINGS = {
    "character": "random",
    "mode": "full_auto",
    "difficulty": "adaptive",
    "learning": True,
    "reaction_delay": 0.15,
}

SCREEN_SETTINGS = {
    "monitor": 1,
    "fps": 30,
    "expected_width": 1920,
    "expected_height": 1029,
}

VISION_SETTINGS = {
    "motion_threshold": 22,
    "minimum_character_area": 100,
    "max_candidates": 10,
}

CONTROLS = {
    "up": "up",
    "down": "down",
    "left": "left",
    "right": "right",
    "punch_left": "x",
    "punch_right": "a",
    "kick_left": "z",
    "kick_right": "s",
}

# Window title matching is case-insensitive and may be adjusted
# to match the title bar shown by your Tekken 3 PC version.
WINDOW_TITLE_HINT = "Tekken"

# Keep this True until the game window and controls are verified.
DRY_RUN = True

LOG_LEVEL = "INFO"




# Health bar calibration
# Values are normalized: x, y, width, height.
# None means not calibrated yet.

HEALTH_BAR_ROIS = {
    "player_1": None,
    "player_2": None,
}

VISION_SETTINGS = {
    "motion_threshold": 22,
    "minimum_character_area": 100,
    "max_candidates": 10,
}

AI_SETTINGS = {
    "enable_combat": False,
    "safe_observation": True,
}
