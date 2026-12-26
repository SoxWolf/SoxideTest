#!/usr/bin/env python3
"""Writes the citizens, the heroine and the dancer of light.

    python3 tools/make_people.py people

Needs numpy and Pillow, and `people`: the folder `package/assets` of
`npm pack ara3d-data`.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import citizens  # noqa: E402
from demo_kit.actor import picture  # noqa: E402
from demo_kit.scene import material  # noqa: E402

CONTENTS = HERE.parent / "contents"


def tidy(whose):
    """Nobody comes closer to a passer-by than a few steps: smaller pictures,
    and none of brows and lashes they do not have."""
    for name in ("brows", "lashes"):
        (CONTENTS / "materials" / f"{whose} {name}.soxmaterial").unlink(missing_ok=True)
        (CONTENTS / "textures" / f"{whose} {name}.png").unlink(missing_ok=True)
    skin = CONTENTS / "textures" / f"{whose} skin.jpg"
    Image.open(skin).resize((512, 512), Image.LANCZOS).save(skin, quality=88)
    eyes = CONTENTS / "textures" / f"{whose} eyes.jpg"
    Image.open(eyes).resize((128, 128), Image.LANCZOS).save(eyes, quality=88)
    hair = CONTENTS / "textures" / f"{whose} hair.png"
    Image.open(hair).resize((256, 256), Image.LANCZOS).save(hair)


def scalp(p):
    """Where hair grows on her head: a hairline over the forehead, down before
    the ears, around them and to the nape."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    line = np.interp(y, [1.525, 1.56, 1.585, 1.62, 1.65, 1.675, 1.692], [0.012, 0.022, 0.066, 0.078, 0.100, 0.122, 0.20])
    ear = (y < 1.618) & (x > 0.0735) & (z > 0.0)
    return (y > 1.53) & (z < line) & ~ear


def near_ones(people):
    rig = citizens.heroine(CONTENTS, people, scalp)
    rig.write(CONTENTS / "meshes" / "heroine.glb")
    for unused in ("materials/heroine hair.soxmaterial", "textures/heroine hair.png"):
        (CONTENTS / unused).unlink(missing_ok=True)
    material(CONTENTS / "materials", "heroine scalp", (0.30, 0.27, 0.27), rough=0.8, base_color_texture=picture("heroine skin.jpg"))
    material(CONTENTS / "materials", "heroine strands", (0.022, 0.030, 0.050), rough=0.26, shading="Hair(specular: 0.6)")
    citizens.dancer(CONTENTS, people).write(CONTENTS / "meshes" / "dancer.glb")


if __name__ == "__main__":
    people = Path(sys.argv[1])
    near_ones(people)
    for name in citizens.PEOPLE:
        rig = citizens.citizen(CONTENTS, people, name)
        rig.write(CONTENTS / "meshes" / f"{name}.glb")
        (CONTENTS / "meshes" / f"{name}.soxmesh").write_text(
            f'(\n    source: "{name}.glb",\n    lods: [(ratio: 0.35, screen: 0.30), (ratio: 0.12, screen: 0.10), (ratio: 0.04, screen: 0.035)],\n)\n')
        tidy(name)
        print("   ", ", ".join(rig.materials()))
