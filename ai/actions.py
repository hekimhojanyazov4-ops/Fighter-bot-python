
from dataclasses import dataclass


@dataclass(frozen=True)
class Action:
    name: str
    keys: tuple = ()
    duration: float = 0.12


NO_ACTION = Action("observe", (), 0.0)

ACTIONS = {
    "approach": Action("approach", ("right",), 0.15),
    "retreat": Action("retreat", ("left",), 0.15),
    "jump": Action("jump", ("up",), 0.12),
    "crouch": Action("crouch", ("down",), 0.12),
    "punch_left": Action("punch_left", ("x",), 0.12),
    "punch_right": Action("punch_right", ("a",), 0.12),
    "kick_left": Action("kick_left", ("z",), 0.12),
    "kick_right": Action("kick_right", ("s",), 0.12),
    "defend": Action("defend", ("left",), 0.15),
}
