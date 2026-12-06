# src/tests/combat/domain/test_enemy.py

import pytest

from src.combat.domain.model.Enemy import Enemy


@pytest.fixture
def default_enemy() -> Enemy:
    """Return an Enemy instance with default attribute values."""
    return Enemy(
        enemy_id=1,
        name="Goblin",
        power=10,
        hp=50,
        max_hp=50,
        speed=80.0,
    )


@pytest.fixture
def boss_enemy() -> Enemy:
    """Return a stronger Enemy instance with custom attribute values."""
    return Enemy(
        enemy_id=2,
        name="Orc Warlord",
        power=35,
        hp=200,
        max_hp=250,
        speed=65.5,
    )


# ---------------------------------------------------------------------------
# 1. Happy-Path Tests
# ---------------------------------------------------------------------------


def test_enemy_initialization_with_defaults() -> None:
    enemy = Enemy(enemy_id=1, name="Slime", power=5)

    assert enemy.enemy_id == 1
    assert enemy.name == "Slime"
    assert enemy.power == 5
    assert enemy.hp > 0
    assert enemy.max_hp > 0
    assert enemy.hp <= enemy.max_hp
    assert enemy.speed > 0.0


def test_enemy_initialization_with_custom_values(boss_enemy: Enemy) -> None:
    assert boss_enemy.enemy_id == 2
    assert boss_enemy.name == "Orc Warlord"
    assert boss_enemy.power == 35
    assert boss_enemy.hp == 200
    assert boss_enemy.max_hp == 250
    assert boss_enemy.speed == 65.5


def test_take_damage_reduces_hp_without_dying(default_enemy: Enemy) -> None:
    died = default_enemy.take_damage(20)

    assert died is False
    assert default_enemy.hp == 30


# ---------------------------------------------------------------------------
# 2. Edge Cases (Grenzfälle)
# ---------------------------------------------------------------------------


def test_take_damage_exact_hp_kills_enemy(default_enemy: Enemy) -> None:
    died = default_enemy.take_damage(50)

    assert died is True
    assert default_enemy.hp == 0


def test_take_overkill_damage_clamps_hp_to_zero(default_enemy: Enemy) -> None:
    died = default_enemy.take_damage(500)

    assert died is True
    assert default_enemy.hp == 0


@pytest.mark.parametrize("invalid_power", [0, -1, -5])
def test_enemy_initialization_with_non_positive_power_raises_value_error(
    invalid_power: int,
) -> None:
    with pytest.raises(ValueError):
        Enemy(enemy_id=1, name="Goblin", power=invalid_power, hp=50, max_hp=50, speed=80.0)


@pytest.mark.parametrize("invalid_hp", [-1, -10])
def test_enemy_initialization_with_negative_hp_raises_value_error(
    invalid_hp: int,
) -> None:
    with pytest.raises(ValueError):
        Enemy(enemy_id=1, name="Goblin", power=10, hp=invalid_hp, max_hp=50, speed=80.0)


def test_enemy_initialization_with_hp_exceeding_max_hp_raises_value_error() -> None:
    with pytest.raises(ValueError):
        Enemy(enemy_id=1, name="Goblin", power=10, hp=60, max_hp=50, speed=80.0)


@pytest.mark.parametrize("invalid_max_hp", [0, -1, -10])
def test_enemy_initialization_with_non_positive_max_hp_raises_value_error(
    invalid_max_hp: int,
) -> None:
    with pytest.raises(ValueError):
        Enemy(enemy_id=1, name="Goblin", power=10, hp=0, max_hp=invalid_max_hp, speed=80.0)


@pytest.mark.parametrize("invalid_speed", [0.0, -0.1, -10.0])
def test_enemy_initialization_with_non_positive_speed_raises_value_error(
    invalid_speed: float,
) -> None:
    with pytest.raises(ValueError):
        Enemy(enemy_id=1, name="Goblin", power=10, hp=50, max_hp=50, speed=invalid_speed)


@pytest.mark.parametrize("negative_damage", [-1, -25])
def test_take_damage_negative_raises_value_error(
    default_enemy: Enemy, negative_damage: int
) -> None:
    with pytest.raises(ValueError):
        default_enemy.take_damage(negative_damage)
