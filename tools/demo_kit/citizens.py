"""The people of a rainy city at night: eight sorts of them, walking and
standing, some under an umbrella whose shaft is a lamp."""
from pathlib import Path

import numpy as np

from . import errands
from .actor import actor, cloth, looks
from .poses import SIDES, Pose, jog, standing
from .shapes import Mesh

FACE = {"eyes": "eyes_low-poly"}
AVERAGE = "averagemuscle-averageweight"


def shape(sex, origin="caucasian", age="young", tall=None):
    out = {f"macrodetails/{origin}-{sex}-{age}": 1.0, f"macrodetails/universal-{sex}-{age}-{AVERAGE}": 1.0,
           f"macrodetails/proportions/{sex}-{age}-{AVERAGE}-idealproportions": 0.6}
    if tall:
        out[f"macrodetails/height/{sex}-{age}-{AVERAGE}-{'max' if tall > 0 else 'min'}height"] = abs(tall)
    return out


# name: body, skin, clothes and their color, hair and its dye, what glows on
# them, umbrella
PEOPLE = {
    "clerk": (shape("male", "asian"), "asian_male", "outfit_male_elegantsuit01", (0.045, 0.040, 0.036), "hair_short02", (0.10, 0.09, 0.09), None, "warm"),
    "courier": (shape("male", "african", tall=0.3), "african_male", "outfit_male_worksuit01", (0.34, 0.20, 0.07), "hair_short04", (0.06, 0.05, 0.05), "gold", None),
    "punk": (shape("female", tall=0.2), "caucasian_female", "outfit_female_sportsuit01", (0.035, 0.030, 0.028), "hair_toigo_inverted_bob", (0.62, 0.52, 0.40), "red", None),
    "lady": (shape("female", "asian"), "asian_female", "outfit_toigo_female_double-breasted_suit", (0.66, 0.58, 0.46), "hair_toigo_blunt_bob_with_bangs", (0.05, 0.04, 0.05), None, "gold"),
    "drifter": (shape("male", tall=0.5), "caucasian_male", "outfit_male_casualsuit06", (0.14, 0.11, 0.08), "hair_short03", (0.35, 0.28, 0.22), None, None),
    "hacker": (shape("female", "african"), "african_female", "outfit_female_casualsuit02", (0.26, 0.17, 0.08), "hair_afro01", (0.09, 0.07, 0.06), "gold", None),
    "trader": (shape("male", tall=-0.2), "caucasian_male", "outfit_toigo_male_double-breasted_suit", (0.20, 0.03, 0.025), "hair_short01", (0.08, 0.06, 0.05), None, "white"),
    "singer": (shape("female"), "caucasian_female", "outfit_toigo_cut_out_dress", (0.60, 0.40, 0.13), "hair_long01", (0.20, 0.13, 0.09), None, "warm")}
HOLD, TOP = np.array([-0.17, 1.17, 0.27]), np.array([-0.10, 2.06, 0.14])


def under_umbrella(rig, pose):
    """The same movement with the right hand at the shaft."""
    def held(t):
        p = pose(t)
        p.reach("upperarm_r", "lowerarm_r", "hand_r", HOLD + [0, 0, -0.03], (-1, -0.8, -0.3))
        p.aim("hand_r", (0.35, 0.25, 0.9))
        return p
    return held


def umbrella(rig, glow):
    rig.bone("umbrella", "root", HOLD, TOP)
    stick, roof = Mesh({}), Mesh({})
    way = (TOP - HOLD) / np.linalg.norm(TOP - HOLD)
    stick.tube("stick", [HOLD - way * 0.10, TOP], 0.017, 8)
    r, high = 0.58, 0.20
    n = 8
    for k in range(n):
        a0, a1 = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
        for t0, t1 in ((0.0, 0.5), (0.5, 0.85), (0.85, 1.0)):
            point = lambda a, t: TOP + [r * t * np.cos(a), -high * t ** 2.2, r * t * np.sin(a)]
            quad = [point(a0, t0), point(a1, t0), point(a1, t1), point(a0, t1)]
            quad = quad if t0 else [quad[0], *quad[2:]]
            normal = np.cross(np.subtract(quad[1], quad[0]), np.subtract(quad[2], quad[0]))
            quad, normal = (quad, normal) if normal[1] > 0 else (quad[::-1], -normal)
            roof.polygon("roof", quad, normal)
            roof.polygon("roof", [np.subtract(q, [0, 0.006, 0]) for q in quad[::-1]], -normal)
    rig.put(f"glow {glow}", stick, "umbrella")
    rig.put("umbrella", roof, "umbrella")


def implants(rig, glow):
    """A band of light across the eyes."""
    a, b = (np.asarray(e, float) for e in rig.ends["head"])
    eyes = a + [0, 0.068, 0.0]
    visor = Mesh({})
    t = np.radians(np.linspace(-78, 78, 15))
    for u, v in zip(t, t[1:]):
        p = lambda w, y: eyes + [0.083 * np.sin(w), y, 0.028 + 0.090 * np.cos(w)]
        visor.polygon("band", [p(u, -0.011), p(v, -0.011), p(v, 0.013), p(u, 0.013)], (np.sin((u + v) / 2), 0, np.cos((u + v) / 2)))
    rig.put(f"glow {glow}", visor, "head")


