# src\tests\ui\test_asset_manager.py
import os
import pytest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

from src.ui.asset_manager import ASSETS, load_assets


@pytest.fixture(scope="module", autouse=True)
def setup_pygame_display():
    # Initialize headless pygame display for asset loading tests
    pygame.init()
    pygame.display.set_mode((1, 1))
    yield
    pygame.quit()


def test_load_assets_populates_all_required_sprites() -> None:
    # Execute asset loading
    load_assets()

    # Verify player idle and directional walk sprite grids
    assert "player_idle" in ASSETS
    assert len(ASSETS["player_idle"]) == 4
    assert isinstance(ASSETS["player_idle"][0][0], pygame.Surface)

    assert "player_walk" in ASSETS
    assert len(ASSETS["player_walk"]) == 4
    assert len(ASSETS["player_walk"][0]) == 4
    assert isinstance(ASSETS["player_walk"][0][0], pygame.Surface)

    # Verify enemy and orbiting chicken weapon sprite grids
    assert "slime3" in ASSETS
    assert len(ASSETS["slime3"]) == 4
    assert isinstance(ASSETS["slime3"][0][0], pygame.Surface)

    assert "chicken_weapon" in ASSETS
    assert len(ASSETS["chicken_weapon"]) == 2
    assert isinstance(ASSETS["chicken_weapon"][0], pygame.Surface)

    # Verify level background and foreground surfaces
    assert isinstance(ASSETS["level_background"], pygame.Surface)
    assert isinstance(ASSETS["level_foreground"], pygame.Surface)

    # Verify collectible XP gem surface
    assert "xp_gem" in ASSETS
    assert isinstance(ASSETS["xp_gem"], pygame.Surface)