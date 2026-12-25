#!/usr/bin/env python3
"""Writes the four players: two people, how they move, and a shirt for each
color.

    python3 tools/make_people.py people

Needs numpy and Pillow, and `people`: the folder `package/assets` of
`npm pack ara3d-data`.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit.actor import actor, cloth, dyed, looks  # noqa: E402
from demo_kit.poses import jog, standing, throw  # noqa: E402

CONTENTS = HERE.parent / "contents"
FACE = {"eyes": "eyes_high-poly", "brows": "eyebrows_eyebrow006", "lashes": "eyelashes_eyelashes01"}
SHIRTS = {"red": (0.80, 0.13, 0.11), "blue": (0.13, 0.32, 0.80), "green": (0.15, 0.56, 0.22), "yellow": (0.95, 0.70, 0.12)}
TROUSERS = (0.27, 0.23, 0.21)


def shirts(people, whose, colors):
    everywhere, shirt = lambda x, y: y < 2, lambda x, y: (y < 0.41) | (x > 0.76)
    for color in colors:
        dyed(CONTENTS, people, f"{whose} {color}", "outfit_male_casualsuit04_dye.jpg", [(everywhere, TROUSERS), (shirt, SHIRTS[color])],
             cover=((0.56, 0.17, 0.075), (0.17, 0.17)))


def man(people):
    rig = actor("man", people, {
        "macrodetails/caucasian-male-young": 1.0, "macrodetails/universal-male-young-averagemuscle-averageweight": 1.0,
        "macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions": 0.6},
        {"clothes": "outfit_male_casualsuit04", "shoes": "shoes_shoes03", "hair": "hair_short02", **FACE}, "man ", 1.5)
    looks(CONTENTS, people, "man ")
    cloth(CONTENTS, people, "man shoes", "outfit_shoes03.jpg", (0.35, 0.22, 0.16), rough=0.6, size=512)
    shirts(people, "man", ("red", "green"))
    return rig


def woman(people):
    rig = actor("woman", people, {
        "macrodetails/caucasian-female-young": 1.0, "macrodetails/universal-female-young-averagemuscle-averageweight": 1.0,
        "macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions": 0.6,
        "expression/units/caucasian/mouth-corner-puller": 0.35},
        {"clothes": "outfit_male_casualsuit04", "shoes": "shoes_shoes03", "hair": "hair_ponytail01", **FACE}, "woman ", 1.5)
    looks(CONTENTS, people, "woman ", "skin_young_caucasian_female.jpg", hair="hair_ponytail01.png", eyes="eyes_deepblue.png", dye=(0.55, 0.32, 0.20))
    cloth(CONTENTS, people, "woman shoes", "outfit_shoes03.jpg", (0.5, 0.45, 0.4), rough=0.6, size=512)
    shirts(people, "woman", ("blue", "yellow"))
    return rig


if __name__ == "__main__":
    for make in (man, woman):
        rig = make(Path(sys.argv[1]))
        rig.clip("idle", 6.0, standing(rig))
        rig.clip("jog", 0.68, jog(rig), 25)
        rig.clip("throw", 0.6, throw(rig), 19)
        rig.write(CONTENTS / "meshes" / f"{rig.name}.glb")
