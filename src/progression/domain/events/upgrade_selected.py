from dataclasses import dataclass


@dataclass(frozen=True)
class UpgradeSelected:
    # Emitted when the player picks an upgrade option in the shop
    player_id: int
    upgrade_name: str
    stat_type: str
    modifier: float