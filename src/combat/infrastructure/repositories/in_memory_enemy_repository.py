# src\combat\infrastructure\repositories\in_memory_enemy_repository.py
from typing import Protocol
from src.combat.domain.model.Enemy import Enemy

class EnemyRepository(Protocol):
    """Repository interface for Enemy aggregates."""

    def save(self, enemy: Enemy) -> None: ...

    def find_by_id(self, enemy_id: int) -> Enemy | None: ...

    def find_all_active(self) -> list[Enemy]: ...

    def remove(self, enemy_id: int) -> None: ...


class InMemoryEnemyRepository:
    """In-memory implementation of EnemyRepository."""

    def __init__(self) -> None:
        self._enemies: dict[int, Enemy] = {}

    def save(self, enemy: Enemy) -> None:
        self._enemies[enemy.enemy_id] = enemy

    def find_by_id(self, enemy_id: int) -> Enemy | None:
        return self._enemies.get(enemy_id)

    def find_all_active(self) -> list[Enemy]:
        return [enemy for enemy in self._enemies.values() if enemy.hp > 0]

    def remove(self, enemy_id: int) -> None:
        self._enemies.pop(enemy_id, None)