def citizen(contents, people, name):
    body, skin, clothes, color, hair, dye, glow, shelter = PEOPLE[name]
    whose = f"{name} "
    shoes = "shoes_shoes03" if "female" not in skin else "shoes_shoes02"
    rig = actor(name, people, body, {"clothes": clothes, "shoes": shoes, "hair": hair, **FACE}, whose, 1.4, fine=False)
    walk, rest = errands.walk(rig), standing(rig)
    if shelter:
        umbrella(rig, shelter)
        walk, rest = under_umbrella(rig, walk), under_umbrella(rig, rest)
    if glow:
        implants(rig, glow)
    rig.clip("walk", 1.0, walk, 21)
    rig.clip("idle", 6.0, rest, 25)
    looks(contents, people, whose, f"skin_young_{skin}.jpg", (0.90, 0.80, 0.76), f"{hair}_dye.png" if (Path(people) / "textures" / f"{hair}_dye.png").exists() else f"{hair}.png", dye=dye)
    cloth(contents, people, whose + "shoes", shoes.replace("shoes_", "outfit_") + ".jpg", (0.10, 0.10, 0.10), rough=0.35, size=256)
    solid = f"{clothes}_dye"
    file = next(f"{solid}.{end}" for end in ("jpg", "png") if (Path(people) / "textures" / f"{solid}.{end}").exists())
    cloth(contents, people, whose + "clothes", file, color, rough=0.62, size=512)
    return rig


# --- Two who are looked at from near ---------------------------------------------------

YOUNG = {"macrodetails/caucasian-female-young": 1.0, f"macrodetails/universal-female-young-{AVERAGE}": 1.0, f"macrodetails/height/female-young-{AVERAGE}-maxheight": 0.15,
         f"macrodetails/proportions/female-young-{AVERAGE}-idealproportions": 0.8}
NEAR = {"eyes": "eyes_high-poly", "brows": "eyebrows_eyebrow001", "lashes": "eyelashes_eyelashes01"}


def heroine(contents, people, scalp):
    """Whom you play. Her hair is of single strands, so she has none here."""
    rig = actor("heroine", people, YOUNG, {"clothes": "outfit_toigo_female_double-breasted_suit", "shoes": "shoes_shoes06", **NEAR}, "heroine ")
    rig.split("heroine skin", "heroine scalp", scalp)
    implants(rig, "gold")
    rig.clip("idle", 6.0, standing(rig), 41)
    rig.clip("walk", 1.0, errands.walk(rig), 31)
    rig.clip("jog", 0.72, jog(rig), 31)
    rig.clip("sit", 5.0, errands.seated(rig), 11)
    looks(contents, people, "heroine ", "skin_young_caucasian_female.jpg", (0.82, 0.69, 0.63), eyes="eyes_ice.png")
    cloth(contents, people, "heroine clothes", "outfit_toigo_female_double-breasted_suit_dye.jpg", (0.040, 0.035, 0.032), rough=0.45)
    cloth(contents, people, "heroine shoes", "outfit_shoes06.jpg", (0.26, 0.17, 0.09), rough=0.35, size=512)
    return rig


def dance(rig):
    """Slow and turning, arms like water."""
    def pose(t):
        a = 2 * np.pi * t
        p = Pose(rig)
        p.moved = np.array([0.05 * np.sin(a), -0.05 - 0.03 * np.cos(2 * a), 0.02 * np.cos(a)])
        p.lean("pelvis", [0, 0, 1], 7 * np.sin(a))
        p.lean("pelvis", [0, 1, 0], 16 * np.sin(a + 0.6))
        p.lean("spine_01", [0, 0, 1], -10 * np.sin(a))
        p.lean("spine_02", [1, 0, 0], -6 + 5 * np.cos(2 * a))
        p.lean("spine_02", [0, 1, 0], 14 * np.sin(a - 0.5))
        p.lean("head", [0, 0, 1], 8 * np.sin(a + 1.2))
        p.lean("head", [1, 0, 0], -8)
        for n, s in SIDES:
            foot = rig.bones[rig.index[f"foot_{n}"]][2] + [0, 0.02 + 0.03 * max(0, s * np.sin(a)), 0.05 * s]
            p.reach(f"thigh_{n}", f"calf_{n}", f"foot_{n}", foot, (0.2 * s, 0, 1))
            errands.flat(p, n, 14)
            w = a + (0 if s > 0 else 2.2)
            p.aim(f"upperarm_{n}", (0.85 * s, 0.45 + 0.65 * np.sin(w), 0.25 * np.cos(w)))
            p.aim(f"lowerarm_{n}", (0.35 * s, 0.75 + 0.55 * np.sin(w - 0.7), 0.35 + 0.3 * np.cos(w - 0.5)))
            p.aim(f"hand_{n}", (0.55 * s, 0.35 + 0.8 * np.sin(w - 1.3), 0.35))
        return p
    return pose


def dancer(contents, people):
    """Only ever seen as light: no pictures of her."""
    rig = actor("dancer", people, YOUNG, {"clothes": "outfit_toigo_halter_dress_with_fluted_skirt", "hair": "hair_long01", "eyes": "eyes_low-poly"}, "dancer ", 0.3)
    rig.clip("dance", 9.0, dance(rig), 73)
    return rig
