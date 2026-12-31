# src/progression/application/services/inventory_service.py

from typing import Optional
from src.progression.domain.events import StatsUpdated, UpgradeSelected
from src.progression.domain.model.inventory import Inventory
from src.progression.domain.value_objects.player_stats import PlayerStats
from src.progression.domain.value_objects.upgrade import StatType, Upgrade


class InventoryService:
    """Handles UpgradeSelected events, updates inventory, and emits StatsUpdated."""

    def __init__(
            self,
            inventory: Inventory,
            base_stats: Optional[PlayerStats] = None,
    ) -> None:
        self.inventory = inventory
        self.base_stats = base_stats if base_stats is not None else PlayerStats()

    def add_upgrade(self, event: UpgradeSelected) -> StatsUpdated:
        # Reject unexpected event types before mutating inventory state
        if not isinstance(event, UpgradeSelected):
            raise ValueError("Event must be an UpgradeSelected instance.")

        # Reconstruct domain value objects from primitive event payload
        stat_type = StatType(event.stat_type)
        upgrade = Upgrade(
            name=event.upgrade_name,
            stat_type=stat_type,
            modifier=event.modifier,
        )

        # Persist upgrade and recalculate cumulative player stats from base values
        self.inventory.add_upgrade(upgrade)
        recalculated = self.base_stats.calculate_with_inventory(self.inventory)

        return StatsUpdated(
            player_id=event.player_id,
            max_hp=recalculated.max_hp,
            armor=recalculated.armor,
            xp_multiplier=recalculated.xp_multiplier,
        )