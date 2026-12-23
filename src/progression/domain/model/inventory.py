# src/progression/domain/inventory.py
from dataclasses import dataclass, field

from src.progression.domain.value_objects.upgrade import Upgrade


@dataclass
class Inventory:
    upgrades: list[Upgrade] = field(default_factory=list)

    def add_upgrade(self, upgrade: Upgrade) -> None:
        if not isinstance(upgrade, Upgrade):
            raise ValueError("Only valid Upgrade objects can be added.")

        self.upgrades.append(upgrade)

    def remove_upgrade(self, upgrade: Upgrade) -> None:
        if upgrade not in self.upgrades:
            raise ValueError("Upgrade is not in the inventory.")

        self.upgrades.remove(upgrade)

    def contains_upgrade(self, upgrade: Upgrade) -> bool:
        return upgrade in self.upgrades

    def get_upgrades(self) -> list[Upgrade]:
        return self.upgrades.copy()
