# src\ui\level_view.py
import pygame
from src.application.game_session import GameSession
from src.ui.asset_manager import ASSETS
from src.ui.enemy_sprite import EnemySprite
from src.ui.shop_menu import ShopMenu


class LevelView:
    def __init__(self, screen: pygame.Surface, session: GameSession, shop_menu: ShopMenu) -> None:
        self.screen = screen
        self.session = session
        self.shop_menu = shop_menu
        self.enemy_sprites = pygame.sprite.Group()

    def _sync_enemy_sprites(self) -> None:
        # Retrieve active enemies from domain repository
        active_enemies = self.session.enemy_repository.find_all_active()
        active_ids = {enemy.enemy_id for enemy in active_enemies}

        # Remove sprites whose domain enemy is no longer active
        for sprite in list(self.enemy_sprites):
            if sprite.enemy.enemy_id not in active_ids:
                sprite.kill()

        # Create sprites for newly spawned domain enemies
        existing_ids = {sprite.enemy.enemy_id for sprite in self.enemy_sprites}
        for enemy in active_enemies:
            if enemy.enemy_id not in existing_ids:
                self.enemy_sprites.add(EnemySprite(enemy))

    def render(self) -> None:
        # Draw world background
        self.screen.fill('#71DDEE')
        self.screen.blit(ASSETS['level_background'], (0,0))

        # Sync and draw enemy sprites
        self._sync_enemy_sprites()
        self.enemy_sprites.update()
        self.enemy_sprites.draw(self.screen)

        # Draw player sprite at current domain coordinates
        player_surface = ASSETS['player_idle'][0][0]
        player_pos = (int(self.session.player.x), int(self.session.player.y))
        self.screen.blit(player_surface, player_pos)

        # Draw world foreground
        self.screen.blit(ASSETS['level_foreground'], (0,0))

        # Render shop overlay on top when session is paused
        if self.session.is_paused:
            self.shop_menu.display()