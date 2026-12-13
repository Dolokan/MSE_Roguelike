import pygame
from src.application.game_session import GameSession
from src.ui.asset_manager import ASSETS
from src.ui.enemy_sprite import EnemySprite
from src.ui.hud import HUD
from src.ui.shop_menu import ShopMenu


class LevelView:
    def __init__(self, screen: pygame.Surface, session: GameSession, shop_menu: ShopMenu) -> None:
        self.screen = screen
        self.session = session
        self.shop_menu = shop_menu
        self.hud = HUD(screen)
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

    def _draw_debug_hitboxes(self) -> None:
        # Visualize arena boundary and entity collision boxes when debug mode is active
        size = int(self.session.entity_size)
        min_x, min_y, max_x, max_y = self.session.arena_bounds
        arena_rect = pygame.Rect(
            int(min_x),
            int(min_y),
            int(max_x - min_x + size),
            int(max_y - min_y + size),
        )
        pygame.draw.rect(self.screen, (255, 220, 0), arena_rect, 2)

        player_rect = pygame.Rect(int(self.session.player.x), int(self.session.player.y), size, size)
        pygame.draw.rect(self.screen, (0, 255, 0), player_rect, 2)

        for enemy in self.session.enemy_repository.find_all_active():
            enemy_rect = pygame.Rect(int(enemy.x), int(enemy.y), size, size)
            pygame.draw.rect(self.screen, (255, 50, 50), enemy_rect, 2)

    def render(self, debug_mode: bool = False) -> None:
        # Draw world background
        self.screen.blit(ASSETS["level_background"], (0, 0))

        # Sync and draw enemy sprites
        self._sync_enemy_sprites()
        self.enemy_sprites.update()
        self.enemy_sprites.draw(self.screen)

        # Draw player sprite at current domain coordinates
        player_surface = ASSETS["player_idle"][0][0]
        player_pos = (int(self.session.player.x), int(self.session.player.y))
        self.screen.blit(player_surface, player_pos)

        # Draw world foreground
        self.screen.blit(ASSETS["level_foreground"], (0, 0))

        # Draw debug collision overlays above world layers
        if debug_mode:
            self._draw_debug_hitboxes()

        # Draw HUD bars
        self.hud.display(self.session.player)

        # Render shop overlay on top when session is paused
        if self.session.is_paused:
            self.shop_menu.display()