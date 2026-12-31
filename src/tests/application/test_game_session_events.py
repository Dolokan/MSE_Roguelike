# src/tests/application/test_game_session_events.py

from dataclasses import dataclass
import pytest
from src.application.game_session import GameSession
from src.combat.application.services.enemy_spawn_service import EnemySpawnService
from src.combat.domain.model.Player import Player
from src.combat.domain.services.collision_service import CollisionService
from src.combat.infrastructure.repositories.in_memory_enemy_repository import (
    InMemoryEnemyRepository,
)
from src.combat.infrastructure.repositories.in_memory_weapon_repository import (
    InMemoryWeaponRepository,
)
from src.combat.infrastructure.repositories.in_memory_xp_object_repository import (
    InMemoryXPObjectRepository,
)
from src.progression.domain.events import StatsUpdated, UpgradeSelected
from src.progression.domain.model.inventory import Inventory
from src.progression.domain.model.xp_progression import XPProgression
from src.progression.domain.value_objects.player_stats import PlayerStats
from src.progression.domain.value_objects.upgrade import StatType, Upgrade
from src.combat.domain.model.XPObject import XPObject


@dataclass
class _FakeWeapon:
    weapon_id: int
    base_power: float
    base_fire_rate: float
    power: float
    fire_rate: float

    def update_stats(self, power: float, fire_rate: float) -> None:
        self.power = power
        self.fire_rate = fire_rate


def _create_session() -> GameSession:
    # Wire repositories and services for headless event testing
    enemy_repo = InMemoryEnemyRepository()
    return GameSession(
        player=Player(player_id=1, x=400.0, y=300.0, speed=200.0, hp=100, max_hp=100, armor=0),
        enemy_repository=enemy_repo,
        enemy_spawn_service=EnemySpawnService(enemy_repo),
        weapon_repository=InMemoryWeaponRepository(),
        collision_service=CollisionService(),
        xp_object_repository=InMemoryXPObjectRepository(),
        xp_progression=XPProgression(),
        inventory=Inventory(),
        base_player_stats=PlayerStats(),
    )


def test_handle_upgrade_selected_updates_player_and_returns_stats_updated() -> None:
    # Arrange session and player stat upgrade events
    session = _create_session()
    hp_event = UpgradeSelected(
        player_id=1,
        upgrade_name="Vital_Boost",
        stat_type="MAX_HP",
        modifier=1.2,
    )
    xp_event = UpgradeSelected(
        player_id=1,
        upgrade_name="Fast_Learner",
        stat_type="XP_MULTIPLIER",
        modifier=1.5,
    )

    # Act process both events through GameSession
    hp_result = session.handle_upgrade_selected(hp_event)
    xp_result = session.handle_upgrade_selected(xp_event)

    # Assert returned event and applied player state match recalculated stats
    assert isinstance(hp_result, StatsUpdated)
    assert hp_result.max_hp == pytest.approx(120.0)
    assert session.player.max_hp == pytest.approx(120.0)
    assert xp_result.xp_multiplier == pytest.approx(1.5)
    assert session.current_xp_multiplier == pytest.approx(1.5)


def test_apply_upgrade_routes_through_events_and_updates_weapons() -> None:
    # Arrange session with an equipped fake weapon
    session = _create_session()
    weapon = _FakeWeapon(
        weapon_id=1,
        base_power=20.0,
        base_fire_rate=2.0,
        power=20.0,
        fire_rate=2.0,
    )
    session.weapon_repository.save(weapon)  # type: ignore[arg-type]
    upgrade = Upgrade(name="Sharp_Blade", stat_type=StatType.POWER, modifier=1.2)

    # Act apply upgrade via compatibility method
    session.apply_upgrade(upgrade)

    # Assert inventory persisted upgrade and weapon power scaled accordingly
    assert session.inventory.contains_upgrade(upgrade)
    assert weapon.power == pytest.approx(24.0)


def test_handle_upgrade_selected_rejects_mismatched_player_id() -> None:
    # Arrange event targeting an unrelated player id
    session = _create_session()
    event = UpgradeSelected(
        player_id=99,
        upgrade_name="Vital_Boost",
        stat_type="MAX_HP",
        modifier=1.2,
    )

    # Act and assert error leaves inventory untouched
    with pytest.raises(ValueError):
        session.handle_upgrade_selected(event)
    assert session.inventory.get_upgrades() == []


def test_apply_stats_updated_rejects_mismatched_player_id() -> None:
    # Arrange stats event targeting an unrelated player id
    session = _create_session()
    event = StatsUpdated(
        player_id=99,
        max_hp=200.0,
        armor=5.0,
        xp_multiplier=2.0,
    )

    # Act and assert error leaves player stats untouched
    with pytest.raises(ValueError):
        session.apply_stats_updated(event)
    assert session.player.max_hp == 100

def test_collect_nearby_xp_applies_xp_multiplier_from_stats_updated() -> None:
    # Arrange session with an active XP multiplier upgrade and overlapping XP gem
    session = _create_session()
    xp_event = UpgradeSelected(
        player_id=1,
        upgrade_name="Fast_Learner",
        stat_type="XP_MULTIPLIER",
        modifier=1.5,
    )
    session.handle_upgrade_selected(xp_event)
    xp_gem = XPObject(xp_object_id=1, xp_value=70, x=400.0, y=300.0)
    session.xp_object_repository.save(xp_gem)

    # Act step simulation to collect the XP gem at the player position
    session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    # Assert scaled XP triggers level up with expected remainder and opens shop
    assert xp_gem.is_collected is True
    assert session.xp_progression.level == 2
    assert session.xp_progression.xp == 5
    assert session.is_paused is True