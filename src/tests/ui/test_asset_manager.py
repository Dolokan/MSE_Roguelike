import os
import pytest
import pygame

# Set dummy video driver for headless environment in CI
os.environ["SDL_VIDEODRIVER"] = "dummy"

from src.ui.asset_manager import load_assets, ASSETS

@pytest.fixture(scope="module", autouse=True)
def setup_pygame_display(): # Initialize pygame modules for testing
    pygame.init()
    pygame.display.set_mode((1, 1))
    yield
    pygame.quit()

def test_load_assets_populates_asset_dictionary(): # Execute asset loading
    load_assets()

    # Verify player idle sprite exists in assets dictionary
    assert "player_idle" in ASSETS

    # Verify loaded asset is valid pygame surface
    surface = ASSETS["player_idle"]
    assert isinstance(surface, pygame.Surface)
    assert surface.get_width() > 0
    assert surface.get_height() > 0