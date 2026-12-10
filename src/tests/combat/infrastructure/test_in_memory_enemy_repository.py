import pytest

from src.combat.domain.model.Enemy import Enemy
from src.combat.infrastructure.repositories.in_memory_enemy_repository import (
    InMemoryEnemyRepository,
)


@pytest.fixture
def repo() -> InMemoryEnemyRepository:
    return InMemoryEnemyRepository()


@pytest.fixture
def goblin() -> Enemy:
    return Enemy(enemy_id=1, name="Goblin", hp=50, max_hp=50, power=10, speed=80.0)


@pytest.fixture
def orc() -> Enemy:
    return Enemy(enemy_id=2, name="Orc", hp=120, max_hp=120, power=25, speed=60.0)


def test_save_and_find_by_id(repo: InMemoryEnemyRepository, goblin: Enemy) -> None:
    repo.save(goblin)

    assert repo.find_by_id(1) == goblin


def test_find_by_id_returns_none_when_missing(repo: InMemoryEnemyRepository) -> None:
    assert repo.find_by_id(999) is None


def test_save_overwrites_existing_enemy(repo: InMemoryEnemyRepository, goblin: Enemy) -> None:
    repo.save(goblin)
    updated_goblin = Enemy(enemy_id=1, name="Goblin Chief", hp=80, max_hp=80, power=18, speed=90.0)

    repo.save(updated_goblin)

    assert repo.find_by_id(1) == updated_goblin
    assert len(repo.find_all_active()) == 1


def test_find_all_active_excludes_dead_enemies(
    repo: InMemoryEnemyRepository, goblin: Enemy, orc: Enemy
) -> None:
    dead_slime = Enemy(enemy_id=3, name="Slime", hp=0, max_hp=20, power=5, speed=50.0)
    repo.save(goblin)
    repo.save(orc)
    repo.save(dead_slime)

    active = repo.find_all_active()

    assert active == [goblin, orc]


def test_remove_deletes_enemy(repo: InMemoryEnemyRepository, goblin: Enemy) -> None:
    repo.save(goblin)

    repo.remove(1)

    assert repo.find_by_id(1) is None
    assert repo.find_all_active() == []


def test_remove_missing_enemy_is_noop(repo: InMemoryEnemyRepository) -> None:
    repo.remove(999)

    assert repo.find_all_active() == []
