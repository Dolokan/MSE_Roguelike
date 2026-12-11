# src/application/game_session.py
import math
from src.combat.application.services.enemy_spawn_service import EnemySpawnService
from src.combat.domain.model.Player import Player
from src.combat.domain.services.collision_service import CollisionService
from src.combat.infrastructure.repositories.in_memory_enemy_repository import EnemyRepository


class GameSession:
    def __init__(
            self,
            player: Player,
            enemy_repository: EnemyRepository,
            enemy_spawn_service: EnemySpawnService,
            collision_service: CollisionService,
    ) -> None:
        self.player = player
        self.enemy_repository = enemy_repository
        self.enemy_spawn_service = enemy_spawn_service
        self.collision_service = collision_service
        self.is_paused = False

        # Auto-spawner configuration
        self.spawn_interval = 3.0
        self.spawn_timer = 0.0
        self.max_active_enemies = 15

        # Walkable arena boundaries for player clamping
        self.arena_bounds = (64.0, 64.0, 1184.0, 624.0)
        # Outer level edges so enemies emerge from underneath foreground trees
        self.spawn_bounds = (0.0, 0.0, 1248.0, 688.0)
        self.entity_size = 32.0

        self.player_invulnerability_timer = 0.0

    def toggle_pause(self) -> None:
        # Toggle paused state for shop overlay or debug shortcut
        self.is_paused = not self.is_paused

    def open_shop(self) -> None:
        # Pause simulation when level-up triggers the upgrade shop
        self.is_paused = True

    def close_shop(self) -> None:
        # Resume simulation after upgrade selection
        self.is_paused = False

    def step(self, dt: float, move_dx: float, move_dy: float) -> None:
        # Halt world simulation while shop menu is open
        if self.is_paused:
            return

        # Advance enemy spawn timer and spawn along arena edges
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer -= self.spawn_interval
            if len(self.enemy_repository.find_all_active()) < self.max_active_enemies:
                self.enemy_spawn_service.spawn_slime_at_arena_edge(self.spawn_bounds)

        # Decrease player invulnerability cooldown
        if self.player_invulnerability_timer > 0.0:
            self.player_invulnerability_timer = max(0.0, self.player_invulnerability_timer - dt)

        # Move player and clamp inside arena bounds
        self.player.move(move_dx, move_dy, dt)
        min_x, min_y, max_x, max_y = self.arena_bounds
        self.player.x = max(min_x, min(self.player.x, max_x))
        self.player.y = max(min_y, min(self.player.y, max_y))

        # Move active enemies and check collisions with player
        for enemy in self.enemy_repository.find_all_active():
            dir_x = self.player.x - enemy.x
            dir_y = self.player.y - enemy.y
            distance = math.hypot(dir_x, dir_y)
            if distance > 8:
                enemy.move(dir_x / distance, dir_y / distance, dt)

            if self._rects_overlap(self.player.x, self.player.y, enemy.x, enemy.y):
                self._on_enemy_hit_player(enemy)

    def _rects_overlap(self, ax: float, ay: float, bx: float, by: float) -> bool:
        # Axis-aligned bounding box overlap check without pygame dependency
        size = self.entity_size
        return ax < bx + size and ax + size > bx and ay < by + size and ay + size > by

    def _on_enemy_hit_player(self, enemy) -> None:
        # Delegate damage calculation to domain service if player is vulnerable
        if self.player_invulnerability_timer > 0.0:
            return

        self.collision_service.process_enemy_player_collision(enemy, self.player)
        self.player_invulnerability_timer = 0.5