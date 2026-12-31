# src/tests/combat/domain/test_weapon.py

import pytest

from src.combat.domain.model.Weapon import Weapon


@pytest.fixture
def default_weapon() -> Weapon:
    """Return a Weapon instance with default fire_rate."""
    return Weapon(
        weapon_id=1,
        name="Iron Sword",
        power=25,
        range=50,
    )


@pytest.fixture
def custom_weapon() -> Weapon:
    """Return a Weapon instance with custom fire_rate."""
    return Weapon(
        weapon_id=2,
        name="Fire Staff",
        power=40,
        range=200,
        fire_rate=1.0,
    )


# ---------------------------------------------------------------------------
# 1. Happy-Path Tests
# ---------------------------------------------------------------------------


def test_weapon_initialization_with_defaults(default_weapon: Weapon) -> None:
    assert default_weapon.weapon_id == 1
    assert default_weapon.name == "Iron Sword"
    assert default_weapon.power == 25
    assert default_weapon.range == 50
    assert default_weapon.fire_rate == 2.0
    assert default_weapon.base_power == 25
    assert default_weapon.base_fire_rate == 2.0


def test_weapon_initialization_with_custom_values(custom_weapon: Weapon) -> None:
    assert custom_weapon.weapon_id == 2
    assert custom_weapon.name == "Fire Staff"
    assert custom_weapon.power == 40
    assert custom_weapon.range == 200
    assert custom_weapon.fire_rate == 1.0
    assert custom_weapon.base_power == 40
    assert custom_weapon.base_fire_rate == 1.0


def test_update_stats_updates_current_stats_without_changing_base_stats(
    default_weapon: Weapon,
) -> None:
    default_weapon.update_stats(power=37.5, fire_rate=2.5)

    assert default_weapon.power == 37.5
    assert default_weapon.fire_rate == 2.5
    assert default_weapon.base_power == 25
    assert default_weapon.base_fire_rate == 2.0


@pytest.mark.parametrize(("power", "fire_rate"), [(0, 1.0), (-5, 1.0), (10, 0.0), (10, -1.0)])
def test_update_stats_with_non_positive_values_raises_value_error(
    default_weapon: Weapon, power: float, fire_rate: float
) -> None:
    with pytest.raises(ValueError):
        default_weapon.update_stats(power=power, fire_rate=fire_rate)


# ---------------------------------------------------------------------------
# 2. Edge Cases (Grenzfälle)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("invalid_power", [0, -1, -5])
def test_weapon_initialization_with_non_positive_power_raises_value_error(
    invalid_power: int,
) -> None:
    with pytest.raises(ValueError):
        Weapon(weapon_id=1, name="Broken Sword", power=invalid_power, range=50)


@pytest.mark.parametrize("invalid_range", [0, -1, -10])
def test_weapon_initialization_with_non_positive_range_raises_value_error(
    invalid_range: int,
) -> None:
    with pytest.raises(ValueError):
        Weapon(weapon_id=1, name="Short Dagger", power=10, range=invalid_range)


@pytest.mark.parametrize("invalid_fire_rate", [0.0, -0.5, -1.0])
def test_weapon_initialization_with_non_positive_fire_rate_raises_value_error(
    invalid_fire_rate: float,
) -> None:
    with pytest.raises(ValueError):
        Weapon(
            weapon_id=1,
            name="Iron Sword",
            power=25,
            range=50,
            fire_rate=invalid_fire_rate,
        )


@pytest.mark.parametrize("invalid_name", ["", "A" * 21])
def test_weapon_initialization_with_invalid_name_raises_value_error(
    invalid_name: str,
) -> None:
    with pytest.raises(ValueError):
        Weapon(weapon_id=1, name=invalid_name, power=25, range=50)
