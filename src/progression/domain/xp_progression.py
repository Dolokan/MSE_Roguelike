# src\progression\domain\xp_progression.py
from dataclasses import dataclass


@dataclass(frozen=True)
class PlayerLeveledUp:
    new_level: int


@dataclass
class XPProgression:
    level: int = 1
    xp: int = 0
    xp_threshold: int = 100

    def __post_init__(self) -> None:
        if self.level < 1:
            raise ValueError("Level must be at least 1.")

        if self.xp < 0:
            raise ValueError("XP cannot be negative.")

        if self.xp_threshold <= 0:
            raise ValueError("XP threshold must be greater than zero.")

    def add_xp(self, amount: int) -> list[PlayerLeveledUp]:
        if isinstance(amount, bool) or not isinstance(amount, int):
            raise ValueError("XP amount must be an integer.")

        if amount < 0:
            raise ValueError("XP amount cannot be negative.")

        self.xp += amount
        events = []

        while self.xp >= self.xp_threshold:
            self.xp -= self.xp_threshold
            self.level += 1

            events.append(
                PlayerLeveledUp(new_level=self.level)
            )

        return events
