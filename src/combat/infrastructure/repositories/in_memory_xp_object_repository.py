# src\combat\infrastructure\repositories\in_memory_xp_object_repository.py
from typing import Protocol

from src.combat.domain.model.XPObject import XPObject


class XPObjectRepository(Protocol):
    """Repository interface for XPObject aggregates."""

    def save(self, xp_object: XPObject) -> None: ...

    def find_by_id(self, xp_object_id: int) -> XPObject | None: ...

    def find_all_active(self) -> list[XPObject]: ...

    def remove(self, xp_object_id: int) -> None: ...


class InMemoryXPObjectRepository:
    """In-memory implementation of XPObjectRepository."""

    def __init__(self) -> None:
        self._xp_objects: dict[int, XPObject] = {}

    def save(self, xp_object: XPObject) -> None:
        self._xp_objects[xp_object.xp_object_id] = xp_object

    def find_by_id(self, xp_object_id: int) -> XPObject | None:
        return self._xp_objects.get(xp_object_id)

    def find_all_active(self) -> list[XPObject]:
        return [xp for xp in self._xp_objects.values() if not xp.is_collected]

    def remove(self, xp_object_id: int) -> None:
        self._xp_objects.pop(xp_object_id, None)
