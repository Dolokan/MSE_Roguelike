import math
from src.application.game_session import GameSession
from src.combat.application.services.enemy_spawn_service import EnemySpawnService
from src.combat.domain.model.Player import Player
from src.combat.domain.model.Weapon import Weapon
from src.combat.domain.model.XPObject import XPObject
from src.combat.domain.services.collision_service import CollisionService
from src.combat.infrastructure.repositories.in_memory_enemy_repository import InMemoryEnemyRepository
from src.combat.infrastructure.repositories.in_memory_weapon_repository import InMemoryWeaponRepository
from src.combat.infrastructure.repositories.in_memory_xp_object_repository import InMemoryXPObjectRepository
from src.progression.domain.model.inventory import Inventory
from src.progression.domain.model.xp_progression import XPProgression
from src.progression.domain.value_objects.player_stats import PlayerStats


def create_test_session(player_x: float = 400.0, player_y: float = 300.0) -> GameSession:
    # Wire domain repositories and services for headless simulation
    player = Player(player_id=1, x=player_x, y=player_y, speed=200.0, hp=100, max_hp=100, armor=0)
    enemy_repo = InMemoryEnemyRepository()
    spawn_service = EnemySpawnService(enemy_repo)
    weapon_repo = InMemoryWeaponRepository()
    collision_service = CollisionService()
    xp_object_repo = InMemoryXPObjectRepository()
    xp_progression = XPProgression()
    return GameSession(
        player=player,
        enemy_repository=enemy_repo,
        enemy_spawn_service=spawn_service,
        weapon_repository=weapon_repo,
        collision_service=collision_service,
        xp_object_repository=xp_object_repo,
        xp_progression=xp_progression,
        inventory=Inventory(),
        base_player_stats=PlayerStats(),
    )


def test_orbiting_weapon_moves_along_circle_around_player() -> None:
    # Arrange player with an orbiting weapon at fixed radius
    session = create_test_session(player_x=400.0, player_y=300.0)
    weapon = Weapon(weapon_id=1, name="Orbit_Chicken", power=25, range=80, fire_rate=2.0)
    session.weapon_repository.save(weapon)

    start_x, start_y = session.get_orbit_weapon_position(weapon)

    # Act advance simulation by several frames
    for _ in range(15):
        session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    end_x, end_y = session.get_orbit_weapon_position(weapon)

    # Assert weapon moved while maintaining constant distance to player
    assert (end_x, end_y) != (start_x, start_y)
    distance_to_player = math.hypot(end_x - session.player.x, end_y - session.player.y)
    assert math.isclose(distance_to_player, weapon.range, rel_tol=1e-5)


def test_orbiting_weapon_defeats_enemy_and_drops_xp_object() -> None:
    # Arrange lethal weapon hitting a slime on its orbit
    session = create_test_session(player_x=400.0, player_y=300.0)
    weapon = Weapon(weapon_id=1, name="Orbit_Chicken", power=50, range=80, fire_rate=2.0)
    session.weapon_repository.save(weapon)
    slime = session.enemy_spawn_service.spawn_slime(x=480.0, y=300.0)

    # Act simulate single frame collision
    session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    # Assert enemy is defeated and an XP gem is dropped at its coordinates
    assert slime.hp == 0
    assert session.enemy_repository.find_all_active() == []
    active_xp = session.xp_object_repository.find_all_active()
    assert len(active_xp) == 1
    assert active_xp[0].x == slime.x
    assert active_xp[0].y == slime.y


def test_collecting_xp_increases_progress_and_triggers_shop_on_level_up() -> None:
    # Arrange active XP gem at player position meeting the level-up threshold
    session = create_test_session(player_x=400.0, player_y=300.0)
    xp_gem = XPObject(xp_object_id=1, xp_value=100, x=400.0, y=300.0)
    session.xp_object_repository.save(xp_gem)

    # Act step simulation to collect the overlapping XP object
    session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    # Assert XP object is collected, player levels up, and upgrade shop pauses session
    assert xp_gem.is_collected is True
    assert session.xp_object_repository.find_all_active() == []
    assert session.xp_progression.level == 2
    assert session.is_paused is True


def test_player_reaching_zero_hp_triggers_game_over_and_halts_simulation() -> None:
    # Arrange fragile player colliding with an enemy
    session = create_test_session(player_x=400.0, player_y=300.0)
    session.player.hp = 5
    session.enemy_spawn_service.spawn_slime(x=400.0, y=300.0)

    # Act step once to take lethal damage, then attempt further movement
    session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)
    assert session.is_game_over is True

    session.step(dt=1.0, move_dx=1.0, move_dy=0.0)

    # Assert player position remains frozen after game over
    assert session.player.x == 400.0


