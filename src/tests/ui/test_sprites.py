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
from src.combat.domain.model.XPObject import XPObject
from src.ui.game_over_menu import GameOverMenu
from src.ui.xp_object_sprite import XPObjectSprite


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


def test_xp_object_sprite_positions_at_domain_coordinates() -> None:
    # Arrange domain XP object and UI sprite wrapper
    xp_object = XPObject(xp_object_id=1, xp_value=25, x=320.0, y=410.0)
    sprite = XPObjectSprite(xp_object)

    # Assert sprite rect aligns with domain coordinates
    assert sprite.rect.topleft == (320, 410)


def test_game_over_menu_triggers_restart_callback_on_enter() -> None:
    # Arrange headless surface and callback flags
    screen = pygame.display.get_surface()
    restarted = False
    quit_called = False

    def handle_restart() -> None:
        nonlocal restarted
        restarted = True

    def handle_quit() -> None:
        nonlocal quit_called
        quit_called = True

    menu = GameOverMenu(screen=screen, on_restart=handle_restart, on_quit=handle_quit)

    # Act simulate pressing Enter on default selected button
    enter_event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
    menu.handle_input([enter_event])

    # Assert restart callback was invoked and quit was not
    assert restarted is True
    assert quit_called is False