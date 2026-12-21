# src\combat\domain\model\Weapon.py
from dataclasses import dataclass, field


@dataclass
class Weapon:
    weapon_id: int
    name: str
    power: float
    range: int
    fire_rate: float = 2.0
    base_power: float = field(init=False)
    base_fire_rate: float = field(init=False)

    def __post_init__(self) -> None:
        if self.power <= 0:
            raise ValueError("power must be greater than 0.")
        if self.range <= 0:
            raise ValueError("range must be greater than 0.")
        if self.fire_rate <= 0:
            raise ValueError("fire_rate must be greater than 0.")
        if len(self.name) == 0:
            raise ValueError("name must not be empty.")
        if len(self.name) > 20:
            raise ValueError("name must not exceed 20 characters.")

        self.base_power = self.power
        self.base_fire_rate = self.fire_rate

    def update_stats(self, power: float, fire_rate: float) -> None:
        """Update current weapon stats while preserving base stats."""
        if power <= 0:
            raise ValueError("power must be greater than 0.")
        if fire_rate <= 0:
            raise ValueError("fire_rate must be greater than 0.")
        self.power = power
        self.fire_rate = fire_rate
