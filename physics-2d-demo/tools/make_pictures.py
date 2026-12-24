"""Draws the pictures of the demo: python3 tools/make_pictures.py (needs Pillow).

`tiles.png` is the sheet of the engine's platformer example with slopes
added; `things.png` holds everything that moves.
"""

import random
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
CONTENTS = HERE.parent / "contents"
CELL = 16
GRASS, GRASS_LIGHT = (92, 184, 76, 255), (150, 224, 110, 255)
EARTH, SPECK = (122, 78, 52, 255), (158, 104, 68, 255)


def slope(sheet, cell, left, right):
    """Earth under a line from `left` to `right`, with grass along it."""
    ox, oy = cell % 8 * CELL, cell // 8 * CELL
    for x in range(CELL):
        height = left + (right - left) * (x + 0.5) / CELL
        top = CELL - round(height * CELL)
        for y in range(top, CELL):
            depth = y - top
            color = GRASS_LIGHT if depth < 1 else GRASS if depth < 4 else EARTH
            if color == EARTH and random.random() < 0.05:
                color = SPECK
            sheet.putpixel((ox + x, oy + y), color)


def tiles():
    sheet = Image.open(HERE / "base_tiles.png").convert("RGBA")
    slope(sheet, 26, 0.0, 1.0)
    slope(sheet, 27, 0.0, 0.5)
    slope(sheet, 28, 0.5, 1.0)
    sheet.save(CONTENTS / "tiles.png")


def things():
    sheet = Image.new("RGBA", (128, 64))
    d = ImageDraw.Draw(sheet)
    # Crate, (0, 0) 16 x 16.
    d.rectangle((0, 0, 15, 15), (176, 122, 66, 255), (98, 62, 34, 255))
    d.line((2, 13, 13, 2), (98, 62, 34, 255), 2)
    d.rectangle((2, 2, 13, 13), None, (214, 162, 98, 255))
    # Ball, (16, 0) 16 x 16. The stripe shows how it rolls.
    d.ellipse((16, 0, 31, 15), (226, 70, 62, 255), (120, 28, 34, 255))
    d.rectangle((17, 7, 30, 8), (250, 240, 220, 255))
    d.point((21, 3), (255, 190, 180, 255))
    # Lift, (32, 0) 48 x 8.
    d.rectangle((32, 0, 79, 7), (112, 124, 150, 255), (54, 60, 82, 255))
    for x in range(35, 78, 8):
        d.rectangle((x, 3, x + 2, 4), (240, 200, 80, 255))
    # Plank of the seesaw, (32, 8) 64 x 4.
    d.rectangle((32, 8, 95, 11), (196, 142, 82, 255), (112, 72, 40, 255))
    # Wedge under it, (0, 16) 16 x 16.
    d.polygon([(0, 31), (7, 16), (8, 16), (15, 31)], (130, 134, 146, 255), (70, 74, 90, 255))
    # Door, (16, 16) 8 x 48.
    d.rectangle((16, 16, 23, 63), (96, 70, 150, 255), (48, 32, 84, 255))
    for y in range(20, 62, 8):
        d.rectangle((18, y, 21, y + 3), (142, 112, 206, 255))
    # Button, (32, 16) 24 x 4.
    d.rectangle((32, 16, 55, 19), (232, 190, 60, 255), (140, 100, 20, 255))
    # Basket, (32, 24) 32 x 24: open at the top.
    for x in range(32, 64, 4):
        d.line((x, 24, x + 3, 47), (236, 236, 244, 120))
        d.line((x + 3, 24, x, 47), (236, 236, 244, 120))
    d.rectangle((32, 24, 34, 47), (222, 96, 44, 255))
    d.rectangle((61, 24, 63, 47), (222, 96, 44, 255))
    d.rectangle((32, 45, 63, 47), (222, 96, 44, 255))
    # Coin, (72, 16) 16 x 16.
    d.ellipse((75, 18, 85, 29), (250, 206, 70, 255), (176, 122, 26, 255))
    d.line((80, 21, 80, 26), (176, 122, 26, 255))
    sheet.save(CONTENTS / "things.png")


random.seed(7)
tiles()
things()
