# src/tests/progression/application/test_inventory_service.py

import pytest
from src.progression.application.services.inventory_service import InventoryService
from src.progression.domain.events import StatsUpdated, UpgradeSelected
from src.progression.domain.model.inventory import Inventory
from src.progression.domain.value_objects.player_stats import PlayerStats
from src.progression.domain.value_objects.upgrade import StatType, Upgrade


def test_add_upgrade_stores_upgrade_and_returns_stats_updated() -> None:
    # Arrange service with empty inventory and default base stats
    inventory = Inventory()
    service = InventoryService(inventory=inventory, base_stats=PlayerStats())
    event = UpgradeSelected(
        player_id=1,
        upgrade_name="Vital_Boost",
        stat_type="MAX_HP",
        modifier=1.2,
    )

    # Act process upgrade selection event
    result = service.add_upgrade(event)

    # Assert inventory contains the reconstructed domain upgrade
    assert inventory.contains_upgrade(
        Upgrade(name="Vital_Boost", stat_type=StatType.MAX_HP, modifier=1.2)
    )
    # Assert emitted event carries updated player stats and matching player id
    assert isinstance(result, StatsUpdated)
    assert result.player_id == 1
    assert result.max_hp == pytest.approx(120.0)
    assert result.armor == pytest.approx(0.0)
    assert result.xp_multiplier == pytest.approx(1.0)


def test_add_upgrade_stacks_modifiers_from_base_stats() -> None:
    # Arrange two max HP upgrades applied sequentially
    inventory = Inventory()
    service = InventoryService(inventory=inventory, base_stats=PlayerStats(max_hp=100.0))
    first_event = UpgradeSelected(
        player_id=1,
        upgrade_name="Vital_Boost",
        stat_type="MAX_HP",
        modifier=1.2,
    )
    second_event = UpgradeSelected(
        player_id=1,
        upgrade_name="Giant_Heart",
        stat_type="MAX_HP",
        modifier=1.5,
    )

    # Act apply both upgrades
    service.add_upgrade(first_event)
    second_result = service.add_upgrade(second_event)

    # Assert cumulative multiplier applies against base stats without double counting
    assert second_result.max_hp == pytest.approx(180.0)
    assert len(inventory.get_upgrades()) == 2


def test_add_upgrade_stores_weapon_stat_without_changing_player_stats() -> None:
    # Arrange power upgrade which belongs to weapons rather than player stats
    inventory = Inventory()
    service = InventoryService(inventory=inventory, base_stats=PlayerStats())
    event = UpgradeSelected(
        player_id=1,
        upgrade_name="Sharp_Blade",
        stat_type="POWER",
        modifier=1.2,
    )

    # Act process weapon stat upgrade event
    result = service.add_upgrade(event)

    # Assert upgrade is stored while player stats remain unchanged
    assert inventory.contains_upgrade(
        Upgrade(name="Sharp_Blade", stat_type=StatType.POWER, modifier=1.2)
    )
    assert result.max_hp == pytest.approx(100.0)
    assert result.armor == pytest.approx(0.0)
    assert result.xp_multiplier == pytest.approx(1.0)


def test_add_upgrade_rejects_invalid_stat_type_without_mutating_inventory() -> None:
    # Arrange event containing an unknown stat type string
    inventory = Inventory()
    service = InventoryService(inventory=inventory)
    invalid_event = UpgradeSelected(
        player_id=1,
        upgrade_name="Broken_Charm",
        stat_type="UNKNOWN_STAT",
        modifier=1.2,
    )

    # Act and assert validation error leaves inventory untouched
    with pytest.raises(ValueError):
        service.add_upgrade(invalid_event)
    assert inventory.get_upgrades() == []


def test_add_upgrade_rejects_wrong_event_object() -> None:
    # Arrange service receiving a non-UpgradeSelected object
    service = InventoryService(inventory=Inventory())

    # Act and assert explicit ValueError is raised
    with pytest.raises(ValueError):
        service.add_upgrade("not_an_event")  # type: ignore[arg-type]