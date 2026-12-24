#!/usr/bin/env python3
"""Writes the demo's creatures: a person, a dog and a spider with an idle
animation, and their materials.

    python3 tools/make_creatures.py [people]

Needs numpy and Pillow. The dog and the spider grow from the numbers below:
bones, and flesh around them. The person needs `people`, the folder
`package/assets` of `npm pack ara3d-data`; without it the person stays as it is.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import surfaces  # noqa: E402
from demo_kit.creature import Flesh, Rig, three_views  # noqa: E402
from demo_kit.people import Person  # noqa: E402
from demo_kit.scene import material  # noqa: E402
from demo_kit.shapes import UP, Mesh, unit  # noqa: E402

CONTENTS = HERE.parent / "contents"
SIDES = (("l", 1), ("r", -1))


def picture(name):
    return f'Some("textures/{name}")'


# --- The person ---------------------------------------------------------------

# Bones of the demo, the MakeHuman ones they stand for (what hangs on those
# comes along), and where they start and end: `(bone, head)` or `(bone, tail)`.
SPINE = {"pelvis": (["root", "spine05"], None, "spine05", "spine05"), "spine_01": (["spine04", "spine03"], "pelvis", "spine04", "spine03"),
         "spine_02": (["spine02", "spine01"], "spine_01", "spine02", "spine01"), "neck": (["neck01"], "spine_02", "neck01", "neck03"),
         "head": (["head"], "neck", "head", "head")}
LIMBS = {"clavicle": (["clavicle"], "spine_02", "clavicle", "shoulder01"), "upperarm": (["upperarm01"], "clavicle", "upperarm01", "upperarm02"),
         "lowerarm": (["lowerarm01"], "upperarm", "lowerarm01", "lowerarm02"), "hand": (["wrist"], "lowerarm", "wrist", "finger3-1"),
         "thigh": (["upperleg01"], "pelvis", "upperleg01", "upperleg02"), "calf": (["lowerleg01"], "thigh", "lowerleg01", "lowerleg02"),
         "foot": (["foot"], "calf", "foot", "foot"), "ball": ([f"toe{i}-1" for i in range(1, 6)], "foot", "toe2-1", "toe2-3")}
CLOTHES = {"overalls": "outfit_male_worksuit01", "shoes": "shoes_shoes03", "hair": "hair_short02", "eyes": "eyes_high-poly",
           "brows": "eyebrows_eyebrow006", "lashes": "eyelashes_eyelashes01"}


def person(people):
    someone = Person(people, {
        "macrodetails/caucasian-male-young": 1.0, "macrodetails/universal-male-young-averagemuscle-averageweight": 1.0,
        "macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions": 0.6,
        "expression/units/caucasian/mouth-corner-puller": 0.25})
    curl = {f"finger{f}-{k}.{s}": (way * bend, "z") for f in range(2, 6) for k, bend in ((1, 14), (2, 22), (3, 16)) for s, way in (("L", -1), ("R", 1))}
    someone.pose({"upperarm01.L": (-41, "z"), "upperarm01.R": (41, "z"), "lowerarm01.L": (-14, "x"), "lowerarm01.R": (-14, "x"), **curl})

    rig, groups = Rig("person"), {"root": []}
    rig.bone("root", None, [0, 0, 0], [0, 0.1, 0])

    def bone(name, bones, parent, first, last):
        groups[name] = bones
        head, tail = someone.bone_ends(first)[0], someone.bone_ends(last)[1]
        rig.bone(name, parent or "root", head, tail)

    for name, row in SPINE.items():
        bone(name, *row)
    for n, side in (("l", ".L"), ("r", ".R")):
        for name, (bones, parent, first, last) in LIMBS.items():
            bone(f"{name}_{n}", [b + side for b in bones], f"{parent}_{n}" if parent in LIMBS else parent, first + side, last + side)
    carried = someone.carried_by(groups)

    hidden = []
    for name, piece in CLOTHES.items():
        surface, covers, follows = someone.wear(piece, carried)
        hidden += covers
        if name == "eyes":
            surface = surface.where(lambda uv: (uv[..., 0] < 0.87) | (uv[..., 1] > 0.13))
        if name in ("overalls", "shoes"):
            surface, follows = surface.finer_with(follows)
        attach(rig, name, surface, follows)
    skin, follows = someone.body(hidden).finer_with(carried)
    attach(rig, "skin", skin, follows)

    for n, s in SIDES:
        rig.idle(f"upperarm_{n}", [0, 0, 1], 2 * s, 1, 0.1)
        rig.idle(f"lowerarm_{n}", [1, 0, 0], -4, 1, 0.2)
    rig.idle("spine_02", [1, 0, 0], 1.5, 1)
    rig.idle("head", [0, 1, 0], 14, 1, 0.3)
    rig.write(CONTENTS / "meshes" / "person.glb")

    out = CONTENTS / "textures"
    out.mkdir(exist_ok=True)
    photo = lambda name, to, size=1024: Image.open(people / "textures" / name).convert("RGB").resize((size, size), Image.LANCZOS).save(out / to, quality=88, subsampling=0)
    photo("skin_young_caucasian_male.jpg", "skin.jpg", 2048)
    photo("outfit_male_worksuit01.jpg", "overalls.jpg")
    photo("outfit_male_worksuit01_normal.jpg", "overalls_normal.jpg")
    photo("outfit_shoes03.jpg", "shoes.jpg", 512)
    photo("eyes_brown.png", "eyes.jpg", 512)
    surfaces.skin_grain(out / "skin_normal.jpg", 1024)
    for name, file in (("hair", "hair_short02.png"), ("brows", "eyebrows_eyebrow006.png"), ("lashes", "eyelashes_eyelashes01.png")):
        Image.open(people / "textures" / file).convert("RGBA").resize((512, 512), Image.LANCZOS).save(out / f"{name}.png")
    make = lambda name, color=(1, 1, 1), rough=0.8, **more: material(CONTENTS / "materials", name, color, rough=rough, **more)
    make("skin", (0.92, 0.80, 0.74), 0.55, base_color_texture=picture("skin.jpg"), normal_texture=picture("skin_normal.jpg"))
    make("overalls", (0.62, 0.70, 0.86), 0.9, base_color_texture=picture("overalls.jpg"), normal_texture=picture("overalls_normal.jpg"))
    make("shoes", (1, 1, 1), 0.6, base_color_texture=picture("shoes.jpg"))
    make("eyes", (1, 1, 1), 0.12, base_color_texture=picture("eyes.jpg"))
    cut = {"blend_mode": "Mask", "alpha_cutoff": "0.4", "double_sided": "true"}
    make("hair", (0.62, 0.45, 0.33), 0.55, base_color_texture=picture("hair.png"), **cut)
    soft = {"blend_mode": "Blend", "double_sided": "true"}
    make("brows", (0.30, 0.20, 0.14, 0.85), 0.8, base_color_texture=picture("brows.png"), **soft)
    make("lashes", (0.2, 0.15, 0.12), 0.8, base_color_texture=picture("lashes.png"), **soft)


def attach(rig, name, surface, follows):
    (points, normals, uvs, faces), behind = surface.corners(name, {})
    rig.add(name, points, normals, uvs, faces, follows[behind])


# --- The dog --------------------------------------------------------------------

def dog():
    rig = Rig("dog")
    rig.bone("root", None, [0, 0, 0], [0, 0.1, 0])
    rig.bone("pelvis", "root", [0, 0.55, -0.26], [0, 0.56, -0.12])
    rig.bone("spine", "pelvis", [0, 0.56, -0.08], [0, 0.56, 0.08])
    rig.bone("chest", "spine", [0, 0.56, 0.12], [0, 0.55, 0.26])
    rig.bone("neck", "chest", [0, 0.62, 0.32], [0, 0.74, 0.42])
    rig.bone("head", "neck", [0, 0.78, 0.45], [0, 0.77, 0.52])
    rig.bone("jaw", "head", [0, 0.745, 0.54], [0, 0.735, 0.66])
    rig.bone("tail_01", "pelvis", [0, 0.6, -0.36], [0, 0.56, -0.50])
    rig.bone("tail_02", "tail_01", [0, 0.55, -0.52], [0, 0.42, -0.62])
    for n, s in SIDES:
        rig.bone(f"ear_{n}", "head", [0.055 * s, 0.84, 0.44], [0.085 * s, 0.93, 0.43])
        rig.bone(f"front_upper_{n}", "chest", [0.1 * s, 0.5, 0.26], [0.1 * s, 0.31, 0.235])
        rig.bone(f"front_lower_{n}", f"front_upper_{n}", [0.1 * s, 0.29, 0.235], [0.1 * s, 0.09, 0.26])
        rig.bone(f"front_paw_{n}", f"front_lower_{n}", [0.1 * s, 0.05, 0.265], [0.1 * s, 0.034, 0.31])
        rig.bone(f"hind_upper_{n}", "pelvis", [0.09 * s, 0.5, -0.27], [0.1 * s, 0.32, -0.235])
        rig.bone(f"hind_lower_{n}", f"hind_upper_{n}", [0.1 * s, 0.3, -0.23], [0.1 * s, 0.09, -0.29])
        rig.bone(f"hind_paw_{n}", f"hind_lower_{n}", [0.1 * s, 0.05, -0.29], [0.1 * s, 0.034, -0.24])

    f = Flesh(rig, 0.045)
    f.limb("pelvis", [0, 0.56, -0.30], [0, 0.575, -0.14], 0.098, 0.100, 0.92)
    f.limb("spine", [0, 0.575, -0.10], [0, 0.57, 0.08], 0.096, 0.112, 0.90)
    f.limb("chest", [0, 0.56, 0.10], [0, 0.56, 0.24], 0.125, 0.112, 0.88)
    f.limb("chest", [0, 0.49, 0.14], [0, 0.50, 0.26], 0.085, 0.070, 0.85)
    f.limb("neck", [0, 0.61, 0.27], [0, 0.75, 0.41], 0.098, 0.066, 0.90)
    f.limb("head", [0, 0.79, 0.44], [0, 0.785, 0.485], 0.072, 0.066, 1.02)
    f.limb("head", [0, 0.775, 0.50], [0, 0.755, 0.645], 0.046, 0.028, 0.98, 0.035)
    f.limb("jaw", [0, 0.742, 0.52], [0, 0.732, 0.625], 0.026, 0.017, 1.1, 0.012)
    f.limb("tail_01", *rig.ends["tail_01"], 0.034, 0.042, 1.0)
    f.limb("tail_02", *rig.ends["tail_02"], 0.042, 0.014, 1.0)
    for n, s in SIDES:
        # The cheeks and brows, then an ear: a flat, pointed leaf.
        f.limb(f"head", [0.036 * s, 0.77, 0.47], [0.030 * s, 0.765, 0.50], 0.036, 0.030, 1.0, 0.03)
        f.limb(f"head", [0.030 * s, 0.822, 0.492], [0.026 * s, 0.818, 0.50], 0.020, 0.018, 1.0, 0.03)
        for k, (dx, dz, r) in enumerate(((-0.012, 0.0, 0.022), (0.012, 0.0, 0.022), (0.0, 0.0, 0.026))):
            f.limb(f"ear_{n}", [(0.050 + dx) * s, 0.838, 0.435 + dz], [0.070 * s, 0.925, 0.432], r * 0.75, 0.007, 1.0, 0.014)
        f.limb(f"front_upper_{n}", [0.085 * s, 0.55, 0.20], [0.098 * s, 0.42, 0.255], 0.072, 0.055, 0.80)
        f.limb(f"front_upper_{n}", [0.098 * s, 0.42, 0.25], [0.1 * s, 0.30, 0.232], 0.050, 0.033)
        f.limb(f"front_lower_{n}", [0.1 * s, 0.30, 0.232], [0.1 * s, 0.09, 0.255], 0.032, 0.022, 1.0, 0.02)
        f.limb(f"front_paw_{n}", [0.1 * s, 0.045, 0.262], [0.1 * s, 0.032, 0.305], 0.032, 0.028, 1.1, 0.02)
        f.limb(f"hind_upper_{n}", [0.075 * s, 0.53, -0.26], [0.098 * s, 0.33, -0.215], 0.092, 0.048, 0.78)
        f.limb(f"hind_lower_{n}", [0.1 * s, 0.32, -0.22], [0.1 * s, 0.17, -0.315], 0.044, 0.024, 1.0, 0.025)
        f.limb(f"hind_lower_{n}", [0.1 * s, 0.17, -0.315], [0.1 * s, 0.07, -0.295], 0.024, 0.021, 1.0, 0.02)
        f.limb(f"hind_paw_{n}", [0.1 * s, 0.043, -0.29], [0.1 * s, 0.031, -0.235], 0.031, 0.027, 1.1, 0.02)
        for paw, z in ((f"front_paw_{n}", 0.325), (f"hind_paw_{n}", -0.215)):
            for i in (-1.5, -0.5, 0.5, 1.5):
                f.limb(paw, [(0.1 + 0.0145 * i) * s, 0.024, z - 0.02], [(0.1 + 0.0155 * i) * s, 0.015, z + 0.006 - 0.004 * abs(i)], 0.0115, 0.0100, 1.0, 0.007)
    points, normals, faces = f.skin(0.0065)
    low, high = np.array([-0.17, 0.0, -0.70]), np.array([0.17, 0.96, 0.70])
    which, uv, faces = three_views(points, normals, faces, low, high)
    rig.add("coat", points[which], normals[which], uv, faces, f.follows(points)[which])

    small = Mesh()
    small.lathe("nose", [(0.0, -0.013), (0.010, -0.010), (0.0145, 0.0), (0.011, 0.009), (0.0, 0.012)], (0, 0.764, 0.672), 20, crease=80)
    rig.put("nose", small, "head")
    small = Mesh()
    for _, s in SIDES:
        small.lathe("dog eyes", [(0.011 * np.sin(t), -0.011 * np.cos(t)) for t in np.linspace(0, np.pi, 11)], (0.0345 * s, 0.806, 0.517), 20, crease=80)
    rig.put("dog eyes", small, "head")

    for n, s in SIDES:
        rig.idle(f"ear_{n}", [0, 0, 1], 8 * s, 2, 0.2)
    rig.idle("tail_01", [0, 1, 0], 22, 6)
    rig.idle("tail_02", [0, 1, 0], 34, 6, 0.95)
    rig.idle("head", [0, 1, 0], 12, 1)
    rig.idle("neck", [1, 0, 0], 3, 1, 0.3)
    rig.write(CONTENTS / "meshes" / "dog.glb")
    dog_coat(low, high)
    material(CONTENTS / "materials", "coat", surface="coat", metal=0.0)
    material(CONTENTS / "materials", "nose", (0.012, 0.011, 0.012), rough=0.35)
    material(CONTENTS / "materials", "dog eyes", (0.035, 0.014, 0.006), rough=0.05)


def dog_coat(low, high, n=1536):
    """A shepherd: black saddle and muzzle, tan sides, pale belly and paws."""
    third = n // 3
    down, right = (np.mgrid[0:third, 0:n] + 0.5) / [[[third]], [[n]]]
    strand = np.random.default_rng(3).standard_normal((n, n))
    lying, hanging = (surfaces.blur(strand if a else strand.T, 1.0) for a in (1, 0))
    streak = lambda field, along_x: smear(field, 22 if along_x else 1.2, 1.2 if along_x else 22)
    lying, hanging = streak(lying, True), streak(hanging, False)
    patch = surfaces.noise(n, 5, 14)
    black, tan, pale = np.array([0.075, 0.062, 0.055]), np.array([0.52, 0.35, 0.19]), np.array([0.80, 0.66, 0.46])
    color, hairs = np.zeros((n, n, 3)), np.zeros((n, n))
    step = surfaces.smooth
    for view in range(3):
        here = slice(view * third, (view + 1) * third)
        spread, rough = patch[here], (lying[here] if view != 2 else hanging[here])
        a, b = np.clip((right - 0.02) / 0.96, 0, 1), np.clip((down - 0.02) / 0.96, 0, 1)
        z = high[2] - a * (high[2] - low[2]) if view != 2 else np.full_like(a, 0.3)
        y = high[1] - b * (high[1] - low[1]) if view != 1 else np.full_like(a, 0.62)
        x = {0: 0.06, 1: b * high[0], 2: a * high[0]}[view]
        z, y = z + 0.012 * spread, y + 0.012 * spread
        head = step(z, 0.36, 0.42) * step(y, 0.66, 0.72) if view != 2 else step(y, 0.70, 0.74)
        saddle = step(y, 0.525, 0.585) * step(z, -0.42, -0.34) * (1 - step(z, 0.24, 0.36)) if view == 0 else step(0.10 - x, 0.0, 0.05) * (1 - step(z, 0.30, 0.42)) if view == 1 else 0 * a
        belly = (1 - step(y, 0.46, 0.52)) * step(z, -0.16, -0.10) * (1 - step(z, 0.16, 0.30)) if view == 0 else 0 * a
        chest = step(z, 0.24, 0.32) * (1 - step(y, 0.50, 0.66)) * step(y, 0.36, 0.42) if view == 0 else step(0.09 - x, 0, 0.04) * step(y, 0.36, 0.44) * (1 - step(y, 0.60, 0.68)) if view == 2 else 0 * a
        paws = 1 - step(y, 0.06, 0.16)
        muzzle = step(z, 0.535, 0.585) if view != 2 else step(0.036 - x, 0, 0.014) * step(y, 0.70, 0.72) * (1 - step(y, 0.782, 0.80))
        ears = step(y, 0.865, 0.90)
        tail = (1 - step(z, -0.56, -0.44)) * 0.8 if view != 2 else 0 * a
        brows = np.exp(-(((z - 0.50) / 0.012) ** 2 + ((y - 0.835) / 0.010) ** 2)) if view == 0 else 0 * a
        c = np.broadcast_to(tan, (*a.shape, 3)).copy()
        for amount, to in ((np.maximum(np.maximum(belly, chest), paws) * 0.75, pale), (saddle, black), (tail, black),
                           (muzzle * head * 0.92, black), (ears * 0.85, black), (brows * 0.7, pale)):
            c += (to - c) * np.clip(amount, 0, 1)[..., None]
        color[here] = c * (1 + 0.20 * rough + 0.06 * spread)[..., None]
        hairs[here] = rough
    surfaces.save(CONTENTS / "textures", "coat", color, 0.0011 * hairs, 1.4, 0.78 - 0.05 * hairs)


def smear(field, x, y):
    fy, fx = np.fft.fftfreq(field.shape[0])[:, None], np.fft.fftfreq(field.shape[1])[None]
    out = np.fft.ifft2(np.fft.fft2(field) * np.exp(-2 * np.pi**2 * ((fx * x) ** 2 + (fy * y) ** 2))).real
    return out / out.std()


# --- The spider -------------------------------------------------------------------

def spider():
    rig = Rig("spider")
    rig.bone("root", None, [0, 0, 0], [0, 0.1, 0])
    rig.bone("thorax", "root", [0, 0.42, -0.04], [0, 0.42, 0.12])
    rig.bone("abdomen", "thorax", [0, 0.46, -0.18], [0, 0.54, -0.42])
    rig.bone("head", "thorax", [0, 0.42, 0.24], [0, 0.4, 0.3])
    f = Flesh(rig, 0.03)
    f.limb("thorax", [0, 0.43, -0.06], [0, 0.435, 0.12], 0.105, 0.110, 1.18)
    f.limb("abdomen", [0, 0.47, -0.21], [0, 0.535, -0.40], 0.115, 0.185, 1.05)
    f.limb("abdomen", [0, 0.53, -0.42], [0, 0.49, -0.60], 0.165, 0.045, 1.0)
    f.limb("head", [0, 0.44, 0.17], [0, 0.435, 0.25], 0.078, 0.062, 1.15)
    bands = []
    for n, s in SIDES:
        f.limb("head", [0.034 * s, 0.415, 0.26], [0.036 * s, 0.375, 0.335], 0.034, 0.028, 1.0, 0.012)
        f.limb("head", [0.036 * s, 0.360, 0.345], [0.026 * s, 0.300, 0.330], 0.014, 0.003, 1.0, 0.006)
        reach = [np.array(p) for p in ([0.070 * s, 0.41, 0.22], [0.125 * s, 0.455, 0.36], [0.115 * s, 0.33, 0.47])]
        f.limb("head", reach[0], reach[1], 0.022, 0.020, 1.0, 0.012)
        f.limb("head", reach[1], reach[2], 0.020, 0.017, 1.0, 0.010)
    for i, (angle, z) in enumerate(((58, 0.13), (20, 0.05), (-20, -0.03), (-58, -0.1))):
        for n, s in SIDES:
            d = np.array([np.cos(np.radians(angle)) * s, 0, np.sin(np.radians(angle))])
            hip = np.array([0.1 * s, 0.42, z])
            knee, ankle, tip = hip + d * 0.28 + UP * 0.2, hip + d * 0.6 - UP * 0.12, hip + d * 0.72 - UP * 0.395
            a, b, c = (f"leg_{i}_{n}_{k}" for k in "abc")
            rig.bone(a, "thorax", hip, knee)
            rig.bone(b, a, knee, ankle)
            rig.bone(c, b, ankle, tip)
            mid = hip + d * 0.05 + UP * 0.01
            f.limb(a, hip - d * 0.02, mid, 0.036, 0.034, 1.0, 0.02)
            f.limb(a, mid, hip + (knee - hip) * 0.55, 0.032, 0.038, 1.0, 0.015)
            f.limb(a, hip + (knee - hip) * 0.55, knee, 0.038, 0.026, 1.0, 0.015)
            f.limb(b, knee, knee + (ankle - knee) * 0.35, 0.027, 0.034, 1.0, 0.012)
            f.limb(b, knee + (ankle - knee) * 0.35, ankle, 0.034, 0.021, 1.0, 0.012)
            f.limb(c, ankle, ankle + (tip - ankle) * 0.4, 0.021, 0.023, 1.0, 0.010)
            f.limb(c, ankle + (tip - ankle) * 0.4, tip, 0.023, 0.013, 1.0, 0.010)
            bands += [(knee, 0.052), (ankle, 0.042), (hip + (knee - hip) * 0.32, 0.028)]
    points, normals, faces = f.skin(0.0068)
    middle = points[faces].mean(1)
    orange = np.zeros(len(faces), bool)
    for at, r in bands:
        orange |= np.linalg.norm(middle - at, axis=1) < r + 0.004 * np.sin(middle @ [210, 170, 190])
    follows = f.follows(points, 0.012)
    tangent = np.array([0.0, 0.7, 0.7])
    for name, keep in (("spider", ~orange), ("spider bands", orange)):
        used, back = np.unique(faces[keep], return_inverse=True)
        p, m = points[used], normals[used]
        round_ = np.arctan2(m[:, 0], m[:, 1])
        uv = np.column_stack([round_ * 0.9, (p @ tangent) * 6])
        rig.add(name, p, m, uv, back.reshape(-1, 3), follows[used])
    bristles(rig, points, normals, follows, orange, faces)

    eyes = Mesh()
    for x, y, z, r in ((0.014, 0.505, 0.268, 0.0125), (0.036, 0.500, 0.258, 0.0095), (0.020, 0.488, 0.286, 0.0085), (0.046, 0.486, 0.262, 0.0070)):
        for _, s in SIDES:
            eyes.lathe("spider eyes", [(r * np.sin(t), -r * np.cos(t)) for t in np.linspace(0, np.pi, 9)], onto(f, np.array([x * s, y, z])), 14, crease=80)
    rig.put("spider eyes", eyes, "head")
    rig.idle("abdomen", [1, 0, 0], 4, 2)
    rig.idle("head", [0, 1, 0], 5, 1)
    rig.write(CONTENTS / "meshes" / "spider.glb")

    n = 512
    fuzz = smear(np.random.default_rng(8).standard_normal((n, n)), 1.0, 9)
    for name, tone in (("spider", (0.115, 0.085, 0.075)), ("spider_bands", (0.80, 0.34, 0.08))):
        surfaces.save(CONTENTS / "textures", name, np.array(tone) * (1 + 0.30 * fuzz)[..., None], 0.0004 * fuzz, 0.16, 0.72 + 0.06 * fuzz)
        material(CONTENTS / "materials", name.replace("_", " "), surface=name, metal=0.0)
    material(CONTENTS / "materials", "spider eyes", (0.006, 0.006, 0.008), rough=0.04)
    for name, tone in (("bristles", (0.11, 0.075, 0.06)), ("pale bristles", (0.62, 0.30, 0.12))):
        material(CONTENTS / "materials", name, tone, rough=0.6, double_sided="true")


def onto(flesh, p):
    """The point of the skin next to `p`."""
    for _ in range(4):
        p = p - flesh.slope(p[None])[0] * flesh.field(p[None])[0]
    return p


def bristles(rig, points, normals, follows, orange, faces, count=9000):
    rng = np.random.default_rng(4)
    pale = np.zeros(len(points), bool)
    pale[faces[orange]] = True
    big = np.zeros(len(points), bool)
    big[follows[:, rig.index["abdomen"]] > 0.5] = True
    for name, mask in (("bristles", ~pale), ("pale bristles", pale)):
        roots = rng.choice(np.flatnonzero(mask), int(count * (0.8 if name == "bristles" else 0.2)))
        p, m = points[roots], normals[roots]
        lean = unit(m + rng.normal(0, 0.30, m.shape) + [0, -0.12, -0.25])
        long = rng.uniform(0.012, 0.030, len(roots)) * np.where(big[roots], 1.5, 1.0)
        side = unit(np.cross(lean, rng.normal(0, 1, m.shape))) * 0.0011
        tri = np.stack([p - side, p + side, p + lean * long[:, None]], 1).reshape(-1, 3)
        rig.add(name, tri, np.repeat(unit(m + lean), 3, 0), np.zeros((len(tri), 2)), np.arange(len(tri)).reshape(-1, 3), np.repeat(follows[roots], 3, 0))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        person(Path(sys.argv[1]))
    dog()
    spider()
