import pygame
from src.ui.asset_manager import ASSETS


class WeaponSprite(pygame.sprite.Sprite):
    def __init__(self, sprite_key: str = "chicken_weapon") -> None:
        super().__init__()
        self.frames = ASSETS[sprite_key]
        self.frame_index = 0.0
        self.animation_speed = 0.2
        self.image = self.frames[0]
        self.rect = self.image.get_rect(topleft=(0, 0))

    def update_position(self, x: float, y: float) -> None:
        # Advance chicken flap animation and sync position
        self.frame_index += self.animation_speed
        if self.frame_index >= len(self.frames):
            self.frame_index = 0.0
        self.image = self.frames[int(self.frame_index)]
        self.rect.topleft = (int(x), int(y))