# src\ui\asset_manager.py
from pathlib import Path
import pygame

# Resolve project root directory independent of current working directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]
GRAPHICS_DIR = PROJECT_ROOT / "graphics"

# Typography
UI_FONT_PATH = str(PROJECT_ROOT / "font" / "joystix monospace.otf")
UI_FONT_SIZE = 18

SCALEFACTOR = 2.0
ASSETS = {}

def load_assets():
    # Load player idle animation frames
    ASSETS['player_idle'] = import_sprite_sheet(4, 1, 'Character/NinjaGreen/SeparateAnim/Idle.png')
    # Load player directional walk frames
    ASSETS["player_walk"] = import_sprite_sheet(4, 4, "Character/NinjaGreen/SeparateAnim/Walk.png")

    # Load slime enemy animation frames
    ASSETS['slime3'] = import_sprite_sheet(4, 4, 'Monster/Slime3/Slime3.png')
    # Background Images
    ASSETS['level_background'] = import_image('Backgrounds/LevelFloor.png')
    ASSETS['level_foreground'] = import_image('Backgrounds/LevelForeground.png')
    # Typography
    ASSETS['ui_font'] = pygame.font.Font(UI_FONT_PATH, UI_FONT_SIZE)

    # Load orbiting chicken weapon frames as flat animation list
    ASSETS["chicken_weapon"] = import_animation_frames(2, 1, "Animal/Chicken/SpriteSheetWhite.png")

    # Load collectible XP gem image
    ASSETS["xp_gem"] = import_image("Items/Resource/GemPurple.png")


def import_animation_frames(columns: int, rows: int, relative_path: str) -> list[pygame.Surface]:
    # Flatten a sprite sheet grid into a single sequential list of frames
    grid = import_sprite_sheet(columns, rows, relative_path)
    return [frame for column in grid for frame in column]
def import_image(relative_path):
    # Load single image file
    full_path = GRAPHICS_DIR / relative_path
    img_surf = pygame.image.load(str(full_path)).convert_alpha()
    return pygame.transform.scale_by(img_surf, SCALEFACTOR)


def import_sprite_sheet(columns, rows, relative_path):
    '''imports sprite sheet as 2-dimensional list'''
    # Load sprite sheet into surface list
    full_path = GRAPHICS_DIR / relative_path
    surface_list = []
    sheet = pygame.image.load(str(full_path)).convert_alpha()

    # console output debug info
    name = "/".join(full_path.parts[-3:])

    img_width = sheet.get_size()[0] // columns
    img_height = sheet.get_size()[1] // rows

    count = 0 # debug info
    for ix in range(columns):
        surface_list.append([])
        for iy in range(rows):
            surf = pygame.Surface((img_width,img_height)).convert_alpha()
            surf.fill((0,0,0,0))
            surf.blit(sheet, pygame.math.Vector2(-img_width * ix,-img_height * iy))
            surf = pygame.transform.scale_by(surf, SCALEFACTOR)

            surface_list[ix].append(surf)
            count += 1

    print(f'[INFO] import {name} {columns}x{rows}={count} {img_width}x{img_height}px')
    return surface_list