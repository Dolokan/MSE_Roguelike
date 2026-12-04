# src/tests/combat/domain/test_xpobject.py

import pytest

from src.combat.domain.model.XPObject import XPObject


@pytest.fixture
def default_xp_object() -> XPObject:
    """Return an XPObject instance with default position and collection state."""
    return XPObject(xp_object_id=1, xp_value=15)


@pytest.fixture
def positioned_xp_object() -> XPObject:
    """Return an XPObject instance with custom coordinates."""
    return XPObject(
        xp_object_id=2,
        xp_value=50,
        x=120.5,
        y=340.25,
        is_collected=False,
    )


# ---------------------------------------------------------------------------
# 1. Happy-Path Tests
# ---------------------------------------------------------------------------


def test_xp_object_initialization_with_defaults(default_xp_object: XPObject) -> None:
    assert default_xp_object.xp_object_id == 1
    assert default_xp_object.xp_value == 15
    assert default_xp_object.x == 0.0
    assert default_xp_object.y == 0.0
    assert default_xp_object.is_collected is False


def test_xp_object_initialization_with_custom_values(
    positioned_xp_object: XPObject,
) -> None:
    assert positioned_xp_object.xp_object_id == 2
    assert positioned_xp_object.xp_value == 50
    assert positioned_xp_object.x == 120.5
    assert positioned_xp_object.y == 340.25
    assert positioned_xp_object.is_collected is False


def test_collect_sets_is_collected_to_true(default_xp_object: XPObject) -> None:
    assert default_xp_object.is_collected is False

    default_xp_object.collect()

    assert default_xp_object.is_collected is True


# ---------------------------------------------------------------------------
# 2. Edge Cases (Grenzfälle)
# ---------------------------------------------------------------------------

def test_collect_already_collected_object_raises_value_error(
    default_xp_object: XPObject,
) -> None:
    default_xp_object.collect()

    with pytest.raises(ValueError):
        default_xp_object.collect()


def test_collect_when_initialized_collected_raises_value_error() -> None:
    xp_obj = XPObject(xp_object_id=4, xp_value=20, is_collected=True)

    with pytest.raises(ValueError):
        xp_obj.collect()


@pytest.mark.parametrize("invalid_xp_value", [-1, -10, -100])
def test_xp_object_initialization_with_negative_xp_value_raises_value_error(
    invalid_xp_value: int,
) -> None:
    with pytest.raises(ValueError):
        XPObject(xp_object_id=1, xp_value=invalid_xp_value)
