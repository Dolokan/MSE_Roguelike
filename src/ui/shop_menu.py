# src/ui/shop_menu.py
from typing import Callable, Optional
import pygame
from src.progression.domain.value_objects.upgrade import StatType, Upgrade
from src.ui.asset_manager import ASSETS
from src.ui.ui_config import (
    TEXT_COLOR,
    TEXT_COLOR_SELECTED,
    UI_BG_COLOR,
    UI_BORDER_COLOR,
    UI_BORDER_COLOR_ACTIVE,
    UPGRADE_BG_COLOR_SELECTED,
)


class ShopMenu:
    def __init__(
            self,
            screen: pygame.Surface,
            on_close: Callable[[], None],
            on_select_upgrade: Optional[Callable[[Upgrade], None]] = None,
    ) -> None:
        self.screen = screen
        self.on_close = on_close
        self.on_select_upgrade = on_select_upgrade
        self.font = ASSETS['ui_font']
        self.selected_index = 0

        # Valid upgrade names matching UPGRADE_NAME_REGEX (no spaces allowed)
        self.options: list[Upgrade] = [
            Upgrade(name="Sharp_Blade", stat_type=StatType.POWER, modifier=1.2),
            Upgrade(name="XP_Boost", stat_type=StatType.XP_MULTIPLIER, modifier=1.2),
            Upgrade(name="Rapid_Fire", stat_type=StatType.FIRE_RATE, modifier=1.25),
        ]

    def set_options(self, upgrades: list[Upgrade]) -> None:
        # Update displayed upgrade cards and reset selection cursor
        self.options = upgrades
        self.selected_index = 0

    def handle_input(self, events: list[pygame.event.Event]) -> None:
        if not self.options:
            return

        for event in events:
            if event.type != pygame.KEYDOWN:
                continue

            # Navigate horizontally between upgrade cards
            if event.key in (pygame.K_RIGHT, pygame.K_d):
                self.selected_index = (self.selected_index + 1) % len(self.options)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.selected_index = (self.selected_index - 1) % len(self.options)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                chosen = self.options[self.selected_index]
                if self.on_select_upgrade:
                    self.on_select_upgrade(chosen)
                self.on_close()

    def display(self) -> None:
        # Draw semi-transparent backdrop over the paused game world
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (0, 0))

        if not self.options:
            return

        # Calculate centered card layout
        screen_w, screen_h = self.screen.get_size()
        card_w, card_h = 280, 320
        gap = 40
        total_w = len(self.options) * card_w + (len(self.options) - 1) * gap
        start_x = (screen_w - total_w) // 2
        top_y = (screen_h - card_h) // 2

        for index, upgrade in enumerate(self.options):
            left_x = start_x + index * (card_w + gap)
            card_rect = pygame.Rect(left_x, top_y, card_w, card_h)
            is_selected = index == self.selected_index

            # Apply colors from UI configuration
            bg_color = UPGRADE_BG_COLOR_SELECTED if is_selected else UI_BG_COLOR
            border_color = UI_BORDER_COLOR_ACTIVE if is_selected else UI_BORDER_COLOR
            text_color = TEXT_COLOR_SELECTED if is_selected else TEXT_COLOR

            pygame.draw.rect(self.screen, bg_color, card_rect, border_radius=8)
            pygame.draw.rect(self.screen, border_color, card_rect, width=4, border_radius=8)

            # Render upgrade title, affected stat and multiplier
            display_name = upgrade.name.replace("_", " ")
            title_surf = self.font.render(display_name, True, text_color)
            display_stat = upgrade.stat_type.value.replace("_", " ")
            stat_surf = self.font.render(display_stat, True, text_color)
            mod_surf = self.font.render(f"x{upgrade.modifier:.2f}", True, text_color)

            self.screen.blit(title_surf, title_surf.get_rect(center=(card_rect.centerx, card_rect.top + 70)))
            self.screen.blit(stat_surf, stat_surf.get_rect(center=(card_rect.centerx, card_rect.bottom - 100)))
            self.screen.blit(mod_surf, mod_surf.get_rect(center=(card_rect.centerx, card_rect.bottom - 70)))