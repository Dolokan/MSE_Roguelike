# src\ui\game_over_menu.py
from typing import Callable
import pygame
from src.ui.asset_manager import ASSETS
from src.ui.ui_config import (
    TEXT_COLOR,
    UI_BG_COLOR,
    UI_BG_COLOR_ACTIVE,
    UI_BORDER_COLOR,
    UI_BORDER_COLOR_ACTIVE,
)


class GameOverMenu:
    def __init__(
            self,
            screen: pygame.Surface,
            on_restart: Callable[[], None],
            on_quit: Callable[[], None],
    ) -> None:
        self.screen = screen
        self.on_restart = on_restart
        self.on_quit = on_quit
        self.font = ASSETS["ui_font"]

        screen_w, screen_h = self.screen.get_size()
        self.overlay = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 180))

        # Setup two action buttons matching the shop menu card style
        button_width = 280
        button_height = 56
        center_x = screen_w // 2 - button_width // 2
        start_y = screen_h // 2 + 10

        self.buttons: list[tuple[str, pygame.Rect, Callable[[], None]]] = [
            ("Restart Run", pygame.Rect(center_x, start_y, button_width, button_height), self.on_restart),
            ("Quit Game", pygame.Rect(center_x, start_y + 76, button_width, button_height), self.on_quit),
        ]
        self.selected_index = 0

    def handle_input(self, events: list[pygame.event.Event]) -> None:
        # Support mouse hover/click and keyboard navigation
        mouse_pos = pygame.mouse.get_pos()
        for idx, (_, rect, _) in enumerate(self.buttons):
            if rect.collidepoint(mouse_pos):
                self.selected_index = idx

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    self.selected_index = (self.selected_index - 1) % len(self.buttons)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    self.selected_index = (self.selected_index + 1) % len(self.buttons)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.buttons[self.selected_index][2]()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for _, rect, callback in self.buttons:
                    if rect.collidepoint(event.pos):
                        callback()

    def display(self, reached_level: int) -> None:
        # Draw darkened backdrop and game over summary
        self.screen.blit(self.overlay, (0, 0))
        screen_w, screen_h = self.screen.get_size()

        title_surf = self.font.render("GAME OVER", True, TEXT_COLOR)
        title_rect = title_surf.get_rect(center=(screen_w // 2, screen_h // 2 - 90))
        self.screen.blit(title_surf, title_rect)

        stats_surf = self.font.render(f"Reached Level: {reached_level}", True, TEXT_COLOR)
        stats_rect = stats_surf.get_rect(center=(screen_w // 2, screen_h // 2 - 45))
        self.screen.blit(stats_surf, stats_rect)

        # Render shop-styled buttons with active border highlight
        for idx, (label, rect, _) in enumerate(self.buttons):
            is_selected = idx == self.selected_index
            bg_color = UI_BG_COLOR_ACTIVE if is_selected else UI_BG_COLOR
            border_color = UI_BORDER_COLOR_ACTIVE if is_selected else UI_BORDER_COLOR

            pygame.draw.rect(self.screen, bg_color, rect)
            pygame.draw.rect(self.screen, border_color, rect, 3)

            text_surf = self.font.render(label, True, TEXT_COLOR)
            text_rect = text_surf.get_rect(center=rect.center)
            self.screen.blit(text_surf, text_rect)