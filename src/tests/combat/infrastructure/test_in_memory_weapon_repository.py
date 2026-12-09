import pytest

from src.combat.domain.model.Weapon import Weapon
from src.combat.infrastructure.repositories.in_memory_weapon_repository import (
    InMemoryWeaponRepository,
)


@pytest.fixture
def repo() -> InMemoryWeaponRepository:
    return InMemoryWeaponRepository()


@pytest.fixture
def sword() -> Weapon:
    return Weapon(weapon_id=1, name="Iron Sword", power=25, range=50)


@pytest.fixture
def staff() -> Weapon:
    return Weapon(weapon_id=2, name="Fire Staff", power=40, range=200, attack_cooldown=1.0)


def test_save_and_find_by_id(repo: InMemoryWeaponRepository, sword: Weapon) -> None:
    repo.save(sword)

    assert repo.find_by_id(1) == sword


def test_find_by_id_returns_none_when_missing(repo: InMemoryWeaponRepository) -> None:
    assert repo.find_by_id(999) is None


def test_save_overwrites_existing_weapon(repo: InMemoryWeaponRepository, sword: Weapon) -> None:
    repo.save(sword)
    upgraded_sword = Weapon(weapon_id=1, name="Steel Sword", power=45, range=60)

    repo.save(upgraded_sword)

    assert repo.find_by_id(1) == upgraded_sword
    assert repo.find_all() == [upgraded_sword]


def test_find_all_returns_all_saved_weapons(
    repo: InMemoryWeaponRepository, sword: Weapon, staff: Weapon
) -> None:
    assert repo.find_all() == []

    repo.save(sword)
    repo.save(staff)

    assert repo.find_all() == [sword, staff]


def test_remove_deletes_weapon(repo: InMemoryWeaponRepository, sword: Weapon) -> None:
    repo.save(sword)

    repo.remove(1)

    assert repo.find_by_id(1) is None
    assert repo.find_all() == []


def test_remove_missing_weapon_is_noop(repo: InMemoryWeaponRepository) -> None:
    repo.remove(999)

    assert repo.find_all() == []