def test_auto_spawner_creates_enemies_over_time() -> None:
    # Arrange session without initial enemies and three second spawn interval
    session = create_test_session(player_x=640.0, player_y=360.0)
    session.spawn_interval = 3.0

    # Act simulate six seconds of gameplay
    # Add one frame extra to account for floating point inaccuracies
    for _ in range(361):
        session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    # Assert two enemies were spawned within spawn bounds
    active_enemies = session.enemy_repository.find_all_active()
    assert len(active_enemies) == 2
    min_x, min_y, max_x, max_y = session.spawn_bounds
    for enemy in active_enemies:
        assert min_x <= enemy.x <= max_x
        assert min_y <= enemy.y <= max_y


def test_auto_spawner_respects_max_active_enemies() -> None:
    # Arrange session with low enemy cap and short spawn interval
    session = create_test_session()
    session.spawn_interval = 1.0
    session.max_active_enemies = 3

    # Act simulate ten seconds of gameplay
    for _ in range(600):
        session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    # Assert active enemy count does not exceed configured cap
    assert len(session.enemy_repository.find_all_active()) == 3


def test_player_movement_is_clamped_to_arena_boundaries() -> None:
    # Arrange session and simulate movement far beyond top-left and bottom-right borders
    session = create_test_session(player_x=100.0, player_y=100.0)
    min_x, min_y, max_x, max_y = session.arena_bounds

    # Act move past top-left boundary
    for _ in range(60):
        session.step(dt=1 / 60, move_dx=-1.0, move_dy=-1.0)

    # Assert player stops at inner tree border
    assert session.player.x == min_x
    assert session.player.y == min_y

    # Act move past bottom-right boundary
    for _ in range(600):
        session.step(dt=1 / 60, move_dx=1.0, move_dy=1.0)

    # Assert player stops at opposite inner tree border
    assert session.player.x == max_x
    assert session.player.y == max_y


def test_enemy_chases_player_and_damages_on_collision_with_cooldown() -> None:
    # Arrange player and nearby slime enemy
    session = create_test_session(player_x=400.0, player_y=300.0)
    slime = session.enemy_spawn_service.spawn_slime(x=440.0, y=300.0)

    # Act simulate 15 frames so slime closes distance and collides
    for _ in range(15):
        session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    # Assert player took damage exactly once due to invulnerability cooldown
    assert session.player.hp == 100 - slime.power
    assert session.player_invulnerability_timer > 0.0


def test_player_takes_second_hit_after_invulnerability_expires() -> None:
    # Arrange overlapping player and slime
    session = create_test_session(player_x=400.0, player_y=300.0)
    slime = session.enemy_spawn_service.spawn_slime(x=400.0, y=300.0)

    # Act simulate 45 frames exceeding the invulnerability timer
    for _ in range(45):
        session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    # Assert two distinct hits were registered
    assert session.player.hp == 100 - (2 * slime.power)


def test_paused_session_freezes_movement_and_collisions() -> None:
    # Arrange overlapping player and slime while shop menu pauses the game
    session = create_test_session(player_x=400.0, player_y=300.0)
    session.enemy_spawn_service.spawn_slime(x=400.0, y=300.0)
    session.open_shop()

    # Act advance simulation while paused
    for _ in range(30):
        session.step(dt=1 / 60, move_dx=1.0, move_dy=0.0)

    # Assert neither position nor health changed during pause
    assert session.player.x == 400.0
    assert session.player.hp == 100

def test_collecting_multiple_xp_gems_aggregates_total_xp() -> None:
    # Arrange two overlapping XP gems whose combined value triggers a level-up
    session = create_test_session(player_x=400.0, player_y=300.0)
    first_gem = XPObject(xp_object_id=1, xp_value=60, x=400.0, y=300.0)
    second_gem = XPObject(xp_object_id=2, xp_value=60, x=405.0, y=305.0)
    session.xp_object_repository.save(first_gem)
    session.xp_object_repository.save(second_gem)

    # Act step simulation to filter and aggregate both gems in one frame
    session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    # Assert both gems are collected and remainder XP carries over cleanly
    assert first_gem.is_collected is True
    assert second_gem.is_collected is True
    assert session.xp_progression.level == 2
    assert session.xp_progression.xp == 20
    assert session.is_paused is True