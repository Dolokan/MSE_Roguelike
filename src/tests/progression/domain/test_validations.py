
import pytest

from src.progression.domain.validations import validate_upgrade_name


# ---------------------------------------------------------------------------
# 1. Happy-Path Tests
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "name",
    [
        "HealthBoost",
        "DamageUp",
        "Speed_Upgrade",
        "Armor-Boost",
        "Upgrade123",
    ],
)
def test_validate_upgrade_name_valid(name: str) -> None:
    assert validate_upgrade_name(name) is True


# ---------------------------------------------------------------------------
# 2. Edge Cases
# ---------------------------------------------------------------------------

def test_validate_upgrade_name_exact_min_length_three() -> None:
    assert validate_upgrade_name("Abc") is True


def test_validate_upgrade_name_exact_max_length_twenty() -> None:
    name_20 = "A" + "b" * 19
    assert len(name_20) == 20
    assert validate_upgrade_name(name_20) is True


# ---------------------------------------------------------------------------
# 3. Negative Tests
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "invalid_name",
    [
        "",
        "Ab",
        "A" + "b" * 20,
        "1Upgrade",
        "_Upgrade",
        "-Upgrade",
        "Health Boost",
        "Damage!",
        "Upgrade@1",
        "Health\n",
    ],
)
def test_validate_upgrade_name_invalid(invalid_name: str) -> None:
    assert validate_upgrade_name(invalid_name) is False
