# src/tests/combat/domain/test_weapon.py

import pytest

from src.combat.domain.model.Weapon import Weapon


@pytest.fixture
def default_weapon() -> Weapon:
    """Return a Weapon instance with default cooldown values."""
    return Weapon(
        weapon_id=1,
        name="Iron Sword",
        power=25,
        range=50,
    )


@pytest.fixture
def cooling_weapon() -> Weapon:
    """Return a Weapon instance currently on cooldown."""
    return Weapon(
        weapon_id=2,
        name="Fire Staff",
        power=40,
        range=200,
        attack_cooldown=1.0,
        cooldown_remaining=0.6,
    )


# ---------------------------------------------------------------------------
# 1. Happy-Path Tests
# ---------------------------------------------------------------------------


def test_weapon_initialization_with_defaults(default_weapon: Weapon) -> None:
    assert default_weapon.weapon_id == 1
    assert default_weapon.name == "Iron Sword"
    assert default_weapon.power == 25
    assert default_weapon.range == 50
    assert default_weapon.attack_cooldown == 0.5
    assert default_weapon.cooldown_remaining == 0.0


def test_weapon_initialization_with_custom_values(cooling_weapon: Weapon) -> None:
    assert cooling_weapon.weapon_id == 2
    assert cooling_weapon.name == "Fire Staff"
    assert cooling_weapon.power == 40
    assert cooling_weapon.range == 200
    assert cooling_weapon.attack_cooldown == 1.0
    assert cooling_weapon.cooldown_remaining == 0.6


def test_attack_when_ready_sets_cooldown_remaining(default_weapon: Weapon) -> None:
    default_weapon.attack()

    assert default_weapon.cooldown_remaining == default_weapon.attack_cooldown


def test_update_cooldown_until_attack_can_be_triggered(cooling_weapon: Weapon) -> None:
    cooling_weapon.update_cooldown(0.4)
    assert cooling_weapon.cooldown_remaining == pytest.approx(0.2)

    cooling_weapon.update_cooldown(0.2)
    assert cooling_weapon.cooldown_remaining == 0.0

    cooling_weapon.attack()
    assert cooling_weapon.cooldown_remaining == cooling_weapon.attack_cooldown


@pytest.mark.parametrize("dt", [0.6, 0.75, 2.0])
def test_update_cooldown_greater_or_equal_clamps_to_zero(
    cooling_weapon: Weapon, dt: float
) -> None:
    cooling_weapon.update_cooldown(dt)

    assert cooling_weapon.cooldown_remaining == 0.0


def test_reset_cooldown_sets_remaining_to_zero(cooling_weapon: Weapon) -> None:
    assert cooling_weapon.cooldown_remaining > 0.0

    cooling_weapon.reset_cooldown()

    assert cooling_weapon.cooldown_remaining == 0.0


# ---------------------------------------------------------------------------
# 2. Edge Cases (Grenzfälle)
# ---------------------------------------------------------------------------


def test_attack_while_on_cooldown_raises_runtime_error_and_keeps_cooldown(
    cooling_weapon: Weapon,
) -> None:
    initial_cooldown = cooling_weapon.cooldown_remaining

    with pytest.raises(RuntimeError):
        cooling_weapon.attack()

    assert cooling_weapon.cooldown_remaining == initial_cooldown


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


@pytest.mark.parametrize("invalid_cooldown_remaining", [-0.01, -1.0])
def test_weapon_initialization_with_negative_cooldown_remaining_raises_value_error(
    invalid_cooldown_remaining: float,
) -> None:
    with pytest.raises(ValueError):
        Weapon(
            weapon_id=1,
            name="Iron Sword",
            power=25,
            range=50,
            cooldown_remaining=invalid_cooldown_remaining,
        )


@pytest.mark.parametrize("invalid_attack_cooldown", [0.0, -0.5, -1.0])
def test_weapon_initialization_with_non_positive_attack_cooldown_raises_value_error(
    invalid_attack_cooldown: float,
) -> None:
    with pytest.raises(ValueError):
        Weapon(
            weapon_id=1,
            name="Iron Sword",
            power=25,
            range=50,
            attack_cooldown=invalid_attack_cooldown,
        )


def test_update_cooldown_with_large_dt_clamps_to_zero(cooling_weapon: Weapon) -> None:
    cooling_weapon.update_cooldown(1000.0)

    assert cooling_weapon.cooldown_remaining == 0.0


def test_update_cooldown_when_already_zero_stays_zero(default_weapon: Weapon) -> None:
    assert default_weapon.cooldown_remaining == 0.0

    default_weapon.update_cooldown(0.5)

    assert default_weapon.cooldown_remaining == 0.0


@pytest.mark.parametrize("negative_dt", [-0.01, -1.0])
def test_update_cooldown_with_negative_dt_raises_value_error(
    cooling_weapon: Weapon, negative_dt: float
) -> None:
    with pytest.raises(ValueError):
        cooling_weapon.update_cooldown(negative_dt)
