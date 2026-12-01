import os
import pytest
import pygame

from src.ui.asset_manager import load_assets, ASSETS

@pytest.fixture(scope="module", autouse=True)
def setup_pygame_display(): # Initialize pygame modules for testing
    pygame.init()
    pygame.display.set_mode((1, 1))
    yield
    pygame.quit()

def test_load_assets_populates_asset_dictionary():
    # Execute asset loading
    load_assets()

    # Verify player idle sprite exists in assets dictionary
    assert "player_idle" in ASSETS

    # Verify loaded asset contains valid pygame surfaces in grid structure
    sprites = ASSETS["player_idle"]
    assert isinstance(sprites, list)
    assert len(sprites) == 4

    first_surface = sprites[0][0]
    assert isinstance(first_surface, pygame.Surface)
    assert first_surface.get_width() == 32
    assert first_surface.get_height() == 32