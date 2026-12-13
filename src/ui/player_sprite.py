import pygame
from src.combat.domain.model.Player import Player
from src.ui.asset_manager import ASSETS


class PlayerSprite(pygame.sprite.Sprite):
    def __init__(self, player: Player) -> None:
        super().__init__()
        self.player = player
        self.direction = "down"
        self.state = "idle"
        self.frame_index = 0.0
        self.animation_speed = 0.15

        # Map directions to sprite sheet columns (down, up, left, right)
        direction_columns = ["down", "up", "left", "right"]
        self.animations: dict[str, dict[str, list[pygame.Surface]]] = {
            "idle": {},
            "walk": {},
        }
        for col_index, direction_name in enumerate(direction_columns):
            self.animations["idle"][direction_name] = ASSETS["player_idle"][col_index]
            self.animations["walk"][direction_name] = ASSETS["player_walk"][col_index]

        self.image = self.animations[self.state][self.direction][0]
        self.rect = self.image.get_rect(topleft=(int(self.player.x), int(self.player.y)))

    def update_state(self, move_dx: float, move_dy: float) -> None:
        # Update facing direction and movement state from input vector
        if move_dx == 0.0 and move_dy == 0.0:
            self.state = "idle"
            return

        self.state = "walk"
        if abs(move_dx) >= abs(move_dy):
            self.direction = "right" if move_dx > 0 else "left"
        else:
            self.direction = "down" if move_dy > 0 else "up"

    def update(self) -> None:
        # Advance animation loop and sync sprite with domain coordinates
        frames = self.animations[self.state][self.direction]
        self.frame_index += self.animation_speed
        if self.frame_index >= len(frames):
            self.frame_index = 0.0

        self.image = frames[int(self.frame_index)]
        self.rect.topleft = (int(self.player.x), int(self.player.y))