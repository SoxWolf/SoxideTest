#!/usr/bin/env python3
"""Photographs the goods of the shop for its list: `contents/ui/icons/*.jpg`.

    python3 tools/make_icons.py path/to/soxide-editor

Needs Pillow and what `make_market.py` wrote. The goods are set out in front of
a dark cloth in a project of their own, in a temporary folder; the engine takes
the picture, and this cuts it into squares.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit.scene import Scene, looking, material, place  # noqa: E402
from demo_kit.shapes import Mesh, materials_of, turn  # noqa: E402

CONTENTS = HERE.parent / "contents"
SIZE, COLUMNS, CELL = 160, 4, 2.0
# Height of the picture in metres, its middle above the good's origin, and how
# far the good is turned.
GOODS = {"apple": (0.72, 0.10, 24), "bread": (0.64, 0.11, 10), "cheese": (0.66, 0.09, 12), "honey": (0.44, 0.07, 0),
         "rope": (0.60, -0.23, 0), "lamp": (0.56, 0.21, 22), "map": (0.66, 0.19, -14), "potion": (0.50, 0.13, -8),
         "shield": (0.88, 0.0, 24), "sword": (0.70, -0.13, 0), "boots": (0.46, 0.15, 28), "cloak": (1.34, -0.55, -12)}
PROJECT = """(name: "icons", version: "0.1.0", contents_path: "contents", default_scene: Some("scenes/icons.soxscene"),
    render_settings: Some((render_path: Deferred, ssao: true, taa: true, post: (auto_exposure: (enabled: false)))))
"""
TEST = """const TIMEOUT = 600;
const WINDOW = [%d, %d];
fn test_icons() { wait_frames(3); screenshot("icons", #{ settle: 20 }); }
"""


def main(editor):
    rows = -(-len(GOODS) // COLUMNS)
    with tempfile.TemporaryDirectory() as folder:
        there = Path(folder)
        for name in ("contents/scenes", "tests"):
            (there / name).mkdir(parents=True)
        for name in ("meshes", "textures"):
            (there / "contents" / name).symlink_to(CONTENTS / name)
        (there / "contents" / "materials").mkdir()
        for file in (CONTENTS / "materials").glob("*.soxmaterial"):
            (there / "contents" / "materials" / file.name).write_text(file.read_text())
        material(there / "contents" / "materials", "backdrop", (0.045, 0.034, 0.028), rough=1.0)
        cloth = Mesh()
        cloth.polygon("backdrop", [(-40, -40, -14), (40, -40, -14), (40, 40, -14), (-40, 40, -14)])
        (there / "contents" / "own").mkdir()
        cloth.write(there / "contents" / "own" / "backdrop.glb")
        s = Scene()
        far, tall = 40.0, CELL * rows
        eye = np.array([0, 0.24 * far, far])
        s.add("camera", place(eye, looking(eye, (0, 0, 0))), f"camera3d: Some((active: true, fov_y_radians: {2 * np.arctan(tall / 2 / np.linalg.norm(eye)):.6f}, z_near: 1.0, z_far: 100.0, clear_color: (0.0, 0.0, 0.0, 1.0)))")
        s.add("sun", "directional_light: Some((direction: (0.55, -0.75, -0.75), color: (1.0, 0.95, 0.88), intensity: 4.6, cast_shadows: true))")
        s.add("fill", "directional_light: Some((direction: (-0.8, -0.1, -0.55), color: (0.70, 0.80, 1.0), intensity: 1.5, cast_shadows: false))")
        s.mesh("backdrop", "own/backdrop.glb", ["backdrop"])
        down = looking(eye, (0, 0, 0))
        lean = -2 * np.arctan2(down[0], down[3])
        for i, (name, (height, middle, yaw)) in enumerate(GOODS.items()):
            x, y = (i % COLUMNS - (COLUMNS - 1) / 2) * CELL, ((rows - 1) / 2 - i // COLUMNS) * CELL / np.cos(lean)
            size = CELL / height
            at = np.array([x, y, 0]) - turn(yaw) @ [0, middle * size, 0]
            s.mesh(name, f"meshes/{name}.glb", materials_of(CONTENTS / "meshes" / f"{name}.glb"), at, yaw, size)
        s.write(there / "contents" / "scenes" / "icons.soxscene")
        (there / "icons.soxproj").write_text(PROJECT)
        (there / "tests" / "icons.rhai").write_text(TEST % (COLUMNS * SIZE * 2, rows * SIZE * 2))
        subprocess.run([editor, "test", folder], check=True)
        picture = Image.open(next(there.rglob("icons*.png"))).convert("RGB")
        out = CONTENTS / "ui" / "icons"
        out.mkdir(exist_ok=True)
        for i, name in enumerate(GOODS):
            x, y = i % COLUMNS * SIZE * 2, i // COLUMNS * SIZE * 2
            picture.crop((x, y, x + SIZE * 2, y + SIZE * 2)).resize((SIZE, SIZE), Image.LANCZOS).save(out / f"{name}.jpg", quality=90)


if __name__ == "__main__":
    main(str(Path(sys.argv[1]).resolve()))
