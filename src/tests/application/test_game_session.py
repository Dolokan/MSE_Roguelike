# src\tests\combat\domain\test_game_session.py
import math
from src.application.game_session import GameSession
from src.combat.application.services.enemy_spawn_service import EnemySpawnService
from src.combat.domain.model.Player import Player
from src.combat.domain.model.Weapon import Weapon
from src.combat.domain.services.collision_service import CollisionService
from src.combat.infrastructure.repositories.in_memory_enemy_repository import InMemoryEnemyRepository
from src.combat.infrastructure.repositories.in_memory_weapon_repository import InMemoryWeaponRepository


def create_test_session(player_x: float = 400.0, player_y: float = 300.0) -> GameSession:
    # Wire domain repositories and services for headless simulation
    player = Player(player_id=1, x=player_x, y=player_y, speed=200.0, hp=100, max_hp=100, armor=0)
    enemy_repo = InMemoryEnemyRepository()
    spawn_service = EnemySpawnService(enemy_repo)
    weapon_repo = InMemoryWeaponRepository()
    collision_service = CollisionService()
    return GameSession(
        player=player,
        enemy_repository=enemy_repo,
        enemy_spawn_service=spawn_service,
        weapon_repository=weapon_repo,
        collision_service=collision_service,
    )


def test_orbiting_weapon_moves_along_circle_around_player() -> None:
    # Arrange player with an orbiting weapon at fixed radius
    session = create_test_session(player_x=400.0, player_y=300.0)
    weapon = Weapon(weapon_id=1, name="Orbit_Chicken", power=25, range=80, attack_cooldown=0.5)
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


def test_orbiting_weapon_defeats_enemy_and_removes_from_active_list() -> None:
    # Arrange lethal weapon hitting a slime on its orbit
    session = create_test_session(player_x=400.0, player_y=300.0)
    weapon = Weapon(weapon_id=1, name="Orbit_Chicken", power=50, range=80, attack_cooldown=0.5)
    session.weapon_repository.save(weapon)
    slime = session.enemy_spawn_service.spawn_slime(x=480.0, y=300.0)

    # Act simulate single frame collision
    session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    # Assert enemy hp drops to zero and repository no longer lists it as active
    assert slime.hp == 0
    assert session.enemy_repository.find_all_active() == []


def test_auto_spawner_creates_enemies_over_time() -> None:
    # Arrange session without initial enemies and three second spawn interval
    session = create_test_session(player_x=640.0, player_y=360.0)
    session.spawn_interval = 3.0

    # Act simulate six seconds of gameplay
    # Add one frame extra to account for floating point inaccuracies
    for _ in range(361):
        session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    # Assert two enemies were spawned within arena bounds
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

    # Act simulate 15 frames (0.25s) so slime closes distance and collides
    for _ in range(15):
        session.step(dt=1 / 60, move_dx=0.0, move_dy=0.0)

    # Assert player took damage exactly once due to invulnerability cooldown
    assert session.player.hp == 100 - slime.power
    assert session.player_invulnerability_timer > 0.0


def test_player_takes_second_hit_after_invulnerability_expires() -> None:
    # Arrange overlapping player and slime
    session = create_test_session(player_x=400.0, player_y=300.0)
    slime = session.enemy_spawn_service.spawn_slime(x=400.0, y=300.0)

    # Act simulate 45 frames (0.75s > 0.5s invulnerability timer)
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