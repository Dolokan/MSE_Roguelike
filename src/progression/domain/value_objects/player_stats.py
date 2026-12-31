# src/progression/domain/player_stats.py
from dataclasses import dataclass

from src.progression.domain.model.inventory import Inventory
from src.progression.domain.value_objects.upgrade import StatType


@dataclass(frozen=True)
class PlayerStats:
    max_hp: float = 100.0
    armor: float = 0.0
    xp_multiplier: float = 1.0

    def calculate_with_inventory(self, inventory: Inventory) -> "PlayerStats":
        stats = {
            StatType.MAX_HP: self.max_hp,
            StatType.ARMOR: self.armor,
            StatType.XP_MULTIPLIER: self.xp_multiplier,
        }

        for upgrade in inventory.get_upgrades():
            if upgrade.stat_type in stats:
                stats[upgrade.stat_type] *= upgrade.modifier

        return PlayerStats(
            max_hp=stats[StatType.MAX_HP],
            armor=stats[StatType.ARMOR],
            xp_multiplier=stats[StatType.XP_MULTIPLIER]
        )
