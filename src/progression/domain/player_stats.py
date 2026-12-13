# src/progression/domain/player_stats.py
from dataclasses import dataclass

from src.progression.domain.inventory import Inventory
from src.progression.domain.upgrade import StatType


@dataclass(frozen=True)
class PlayerStats:
    max_hp: float = 100.0
    armor: float = 0.0
    damage: float = 10.0
    fire_rate: float = 1.0
    xp_multiplier: float = 1.0

    def calculate_with_inventory(self, inventory: Inventory) -> "PlayerStats":
        stats = {
            StatType.MAX_HP: self.max_hp,
            StatType.ARMOR: self.armor,
            StatType.DAMAGE: self.damage,
            StatType.FIRE_RATE: self.fire_rate,
            StatType.XP_MULTIPLIER: self.xp_multiplier,
        }

        for upgrade in inventory.get_upgrades():
            stats[upgrade.stat_type] *= upgrade.modifier

        return PlayerStats(
            max_hp=stats[StatType.MAX_HP],
            armor=stats[StatType.ARMOR],
            damage=stats[StatType.DAMAGE],
            fire_rate=stats[StatType.FIRE_RATE],
            xp_multiplier=stats[StatType.XP_MULTIPLIER],
        )
