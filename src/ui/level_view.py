import pygame
from src.application.game_session import GameSession
from src.ui.asset_manager import ASSETS
from src.ui.shop_menu import ShopMenu


class LevelView:
    def __init__(self, screen: pygame.Surface, session: GameSession, shop_menu: ShopMenu) -> None:
        self.screen = screen
        self.session = session
        self.shop_menu = shop_menu

    def render(self) -> None:
        # Draw world background
        self.screen.fill('#71DDEE')

        # Draw player sprite at current domain coordinates
        player_surface = ASSETS['player_idle'][0][0]
        player_pos = (int(self.session.player.x), int(self.session.player.y))
        self.screen.blit(player_surface, player_pos)

        # Render shop overlay on top when session is paused
        if self.session.is_paused:
            self.shop_menu.display()