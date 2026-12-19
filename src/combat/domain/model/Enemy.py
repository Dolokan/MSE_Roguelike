# src\combat\domain\model\Enemy.py
from dataclasses import dataclass
from src.infrastructure.logging import log_execution

@dataclass
class Enemy:
    enemy_id: int
    name: str
    hp: int = 100
    max_hp: int = 100
    power: int = 0
    speed: float = 100.0
    x: float = 0.0
    y: float = 0.0

    def __post_init__(self) -> None:
        if self.max_hp <= 0:
            raise ValueError("max_hp must be greater than 0.")
        if not (0 <= self.hp <= self.max_hp):
            raise ValueError("hp must be between 0 and max_hp.")
        if self.power < 1:
            raise ValueError("power must be a positive integer.")
        if len(self.name) == 0:
            raise ValueError("name must not be empty.")
        if len(self.name) > 20:
            raise ValueError("name must not exceed 20 characters.")
        if self.speed <= 0:
            raise ValueError("speed must be greater than 0.")
    @log_execution
    def take_damage(self, raw_damage: int) -> bool:
        if raw_damage < 0:
            raise ValueError("Damage must be non-negative.")
        else:
            self.hp = max(0, self.hp - raw_damage)
            return self.hp == 0

    def move(self, dx: float, dy: float, dt: float) -> None:
        self.x += dx * self.speed * dt
        self.y += dy * self.speed * dt
