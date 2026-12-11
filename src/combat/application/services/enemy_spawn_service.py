# src\combat\application\services\enemy_spawn_service.py
from src.combat.domain.model.Enemy import Enemy
from src.combat.infrastructure.repositories.in_memory_enemy_repository import EnemyRepository


class EnemySpawnService:
    def __init__(self, enemy_repository: EnemyRepository) -> None:
        self._enemy_repository = enemy_repository
        self._next_enemy_id = 1

    def spawn_slime(self, x: float, y: float) -> Enemy:
        # Create a basic slime enemy with valid domain constraints
        enemy = Enemy(
            enemy_id=self._next_enemy_id,
            name="Slime",
            hp=50,
            max_hp=50,
            power=5,
            speed=80.0,
            x=x,
            y=y,
        )
        self._next_enemy_id += 1
        self._enemy_repository.save(enemy)
        return enemy