# src\ui\xp_object_sprite.py
import pygame
from src.combat.domain.model.XPObject import XPObject
from src.ui.asset_manager import ASSETS


class XPObjectSprite(pygame.sprite.Sprite):
    def __init__(self, xp_object: XPObject, sprite_key: str = "xp_gem") -> None:
        super().__init__()
        self.xp_object = xp_object
        self.image: pygame.Surface = ASSETS[sprite_key]
        self.rect = self.image.get_rect(topleft=(int(self.xp_object.x), int(self.xp_object.y)))