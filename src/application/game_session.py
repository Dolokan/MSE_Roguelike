# src/application/game_session.py
import math
from src.combat.application.services.enemy_spawn_service import EnemySpawnService
from src.combat.domain.model.Player import Player
from src.combat.infrastructure.repositories.in_memory_enemy_repository import EnemyRepository


class GameSession:
    def __init__(
            self,
            player: Player,
            enemy_repository: EnemyRepository,
            enemy_spawn_service: EnemySpawnService,
    ) -> None:
        self.player = player
        self.enemy_repository = enemy_repository
        self.enemy_spawn_service = enemy_spawn_service
        self.is_paused = False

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

        # Update player position
        self.player.move(move_dx, move_dy, dt)

        # Move all active enemies toward the player
        for enemy in self.enemy_repository.find_all_active():
            dir_x = self.player.x - enemy.x
            dir_y = self.player.y - enemy.y
            distance = math.hypot(dir_x, dir_y)
            if distance > 0:
                enemy.move(dir_x / distance, dir_y / distance, dt)