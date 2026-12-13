# src\ui\enemy_sprite.py
import pygame
from src.combat.domain.model.Enemy import Enemy
from src.ui.asset_manager import ASSETS


class EnemySprite(pygame.sprite.Sprite):
    def __init__(self, enemy: Enemy, sprite_key: str = "slime3") -> None:
        super().__init__()
        self.enemy = enemy
        self.frames = ASSETS[sprite_key][0]
        self.frame_index = 0.0
        self.animation_speed = 0.12

        self.image = self.frames[0]
        self.rect = self.image.get_rect(topleft=(int(self.enemy.x), int(self.enemy.y)))

    def update(self, dt: float = 0.0) -> None:
        # Advance animation frame loop
        self.frame_index += self.animation_speed
        if self.frame_index >= len(self.frames):
            self.frame_index = 0.0

        self.image = self.frames[int(self.frame_index)]

        # Sync sprite rect with domain coordinates
        self.rect.topleft = (int(self.enemy.x), int(self.enemy.y))