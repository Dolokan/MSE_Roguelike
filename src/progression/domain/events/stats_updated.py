# src/progression/domain/events/stats_updated.py

from dataclasses import dataclass


@dataclass(frozen=True)
class StatsUpdated:
    # Emitted after inventory recalculates total player stats for combat
    player_id: int
    max_hp: float
    armor: float
    xp_multiplier: float