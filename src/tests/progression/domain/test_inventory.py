
import pytest

from src.progression.domain.model.inventory import Inventory
from src.progression.domain.value_objects.upgrade import Upgrade, StatType


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def create_test_upgrade(name: str = "DamageBoost") -> Upgrade:
    return Upgrade(
        name=name,
        stat_type=StatType.POWER,
        modifier=1.5,
    )


# ---------------------------------------------------------------------------
# 1. Happy-Path Tests
# ---------------------------------------------------------------------------

def test_create_empty_inventory() -> None:
    inventory = Inventory()

    assert inventory.get_upgrades() == []


def test_add_upgrade_to_inventory() -> None:
    inventory = Inventory()
    upgrade = create_test_upgrade()

    inventory.add_upgrade(upgrade)

    assert inventory.contains_upgrade(upgrade) is True


def test_inventory_contains_upgrade() -> None:
    inventory = Inventory()
    upgrade = create_test_upgrade()

    inventory.add_upgrade(upgrade)

    assert inventory.contains_upgrade(upgrade) is True


def test_inventory_does_not_contain_upgrade() -> None:
    inventory = Inventory()
    upgrade = create_test_upgrade()

    assert inventory.contains_upgrade(upgrade) is False


def test_remove_upgrade_from_inventory() -> None:
    inventory = Inventory()
    upgrade = create_test_upgrade()

    inventory.add_upgrade(upgrade)
    inventory.remove_upgrade(upgrade)

    assert inventory.contains_upgrade(upgrade) is False


def test_get_upgrades_returns_all_upgrades() -> None:
    inventory = Inventory()

    damage_upgrade = create_test_upgrade("DamageBoost")
    health_upgrade = Upgrade(
        name="HealthBoost",
        stat_type=StatType.MAX_HP,
        modifier=1.5,
    )

    inventory.add_upgrade(damage_upgrade)
    inventory.add_upgrade(health_upgrade)

    upgrades = inventory.get_upgrades()

    assert len(upgrades) == 2
    assert damage_upgrade in upgrades
    assert health_upgrade in upgrades


# ---------------------------------------------------------------------------
# 2. Edge Cases
# ---------------------------------------------------------------------------

def test_inventory_allows_duplicate_upgrades() -> None:
    inventory = Inventory()
    upgrade = create_test_upgrade()

    inventory.add_upgrade(upgrade)
    inventory.add_upgrade(upgrade)

    assert len(inventory.get_upgrades()) == 2


def test_remove_upgrade_removes_only_one_duplicate() -> None:
    inventory = Inventory()
    upgrade = create_test_upgrade()

    inventory.add_upgrade(upgrade)
    inventory.add_upgrade(upgrade)

    inventory.remove_upgrade(upgrade)

    assert len(inventory.get_upgrades()) == 1
    assert inventory.contains_upgrade(upgrade) is True


def test_get_upgrades_returns_copy_of_inventory() -> None:
    inventory = Inventory()
    upgrade = create_test_upgrade()

    inventory.add_upgrade(upgrade)

    upgrades = inventory.get_upgrades()
    upgrades.clear()

    assert inventory.contains_upgrade(upgrade) is True


# ---------------------------------------------------------------------------
# 3. Negative Tests
# ---------------------------------------------------------------------------

def test_add_invalid_object_raises_value_error() -> None:
    inventory = Inventory()

    with pytest.raises(ValueError):
        inventory.add_upgrade("DamageBoost")


def test_remove_upgrade_not_in_inventory_raises_value_error() -> None:
    inventory = Inventory()
    upgrade = create_test_upgrade()

    with pytest.raises(ValueError):
        inventory.remove_upgrade(upgrade)
