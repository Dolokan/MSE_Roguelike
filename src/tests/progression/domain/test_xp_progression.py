
import pytest

from src.progression.domain.model.xp_progression import (
    XPProgression,
    PlayerLeveledUp,
)


# ---------------------------------------------------------------------------
# 1. Happy-Path Tests
# ---------------------------------------------------------------------------

def test_add_xp() -> None:
    progression = XPProgression()

    events = progression.add_xp(50)

    assert progression.xp == 50
    assert progression.level == 1
    assert events == []


def test_player_levels_up_at_threshold() -> None:
    progression = XPProgression()

    events = progression.add_xp(100)

    assert progression.level == 2
    assert progression.xp == 0
    assert len(events) == 1


def test_player_does_not_level_up_below_threshold() -> None:
    progression = XPProgression()

    events = progression.add_xp(99)

    assert progression.level == 1
    assert progression.xp == 99
    assert events == []


def test_multiple_level_ups() -> None:
    progression = XPProgression()

    events = progression.add_xp(250)

    assert progression.level == 3
    assert progression.xp == 50
    assert len(events) == 2


def test_level_up_emits_event() -> None:
    progression = XPProgression()

    events = progression.add_xp(100)

    assert events == [
        PlayerLeveledUp(new_level=2)
    ]


# ---------------------------------------------------------------------------
# 2. Edge Cases
# ---------------------------------------------------------------------------

def test_xp_from_multiple_additions_is_accumulated() -> None:
    progression = XPProgression()

    progression.add_xp(40)
    events = progression.add_xp(60)

    assert progression.level == 2
    assert progression.xp == 0
    assert len(events) == 1


def test_zero_xp_does_not_change_progression() -> None:
    progression = XPProgression()

    events = progression.add_xp(0)

    assert progression.level == 1
    assert progression.xp == 0
    assert events == []


# ---------------------------------------------------------------------------
# 3. Negative Tests
# ---------------------------------------------------------------------------

def test_add_negative_xp_raises_value_error() -> None:
    progression = XPProgression()

    with pytest.raises(ValueError):
        progression.add_xp(-10)


def test_add_non_integer_xp_raises_value_error() -> None:
    progression = XPProgression()

    with pytest.raises(ValueError):
        progression.add_xp(10.5)


def test_create_progression_with_invalid_level_raises_value_error() -> None:
    with pytest.raises(ValueError):
        XPProgression(level=0)


def test_create_progression_with_invalid_threshold_raises_value_error() -> None:
    with pytest.raises(ValueError):
        XPProgression(xp_threshold=0)
