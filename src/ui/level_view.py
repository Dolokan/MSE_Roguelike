# src\ui\level_view.py

import pygame
from src.application.game_session import GameSession
from src.ui.asset_manager import ASSETS
from src.ui.enemy_sprite import EnemySprite
from src.ui.game_over_menu import GameOverMenu
from src.ui.hud import HUD
from src.ui.player_sprite import PlayerSprite
from src.ui.shop_menu import ShopMenu
from src.ui.weapon_sprite import WeaponSprite
from src.ui.xp_object_sprite import XPObjectSprite


class LevelView:
    def __init__(self, screen: pygame.Surface, session: GameSession, shop_menu: ShopMenu, game_over_menu: GameOverMenu) -> None:
        self.screen = screen
        self.session = session
        self.shop_menu = shop_menu
        self.game_over_menu = game_over_menu
        self.hud = HUD(screen)
        self.player_sprite = PlayerSprite(session.player)
        self.enemy_sprites = pygame.sprite.Group()
        self.weapon_sprites: dict[int, WeaponSprite] = {}
        self.xp_sprites = pygame.sprite.Group()

    def update_player_direction(self, move_dx: float, move_dy: float) -> None:
        # Forward movement input vector to player sprite animation controller
        self.player_sprite.update_state(move_dx, move_dy)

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

    def _sync_and_draw_weapons(self) -> None:
        # Sync weapon sprites with orbiting weapon positions from session
        orbit_positions = self.session.get_orbit_weapon_positions()
        active_weapon_ids = {weapon.weapon_id for weapon, _, _ in orbit_positions}

        for weapon_id in list(self.weapon_sprites.keys()):
            if weapon_id not in active_weapon_ids:
                del self.weapon_sprites[weapon_id]

        for weapon, wx, wy in orbit_positions:
            if weapon.weapon_id not in self.weapon_sprites:
                self.weapon_sprites[weapon.weapon_id] = WeaponSprite()
            sprite = self.weapon_sprites[weapon.weapon_id]
            sprite.update_position(wx, wy)
            self.screen.blit(sprite.image, sprite.rect)

    def _sync_and_draw_xp_objects(self) -> None:
        # Sync XP gem sprites with active XP objects in repository
        active_xp = self.session.xp_object_repository.find_all_active()
        active_ids = {xp.xp_object_id for xp in active_xp}

        for sprite in list(self.xp_sprites):
            if sprite.xp_object.xp_object_id not in active_ids:
                sprite.kill()

        existing_ids = {sprite.xp_object.xp_object_id for sprite in self.xp_sprites}
        for xp_obj in active_xp:
            if xp_obj.xp_object_id not in existing_ids:
                self.xp_sprites.add(XPObjectSprite(xp_obj))

        self.xp_sprites.draw(self.screen)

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

        for _, wx, wy in self.session.get_orbit_weapon_positions():
            weapon_rect = pygame.Rect(int(wx), int(wy), size, size)
            pygame.draw.rect(self.screen, (50, 150, 255), weapon_rect, 2)

    def render(self, debug_mode: bool = False) -> None:
        # Draw world background
        self.screen.blit(ASSETS["level_background"], (0, 0))

        # Objects on floor
        self._sync_and_draw_xp_objects()

        # Sync and draw enemy sprites
        self._sync_enemy_sprites()
        self.enemy_sprites.update()
        self.enemy_sprites.draw(self.screen)

        # Update and draw animated player sprite
        if not self.session.is_paused:
            self.player_sprite.update()
        self.screen.blit(self.player_sprite.image, self.player_sprite.rect)

        # Draw orbiting weapon sprites
        self._sync_and_draw_weapons()

        # Draw world foreground
        self.screen.blit(ASSETS["level_foreground"], (0, 0))

        # Draw debug collision overlays above world layers
        if debug_mode:
            self._draw_debug_hitboxes()

        # Draw HUD bars
        self.hud.display(self.session)

        # Render shop overlay on top when session is paused
        if self.session.is_game_over:
            self.game_over_menu.display(self.session.xp_progression.level)
        elif self.session.is_paused:
            self.shop_menu.display()