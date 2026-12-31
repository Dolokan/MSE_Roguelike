# src/tests/progression/domain/test_events.py

from dataclasses import FrozenInstanceError
import pytest
from src.progression.domain.events import StatsUpdated, UpgradeSelected


def test_upgrade_selected_event_stores_payload_and_is_immutable() -> None:
    # Create the event with primitive payload values
    event = UpgradeSelected(
        player_id=1,
        upgrade_name="Sharp_Blade",
        stat_type="POWER",
        modifier=1.2,
    )

    # Verify payload values match input
    assert event.player_id == 1
    assert event.upgrade_name == "Sharp_Blade"
    assert event.stat_type == "POWER"
    assert event.modifier == 1.2

    # Verify immutability after creation
    with pytest.raises(FrozenInstanceError):
        event.modifier = 2.0


def test_stats_updated_event_stores_payload_and_is_immutable() -> None:
    # Create the event carrying recalculated player stats
    event = StatsUpdated(
        player_id=1,
        max_hp=120.0,
        armor=5.0,
        xp_multiplier=1.1,
    )

    # Verify all calculated stats are preserved
    assert event.player_id == 1
    assert event.max_hp == 120.0
    assert event.armor == 5.0
    assert event.xp_multiplier == 1.1

    # Verify immutability after creation
    with pytest.raises(FrozenInstanceError):
        event.max_hp = 200.0