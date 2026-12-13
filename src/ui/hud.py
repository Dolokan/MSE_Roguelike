# src\ui\hud.py
import pygame
from src.combat.domain.model.Player import Player
from src.ui.asset_manager import ASSETS
from src.ui.ui_config import (
    BAR_HEIGHT,
    ENERGY_COLOR,
    HEALTH_BAR_WIDTH,
    HEALTH_COLOR,
    TEXT_COLOR,
    UI_BG_COLOR,
    UI_BORDER_COLOR,
)


class HUD:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font = ASSETS["ui_font"]

        screen_width = self.screen.get_size()[0]
        margin = 20

        # Wide Vampire-Survivors-style XP bar across the top
        self.xp_bar_rect = pygame.Rect(margin, 12, screen_width - (margin * 2), BAR_HEIGHT)

        # Compact health bar aligned to the top-right below the XP bar
        self.health_bar_rect = pygame.Rect(
            margin,
            self.xp_bar_rect.bottom + 10,
            HEALTH_BAR_WIDTH,
            BAR_HEIGHT,
            )

    def _draw_bar(
            self,
            current_amount: float,
            max_amount: float,
            bg_rect: pygame.Rect,
            fill_color: str,
    ) -> None:
        # Draw dark bar background
        pygame.draw.rect(self.screen, UI_BG_COLOR, bg_rect)

        # Clamp fill ratio between zero and one
        ratio = max(0.0, min(1.0, current_amount / max_amount)) if max_amount > 0 else 0.0
        fill_rect = bg_rect.copy()
        fill_rect.width = int(bg_rect.width * ratio)

        # Draw current value fill and outer border
        pygame.draw.rect(self.screen, fill_color, fill_rect)
        pygame.draw.rect(self.screen, UI_BORDER_COLOR, bg_rect, 2)

    def display(self, player: Player) -> None:
        # Read optional progression attributes safely until XPProgression is wired
        current_xp = getattr(player, "xp", 0)
        required_xp = getattr(player, "xp_to_next_level", 100)
        level = getattr(player, "level", 1)

        # Render top XP bar and level label
        self._draw_bar(current_xp, required_xp, self.xp_bar_rect, ENERGY_COLOR)
        level_surf = self.font.render(f"LVL {level}", True, TEXT_COLOR)
        level_rect = level_surf.get_rect(midleft=(self.xp_bar_rect.left+8, self.xp_bar_rect.centery))
        self.screen.blit(level_surf, level_rect)

        # Render compact health bar below the XP bar on the left
        self._draw_bar(player.hp, player.max_hp, self.health_bar_rect, HEALTH_COLOR)