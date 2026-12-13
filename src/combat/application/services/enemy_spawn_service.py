# src\combat\application\services\enemy_spawn_service.py
import random
from src.combat.domain.model.Enemy import Enemy
from src.combat.infrastructure.repositories.in_memory_enemy_repository import EnemyRepository


class EnemySpawnService:
    def __init__(self, enemy_repository: EnemyRepository) -> None:
        self._enemy_repository = enemy_repository
        self._next_enemy_id = 1

    def spawn_slime(self, x: float, y: float) -> Enemy:
        # Create a basic slime enemy at explicit coordinates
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

    def spawn_slime_at_arena_edge(
            self,
            arena_bounds: tuple[float, float, float, float],
    ) -> Enemy:
        # Pick a random point along one of the four inner arena edges
        min_x, min_y, max_x, max_y = arena_bounds
        edge = random.choice(["top", "bottom", "left", "right"])

        if edge == "top":
            x, y = random.uniform(min_x, max_x), min_y
        elif edge == "bottom":
            x, y = random.uniform(min_x, max_x), max_y
        elif edge == "left":
            x, y = min_x, random.uniform(min_y, max_y)
        else:
            x, y = max_x, random.uniform(min_y, max_y)

        return self.spawn_slime(x=x, y=y)