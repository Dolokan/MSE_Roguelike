# src\combat\infrastructure\repositories\in_memory_weapon_repository.py
from typing import Protocol
from src.combat.domain.model.Weapon import Weapon


class WeaponRepository(Protocol):
    """Repository interface for Weapon aggregates."""

    def save(self, weapon: Weapon) -> None: ...

    def find_by_id(self, weapon_id: int) -> Weapon | None: ...

    def find_all(self) -> list[Weapon]: ...

    def remove(self, weapon_id: int) -> None: ...


class InMemoryWeaponRepository:
    """In-memory implementation of WeaponRepository."""

    def __init__(self) -> None:
        self._weapons: dict[int, Weapon] = {}

    def save(self, weapon: Weapon) -> None:
        self._weapons[weapon.weapon_id] = weapon

    def find_by_id(self, weapon_id: int) -> Weapon | None:
        return self._weapons.get(weapon_id)

    def find_all(self) -> list[Weapon]:
        return list(self._weapons.values())

    def remove(self, weapon_id: int) -> None:
        self._weapons.pop(weapon_id, None)
