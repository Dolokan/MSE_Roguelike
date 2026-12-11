# src\combat\domain\model\Weapon.py
from dataclasses import dataclass

@dataclass
class Weapon:
    weapon_id: int
    name: str
    power: int
    range: int
    attack_cooldown: float = 0.5
    cooldown_remaining: float = 0.0

    def __post_init__(self) -> None:
        if self.power <= 0:
            raise ValueError("power must be greater than 0.")
        if self.range <= 0:
            raise ValueError("range must be greater than 0.")
        if self.attack_cooldown <= 0:
            raise ValueError("attack_cooldown must be greater than 0.")
        if self.cooldown_remaining < 0:
            raise ValueError("cooldown_remaining must be non-negative.")
        if len(self.name) == 0:
            raise ValueError("name must not be empty.")
        if len(self.name) > 20:
            raise ValueError("name must not exceed 20 characters.")
    
    def attack(self) -> None:
        if self.cooldown_remaining > 0:
            raise RuntimeError("Weapon is on cooldown.")
        self.cooldown_remaining = self.attack_cooldown
    
    def update_cooldown(self, dt: float) -> None:
        if dt < 0:
            raise ValueError("dt must be non-negative.")
        self.cooldown_remaining = max(0.0, self.cooldown_remaining - dt)
    
    def reset_cooldown(self) -> None:
        self.cooldown_remaining = 0.0
