"""Makes the demo: python3 tools/make_demo.py (needs numpy and Pillow).

Paints the pictures and writes the tilesets, the tilemaps, the sprite sheets,
the entities and the scene. What was changed in the editor is written over.
`--scene` leaves the pictures as they are, which takes seconds instead of
minutes.
"""

import argparse
import math
from multiprocessing import Pool
from pathlib import Path

from PIL import Image

import level
import ron
import scene
from painting import backdrop, hero, things
from painting.ground import CELL, TileSheet

CONTENTS = Path(__file__).parent.parent / "contents"
PICTURES = CONTENTS / "pictures"
COIN_FRAMES = 12


def tiles():
    """The tiles of the level, and the layers of the map made of them."""
    sheet, cells = TileSheet(), level.ground()
    # First those the editor paints with, so that they have the first numbers.
    autotiles = [("ground", sheet.autotile("earth")), ("masonry", sheet.autotile("stone"))]
    planks = [sheet.plank_of(left, right) for left, right in ((False, True), (True, True), (True, False))]
    ground = {at: sheet.id_of(level.around(cells, *at), level.phase(*at)) for at in cells}
    earth = {at: tile for at, tile in ground.items() if at[0] in range(level.WIDTH) and at[1] < 8}
    grass = {}
    for x in range(-level.BEYOND, level.WIDTH + level.BEYOND):
        for y in range(level.HEIGHT):
            tile = sheet.trim_of(level.around(cells, x, y), level.phase(x, y))
            if tile is not None and x not in level.BARE:
                grass[x, y] = tile
    for first, end in level.PLANKS:
        for x in range(first, end):
            ground[x, level.PLANK_ROW] = planks[0 if x == first else 2 if x == end - 1 else 1]
    layers = [
        ("behind the ground", {"z": "-0.8", "collides": "false", "tint": "(0.50, 0.44, 0.56, 1.0)"}, earth),
        ("ground", {}, ground),
        ("grass", {"z": "0.6", "collides": "false"}, grass),
    ]
    return sheet, autotiles, layers


def tileset(sheet, autotiles):
    lines = "".join(f"        {tile}: (collision: {collision}),\n" for tile, collision in sorted(sheet.collisions.items()))
    sets = "".join(f'        (\n            name: "{name}",\n            tiles: ({", ".join(map(str, ids))}),\n        ),\n' for name, ids in autotiles)
    return (f'(\n    texture: "pictures/tiles.png",\n    grid: (cell: ({CELL}, {CELL})),\n    filter: Linear,\n'
            f"    // The heights of a slope are those at the left and right side of the tile.\n"
            f"    tiles: {{\n{lines}    }},\n    autotiles: [\n{sets}    ],\n)\n")


def valley():
    """The backdrop: large tiles in layers that follow the camera less."""
    layers = []
    for i, (name, z, follow, _) in enumerate(backdrop.LAYERS):
        cells = {(x, 0): i * backdrop.TILES + x % backdrop.TILES for x in range(-6, 14)}
        layers.append((name, {"z": f"{z}", "collides": "false", "parallax": f"({follow}, 1.0)"}, cells))
    return ron.tilemap("valley.soxtileset", (backdrop.TILE_WIDE, backdrop.HIGH), layers)


def sheet_file(picture, cell, clips):
    lines = ""
    for name, first, count, fps, steps in clips:
        events = f', events: [{", ".join(f"({at}, \"step\")" for at in steps)}]' if steps else ""
        lines += f'        (name: "{name}", frames: [{", ".join(map(str, range(first, first + count)))}], fps: {fps}{events}),\n'
    return f'(\n    texture: "{picture}",\n    grid: (cell: ({cell}, {cell})),\n    clips: [\n{lines}    ],\n)\n'


def hero_clips():
    clips, first = [], 0
    for name, poses, fps, steps in hero.CLIPS:
        count = len(list(poses()))
        clips.append((name, first, count, fps, steps))
        first += count
    return clips


def as_painted(points=256):
    """A color filter that takes the film curve of the engine back, so that the
    screen shows the pictures in the colors they were painted in."""
    decode = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    encode = lambda v: v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    lines = ["# Takes the film curve of the engine back: a 2D game shows its pictures as they are.",
             f"LUT_1D_SIZE {points}"]
    for i in range(points):
        shown = decode(i / (points - 1))
        # The curve, `x (2.51 x + 0.03) / (x (2.43 x + 0.59) + 0.14)`, solved for x.
        a, b, c = 2.51 - 2.43 * shown, 0.03 - 0.59 * shown, -0.14 * shown
        value = encode(min((-b + math.sqrt(b * b - 4 * a * c)) / (2 * a), 1.0))
        lines.append(" ".join([f"{value:.5f}"] * 3))
    return "\n".join(lines) + "\n"


# -- pictures, painted side by side


def strip(frames, columns):
    w, h = frames[0].size
    out = Image.new("RGBA", (columns * w, -(-len(frames) // columns) * h))
    for i, frame in enumerate(frames):
        out.paste(frame, (i % columns * w, i // columns * h))
    return out


def paint(job):
    kind, what = job
    if kind == "layer":
        return backdrop.LAYERS[what][3]().image()
    if kind == "tiles":
        tiles()[0].image().save(PICTURES / "tiles.png")
    if kind == "hero":
        poses = [pose for _, make, _, _ in hero.CLIPS for pose in make()]
        strip([hero.draw(pose).image() for pose in poses], 8).save(PICTURES / "hero.png")
    if kind == "coin":
        strip([things.coin(i / COIN_FRAMES).image() for i in range(COIN_FRAMES)], 4).save(PICTURES / "coin.png")
    if kind == "thing":
        picture = scene.PICTURES[what]().image()
        assert picture.size == tuple(round(side * CELL) for side in scene.FRAMES[what][:2]), f"FRAMES of {what}"
        picture.save(PICTURES / f"{what}.png")


def pictures():
    PICTURES.mkdir(exist_ok=True)
    layers = [("layer", i) for i in range(len(backdrop.LAYERS))]
    others = [("tiles", None), ("hero", None), ("coin", None), *(("thing", name) for name in scene.PICTURES)]
    with Pool() as pool:
        painted = pool.map(paint, layers + others, chunksize=1)
    backdrop.sheet(painted[:len(layers)]).save(PICTURES / "valley.png")


def files():
    sheet, autotiles, layers = tiles()
    out = {
        "tiles.soxtileset": tileset(sheet, autotiles),
        "level.soxtilemap": ron.tilemap("tiles.soxtileset", (1.0, 1.0), layers),
        "valley.soxtileset": f'(\n    texture: "pictures/valley.png",\n    grid: (cell: ({backdrop.TILE_WIDE * backdrop.DETAIL}, '
                             f"{backdrop.HIGH * backdrop.DETAIL})),\n    filter: Linear,\n)\n",
        "valley.soxtilemap": valley(),
        "hero.soxspritesheet": sheet_file("pictures/hero.png", round(hero.SIZE * 128), hero_clips()),
        "coin.soxspritesheet": sheet_file("pictures/coin.png", 128, [("turn", 0, COIN_FRAMES, 12.0, ())]),
        "as_painted.cube": as_painted(),
        "scenes/playground.soxscene": scene.scene(),
        **{f"entities/{name}.soxentity": body for name, body in scene.templates().items()},
    }
    for name, body in out.items():
        (CONTENTS / name).write_text(body, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--scene", action="store_true", help="leave the pictures as they are")
    if not options.parse_args().scene:
        pictures()
    files()
