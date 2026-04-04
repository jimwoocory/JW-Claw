
from enum import Enum
from dataclasses import dataclass


class PermissionMode(Enum):
    DEFAULT = "default"
    PLAN = "plan"
    BYPASS = "bypass"
    AUTO = "auto"


@dataclass
class PermissionRule:
    pattern: str
    allow: bool


class PermissionManager:
    def __init__(self):
        self.rules = []
        self.mode = PermissionMode.DEFAULT
        self._add_default_rules()

    def _add_default_rules(self):
        self.add_rule("FileRead(*)", allow=True)
        self.add_rule("Bash(git *)", allow=True)
        self.add_rule("ClawTeam(*)", allow=True)

    def add_rule(self, pattern, allow):
        self.rules.append(PermissionRule(pattern=pattern, allow=allow))

    def set_mode(self, mode):
        self.mode = mode

    def get_rules(self):
        return self.rules.copy()

