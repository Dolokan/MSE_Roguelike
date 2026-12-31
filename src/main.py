# src/main.py

import sys
import pygame
from src.application.game_session import GameSession

from src.combat.application.services.enemy_spawn_service import EnemySpawnService
from src.combat.domain.model.Player import Player
from src.combat.domain.model.Weapon import Weapon
# from src.infrastructure.logging import log_execution
from src.combat.domain.services.collision_service import CollisionService
from src.combat.infrastructure.repositories.in_memory_enemy_repository import InMemoryEnemyRepository
from src.combat.infrastructure.repositories.in_memory_weapon_repository import InMemoryWeaponRepository
from src.combat.infrastructure.repositories.in_memory_xp_object_repository import InMemoryXPObjectRepository
from src.progression.domain.model.inventory import Inventory
from src.progression.domain.model.xp_progression import XPProgression
from src.progression.domain.value_objects.player_stats import PlayerStats
from src.ui.asset_manager import load_assets
from src.ui.debug import debug
from src.ui.game_over_menu import GameOverMenu
from src.ui.level_view import LevelView
from src.ui.shop_menu import ShopMenu


class Game:
    #@log_execution
    def __init__(self) -> None:
        # General pygame setup
        pygame.init()
        self.screen = pygame.display.set_mode((1280, 720))
        pygame.display.set_caption('Team 9: Roguelike Auto Battler')
        self.clock = pygame.time.Clock()
        self.debug_mode = False

        # Load graphic assets into memory
        load_assets()

        # Initialize game session and UI views
        self._reset_game()

    def _quit_game(self) -> None:
        # Cleanly shut down pygame and exit application
        pygame.quit()
        sys.exit()

    def _reset_game(self) -> None:
        # Re-instantiate fresh domain models, repositories, session, and UI views
        player = Player(player_id=1, x=400.0, y=300.0, speed=250.0)
        self.enemy_repo = InMemoryEnemyRepository()
        self.spawn_service = EnemySpawnService(self.enemy_repo)
        self.weapon_repo = InMemoryWeaponRepository()
        self.weapon_repo.save(
            Weapon(weapon_id=1, name="Orbit_Chicken", power=50, range=85, fire_rate=2.0)
        )
        self.collision_service = CollisionService()
        self.xp_object_repository = InMemoryXPObjectRepository()
        self.xp_progression = XPProgression()
        self.session = GameSession(
            player=player,
            enemy_repository=self.enemy_repo,
            enemy_spawn_service=self.spawn_service,
            weapon_repository=self.weapon_repo,
            collision_service=self.collision_service,
            xp_object_repository=self.xp_object_repository,
            xp_progression=self.xp_progression,
            inventory=Inventory(),
            base_player_stats=PlayerStats()
        )

        # Spawn an initial test enemy
        self.spawn_service.spawn_slime_at_arena_edge(self.session.spawn_bounds)

        # Instantiate UI views with callbacks
        self.shop_menu = ShopMenu(
            screen=self.screen,
            on_close=self.session.close_shop,
            on_select_upgrade=self.session.apply_upgrade
        )
        self.game_over_menu = GameOverMenu(
            screen=self.screen,
            on_restart=self._reset_game,
            on_quit=self._quit_game,
        )
        self.level_view = LevelView(
            screen=self.screen,
            session=self.session,
            shop_menu=self.shop_menu,
            game_over_menu=self.game_over_menu,
        )

    def run(self) -> None:
        # Main pygame loop
        while True:
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self._quit_game()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_F2:
                        self.debug_mode = not self.debug_mode
                        print(f"[INFO] Debug Mode: {self.debug_mode}")
                    if event.key == pygame.K_m and not self.session.is_game_over:
                        self.session.toggle_pause()

            # Compute delta time in seconds
            dt = self.clock.tick(60) / 1000.0

            # Route input depending on game over and pause state
            if self.session.is_game_over:
                self.game_over_menu.handle_input(events)
            elif self.session.is_paused:
                self.shop_menu.handle_input(events)
            else:
                keys = pygame.key.get_pressed()
                dx = float((keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT]))
                dy = float((keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP]))
                self.level_view.update_player_direction(dx, dy)
                self.session.step(dt, dx, dy)

            # Render current frame
            self.level_view.render(debug_mode=self.debug_mode)

            if self.debug_mode:
                debug_x = self.screen.get_size()[0] - 100
                debug('fps: ' + str(int(self.clock.get_fps())), debug_x, 20)

            pygame.display.update()


if __name__ == '__main__':
    game = Game()
    game.run()