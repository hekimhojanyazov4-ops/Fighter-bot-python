from dataclasses import dataclass


@dataclass(frozen=True)
class Action:
    name: str
    keys: tuple = ()


NO_ACTION = Action("observe", ())
