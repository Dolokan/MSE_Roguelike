# src/progression/domain/validations.py
import re

UPGRADE_NAME_REGEX = r"^[a-zA-Z][a-zA-Z0-9_-]{2,19}$"

_UPGRADE_NAME_PATTERN = re.compile(UPGRADE_NAME_REGEX)


def validate_upgrade_name(name: str) -> bool:
    """Validate that an upgrade name is 3-20 chars, starts with a letter, and uses allowed chars."""
    if not isinstance(name, str) or "\n" in name:
        return False

    return bool(_UPGRADE_NAME_PATTERN.fullmatch(name))