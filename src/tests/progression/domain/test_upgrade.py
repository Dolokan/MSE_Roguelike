
import pytest

from src.progression.domain.value_objects.upgrade import Upgrade, StatType


# ---------------------------------------------------------------------------
# 1. Happy-Path Tests
# ---------------------------------------------------------------------------

def test_create_valid_upgrade() -> None:
    upgrade = Upgrade(
        name="DamageBoost",
        stat_type=StatType.POWER,
        modifier=1.5,
    )

    assert upgrade.name == "DamageBoost"
    assert upgrade.stat_type == StatType.POWER
    assert upgrade.modifier == 1.5


@pytest.mark.parametrize(
    ("current_value", "modifier", "expected"),
    [
        (100, 1.5, 150.0),
        (100, 2.0, 200.0),
        (100, 1.25, 125.0),
        (50, 1.5, 75.0),
        (200, 1.0, 200.0),
    ],
)
def test_apply_upgrade_modifier(
    current_value: float,
    modifier: float,
    expected: float,
) -> None:
    upgrade = Upgrade(
        name="DamageBoost",
        stat_type=StatType.POWER,
        modifier=modifier,
    )

    assert upgrade.apply_to(current_value) == expected


# ---------------------------------------------------------------------------
# 2. Edge Cases
# ---------------------------------------------------------------------------

def test_apply_upgrade_to_zero_value() -> None:
    upgrade = Upgrade(
        name="HealthBoost",
        stat_type=StatType.MAX_HP,
        modifier=1.5,
    )

    assert upgrade.apply_to(0) == 0.0


def test_apply_upgrade_with_modifier_one() -> None:
    upgrade = Upgrade(
        name="ArmorBoost",
        stat_type=StatType.ARMOR,
        modifier=1.0,
    )

    assert upgrade.apply_to(100) == 100.0


# ---------------------------------------------------------------------------
# 3. Negative Tests
# ---------------------------------------------------------------------------

def test_create_upgrade_with_invalid_name_raises_value_error() -> None:
    with pytest.raises(ValueError):
        Upgrade(
            name="AB",
            stat_type=StatType.POWER,
            modifier=1.5,
        )


def test_create_upgrade_with_invalid_stat_type_raises_value_error() -> None:
    with pytest.raises(ValueError):
        Upgrade(
            name="DamageBoost",
            stat_type="DAMAGE",
            modifier=1.5,
        )


def test_create_upgrade_with_invalid_modifier_raises_value_error() -> None:
    with pytest.raises(ValueError):
        Upgrade(
            name="DamageBoost",
            stat_type=StatType.POWER,
            modifier=-1.5,
        )


def test_apply_upgrade_to_invalid_value_raises_value_error() -> None:
    upgrade = Upgrade(
        name="DamageBoost",
        stat_type=StatType.POWER,
        modifier=1.5,
    )

    with pytest.raises(ValueError):
        upgrade.apply_to("100")
