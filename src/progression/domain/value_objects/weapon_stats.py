from dataclasses import dataclass

from src.progression.domain.model.inventory import Inventory
from src.progression.domain.value_objects.upgrade import StatType

@dataclass(frozen=True)
class WeaponStats:
    power: float
    fire_rate: float = 0.5

    def calculate_with_inventory(self, inventory: Inventory) -> "WeaponStats":
        stats = {
            StatType.POWER: self.power,
            StatType.FIRE_RATE: self.fire_rate,
        }

        for upgrade in inventory.get_upgrades():
            if upgrade.stat_type in stats:
                stats[upgrade.stat_type] *= upgrade.modifier

        return WeaponStats(
            power=stats[StatType.POWER],
            fire_rate=stats[StatType.FIRE_RATE]
        )
