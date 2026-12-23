import pytest

from src.progression.domain.value_objects.player_stats import PlayerStats
from src.progression.domain.model.inventory import Inventory
from src.progression.domain.value_objects.upgrade import Upgrade, StatType


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def create_upgrade(
    name: str,
    stat_type: StatType,
    modifier: float,
) -> Upgrade:
    return Upgrade(
        name=name,
        stat_type=stat_type,
        modifier=modifier,
    )


# ---------------------------------------------------------------------------
# 1. Happy-Path Tests
# ---------------------------------------------------------------------------

def test_create_player_stats_with_default_values() -> None:
    stats = PlayerStats()

    assert stats.max_hp == 100.0
    assert stats.armor == 0.0
    assert stats.xp_multiplier == 1.0


def test_calculate_stats_without_upgrades() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    result = stats.calculate_with_inventory(inventory)

    assert result == stats


def test_calculate_single_upgrade() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    inventory.add_upgrade(
        create_upgrade("HealthBoost", StatType.MAX_HP, 1.5)
    )

    result = stats.calculate_with_inventory(inventory)

    assert result.max_hp == 150.0


def test_calculate_upgrades_for_different_stats() -> None:
    stats = PlayerStats(armor=10.0)
    inventory = Inventory()

    inventory.add_upgrade(
        create_upgrade("ArmorBoost", StatType.ARMOR, 2.0)
    )
    inventory.add_upgrade(
        create_upgrade("HealthBoost", StatType.MAX_HP, 1.5)
    )
    inventory.add_upgrade(
        create_upgrade("XpBoost", StatType.XP_MULTIPLIER, 1.25)
    )

    result = stats.calculate_with_inventory(inventory)

    assert result.armor == 20.0
    assert result.max_hp == 150.0
    assert result.xp_multiplier == 1.25


# ---------------------------------------------------------------------------
# 2. Edge Cases
# ---------------------------------------------------------------------------

def test_multiple_upgrades_for_same_stat_stack() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    inventory.add_upgrade(
        create_upgrade("HealthBoost", StatType.MAX_HP, 1.5)
    )
    inventory.add_upgrade(
        create_upgrade("HealthBoost2", StatType.MAX_HP, 2.0)
    )

    result = stats.calculate_with_inventory(inventory)

    assert result.max_hp == 300.0


def test_upgrade_with_modifier_one_does_not_change_stat() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    inventory.add_upgrade(
        create_upgrade("HealthBoost", StatType.MAX_HP, 1.0)
    )

    result = stats.calculate_with_inventory(inventory)

    assert result.max_hp == 100.0


def test_original_stats_remain_unchanged() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    inventory.add_upgrade(
        create_upgrade("HealthBoost", StatType.MAX_HP, 2.0)
    )

    result = stats.calculate_with_inventory(inventory)

    assert stats.max_hp == 100.0
    assert result.max_hp == 200.0


def test_weapon_upgrades_in_inventory_are_ignored() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    inventory.add_upgrade(
        create_upgrade("PowerBoost", StatType.POWER, 2.0)
    )

    result = stats.calculate_with_inventory(inventory)

    assert result == stats


# ---------------------------------------------------------------------------
# 3. Negative Tests
# ---------------------------------------------------------------------------

def test_remove_upgrade_changes_calculated_stats() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    upgrade = create_upgrade(
        "HealthBoost",
        StatType.MAX_HP,
        2.0,
    )

    inventory.add_upgrade(upgrade)
    inventory.remove_upgrade(upgrade)

    result = stats.calculate_with_inventory(inventory)

    assert result.max_hp == 100.0
