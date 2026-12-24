#!/usr/bin/env python3
"""Writes the people of the demo, how they move, and their materials.

    python3 tools/make_people.py people

Needs numpy and Pillow, and `people`: the folder `package/assets` of
`npm pack ara3d-data`.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit.actor import actor, cloth, looks  # noqa: E402
from demo_kit.headgear import helmet  # noqa: E402
from demo_kit.poses import jog, sit, standing  # noqa: E402

CONTENTS = HERE.parent / "contents"
FACE = {"eyes": "eyes_high-poly", "brows": "eyebrows_eyebrow006", "lashes": "eyelashes_eyelashes01"}


def driver(people):
    rig = actor("driver", people, {
        "macrodetails/caucasian-male-young": 1.0, "macrodetails/universal-male-young-averagemuscle-averageweight": 1.0,
        "macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions": 0.6},
        {"suit": "outfit_male_casualsuit02", "shoes": "shoes_shoes03", **FACE}, "driver ", 1.5, gloves="leather")
    points = np.concatenate([p[0][p[5][:, 0] > 0.9] for p in rig.parts["driver skin"] if len(p[0])])
    head = points[points[:, 1] > rig.ends["head"][0][1] + 0.10]
    low, high = head.min(0), head.max(0)
    hat = helmet(((low[0] + high[0]) / 2, high[1] - 0.105, (low[2] + high[2]) / 2 - 0.006), (high[0] - low[0], 0.21, high[2] - low[2] - 0.02))
    for name, part in hat.parts.items():
        piece = type(hat)()
        piece.parts = {name: part}
        rig.put(name, piece, "head")
    rig.clip("idle", 6.0, standing(rig))
    rig.clip("jog", 0.68, jog(rig), 25)
    # Hips, wheel and pedals as the kart and the buggy have them, seen from
    # where the vehicle seats its driver.
    rig.clip("sit", 5.0, sit(rig, (0, 0.50, -0.08), (0, 0.76, 0.28), 0.155, (0.11, 0.42, 0.70)), 9)
    rig.write(CONTENTS / "meshes" / "driver.glb")
    looks(CONTENTS, people, "driver ")
    cloth(CONTENTS, people, "driver suit", "outfit_male_casualsuit02_dye.jpg", (0.86, 0.80, 0.66), cover=((0.56, 0.17, 0.075), (0.17, 0.17)))
    cloth(CONTENTS, people, "driver shoes", "outfit_shoes03.jpg", (0.35, 0.22, 0.16), rough=0.6, size=512)


def mechanic(people):
    rig = actor("mechanic", people, {
        "macrodetails/caucasian-female-young": 1.0, "macrodetails/universal-female-young-averagemuscle-averageweight": 1.0,
        "macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions": 0.6,
        "expression/units/caucasian/mouth-corner-puller": 0.35},
        {"overalls": "outfit_male_worksuit01", "shoes": "shoes_shoes03", "hair": "hair_ponytail01", **FACE}, "mechanic ")
    rig.clip("idle", 7.0, standing(rig, akimbo=True))
    rig.write(CONTENTS / "meshes" / "mechanic.glb")
    looks(CONTENTS, people, "mechanic ", "skin_young_caucasian_female.jpg", hair="hair_ponytail01.png", eyes="eyes_deepblue.png", dye=(0.75, 0.42, 0.24))
    cloth(CONTENTS, people, "mechanic overalls", "outfit_male_worksuit01.jpg", (0.55, 0.62, 0.80))
    cloth(CONTENTS, people, "mechanic shoes", "outfit_shoes03.jpg", (0.5, 0.45, 0.4), rough=0.6, size=512)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    driver(folder)
    mechanic(folder)
