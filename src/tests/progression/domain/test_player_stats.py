
import pytest

from src.progression.domain.player_stats import PlayerStats
from src.progression.domain.inventory import Inventory
from src.progression.domain.upgrade import Upgrade, StatType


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
    assert stats.damage == 10.0
    assert stats.fire_rate == 1.0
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
        create_upgrade("DamageBoost", StatType.DAMAGE, 1.5)
    )

    result = stats.calculate_with_inventory(inventory)

    assert result.damage == 15.0


def test_calculate_upgrades_for_different_stats() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    inventory.add_upgrade(
        create_upgrade("DamageBoost", StatType.DAMAGE, 2.0)
    )
    inventory.add_upgrade(
        create_upgrade("HealthBoost", StatType.MAX_HP, 1.5)
    )

    result = stats.calculate_with_inventory(inventory)

    assert result.damage == 20.0
    assert result.max_hp == 150.0


# ---------------------------------------------------------------------------
# 2. Edge Cases
# ---------------------------------------------------------------------------

def test_multiple_upgrades_for_same_stat_stack() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    inventory.add_upgrade(
        create_upgrade("DamageBoost", StatType.DAMAGE, 1.5)
    )
    inventory.add_upgrade(
        create_upgrade("DamageBoost2", StatType.DAMAGE, 2.0)
    )

    result = stats.calculate_with_inventory(inventory)

    assert result.damage == 30.0


def test_upgrade_with_modifier_one_does_not_change_stat() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    inventory.add_upgrade(
        create_upgrade("DamageBoost", StatType.DAMAGE, 1.0)
    )

    result = stats.calculate_with_inventory(inventory)

    assert result.damage == 10.0


def test_original_stats_remain_unchanged() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    inventory.add_upgrade(
        create_upgrade("DamageBoost", StatType.DAMAGE, 2.0)
    )

    result = stats.calculate_with_inventory(inventory)

    assert stats.damage == 10.0
    assert result.damage == 20.0


# ---------------------------------------------------------------------------
# 3. Negative Tests
# ---------------------------------------------------------------------------

def test_remove_upgrade_changes_calculated_stats() -> None:
    stats = PlayerStats()
    inventory = Inventory()

    upgrade = create_upgrade(
        "DamageBoost",
        StatType.DAMAGE,
        2.0,
    )

    inventory.add_upgrade(upgrade)
    inventory.remove_upgrade(upgrade)

    result = stats.calculate_with_inventory(inventory)

    assert result.damage == 10.0
