# src\tests\ui\test_sprites.py
import os
import pytest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

from src.combat.domain.model.Player import Player
from src.ui.asset_manager import load_assets
from src.ui.player_sprite import PlayerSprite
from src.ui.weapon_sprite import WeaponSprite


@pytest.fixture(scope="module", autouse=True)
def setup_pygame_assets():
    # Initialize pygame and load sprite sheets once for module tests
    pygame.init()
    pygame.display.set_mode((1, 1))
    load_assets()
    yield
    pygame.quit()


def test_player_sprite_updates_direction_and_animation_state() -> None:
    # Arrange player domain entity and UI sprite wrapper
    player = Player(player_id=1, x=100.0, y=150.0, speed=200.0)
    sprite = PlayerSprite(player)

    assert sprite.state == "idle"
    assert sprite.direction == "down"

    # Act move right and update sprite
    sprite.update_state(move_dx=1.0, move_dy=0.0)
    sprite.update()

    # Assert walking state and facing direction update
    assert sprite.state == "walk"
    assert sprite.direction == "right"
    assert sprite.rect.topleft == (100, 150)

    # Act stop movement
    sprite.update_state(move_dx=0.0, move_dy=0.0)
    assert sprite.state == "idle"


def test_weapon_sprite_updates_position() -> None:
    # Arrange chicken weapon sprite
    weapon_sprite = WeaponSprite(sprite_key="chicken_weapon")

    # Act move weapon sprite to orbit coordinates
    weapon_sprite.update_position(250.7, 310.2)

    # Assert rect coordinates match integer target position
    assert weapon_sprite.rect.topleft == (250, 310)