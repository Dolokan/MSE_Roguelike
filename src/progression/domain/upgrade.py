# src/progression/domain/upgrade.py
from dataclasses import dataclass
from enum import Enum
import math

from src.progression.domain.validations import (
    validate_upgrade_name,
)


class StatType(Enum):
    MAX_HP = "MAX_HP"
    ARMOR = "ARMOR"
    DAMAGE = "DAMAGE"
    FIRE_RATE = "FIRE_RATE"
    XP_MULTIPLIER = "XP_MULTIPLIER"


@dataclass(frozen=True)
class Upgrade:
    name: str
    stat_type: StatType
    modifier: float

    def __post_init__(self) -> None:
        if not validate_upgrade_name(self.name):
            raise ValueError(f"Invalid upgrade name: {self.name}")

        if not isinstance(self.stat_type, StatType):
            raise ValueError(f"Invalid stat type: {self.stat_type}")

        if not validate_stat_modifier(self.modifier):
            raise ValueError(f"Invalid stat modifier: {self.modifier}")

    def apply_to(self, current_value: float) -> float:
        if isinstance(current_value, bool) or not isinstance(current_value, (int, float)):
            raise ValueError("Current value must be a number.")

        return current_value * self.modifier
    
def validate_stat_modifier(value: float) -> bool:
    """Validate that a stat modifier is a finite, positive, non-zero int or float."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(value) and value > 0