import pytest

from src.combat.domain.model.XPObject import XPObject
from src.combat.infrastructure.repositories.in_memory_xp_object_repository import (
    InMemoryXPObjectRepository,
)


@pytest.fixture
def repo() -> InMemoryXPObjectRepository:
    return InMemoryXPObjectRepository()


@pytest.fixture
def small_xp() -> XPObject:
    return XPObject(xp_object_id=1, xp_value=10, x=10.0, y=20.0)


@pytest.fixture
def large_xp() -> XPObject:
    return XPObject(xp_object_id=2, xp_value=50, x=30.0, y=40.0)


def test_save_and_find_by_id(repo: InMemoryXPObjectRepository, small_xp: XPObject) -> None:
    repo.save(small_xp)

    assert repo.find_by_id(1) == small_xp


def test_find_by_id_returns_none_when_missing(repo: InMemoryXPObjectRepository) -> None:
    assert repo.find_by_id(999) is None


def test_save_overwrites_existing_xp_object(
    repo: InMemoryXPObjectRepository, small_xp: XPObject
) -> None:
    repo.save(small_xp)
    updated_xp = XPObject(xp_object_id=1, xp_value=25, x=15.0, y=25.0)

    repo.save(updated_xp)

    assert repo.find_by_id(1) == updated_xp
    assert repo.find_all_active() == [updated_xp]


def test_find_all_active_excludes_collected_xp_objects(
    repo: InMemoryXPObjectRepository, small_xp: XPObject, large_xp: XPObject
) -> None:
    collected_xp = XPObject(xp_object_id=3, xp_value=100, is_collected=True)
    repo.save(small_xp)
    repo.save(large_xp)
    repo.save(collected_xp)

    assert repo.find_all_active() == [small_xp, large_xp]


def test_remove_deletes_xp_object(repo: InMemoryXPObjectRepository, small_xp: XPObject) -> None:
    repo.save(small_xp)

    repo.remove(1)

    assert repo.find_by_id(1) is None
    assert repo.find_all_active() == []


def test_remove_missing_xp_object_is_noop(repo: InMemoryXPObjectRepository) -> None:
    repo.remove(999)

    assert repo.find_all_active() == []
