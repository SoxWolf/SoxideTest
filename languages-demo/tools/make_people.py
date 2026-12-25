#!/usr/bin/env python3
"""Writes who stands in the market: the merchant, the guard and the cat, how
they move, and their materials.

    python3 tools/make_people.py people    # everybody
    python3 tools/make_people.py           # only the cat

Needs numpy and Pillow, and for the merchant and the guard `people`: the folder
`package/assets` of `npm pack ara3d-data`.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import palette, surfaces  # noqa: E402
from demo_kit.actor import actor, cloth, dyed, looks  # noqa: E402
from demo_kit.creature import Flesh, Rig, three_views  # noqa: E402
from demo_kit.poses import standing  # noqa: E402
from demo_kit.scene import material  # noqa: E402
from demo_kit.shapes import Mesh, turn  # noqa: E402

CONTENTS = HERE.parent / "contents"
SIDES = (("l", 1), ("r", -1))
FACE = {"eyes": "eyes_high-poly", "brows": "eyebrows_eyebrow006", "lashes": "eyelashes_eyelashes01"}
EVERYWHERE, SHIRT = lambda x, y: y < 2, lambda x, y: (y < 0.41) | (x > 0.76)
PRINT = ((0.56, 0.17, 0.075), (0.17, 0.17))  # covers what is printed on the shirt


# --- The merchant ----------------------------------------------------------------

def merchant(people):
    rig = actor("merchant", people, {
        "macrodetails/caucasian-male-young": 0.4, "macrodetails/caucasian-male-old": 0.6,
        "macrodetails/universal-male-young-averagemuscle-averageweight": 0.4, "macrodetails/universal-male-old-averagemuscle-maxweight": 0.6,
        "expression/units/caucasian/mouth-corner-puller": 0.45},
        {"clothes": "outfit_male_casualsuit04", "shoes": "shoes_shoes03", "hair": "hair_short02", **FACE}, "merchant ", 0.6)
    cover_head(rig, "merchant ", felt_hat)
    over(rig, "merchant clothes", "apron", lambda p, n: np.minimum(np.minimum(within(0.80, 1.36, p[:, 1]), 0.155 - np.abs(p[:, 0])), n[:, 2] * 0.1), 0.011)
    rig.clip("idle", 6.0, at_the_counter(rig))
    rig.write(CONTENTS / "meshes" / "merchant.glb")
    looks(CONTENTS, people, "merchant ", "skin_middleage_caucasian_male.jpg", dye=(0.40, 0.33, 0.28))
    dyed(CONTENTS, people, "merchant clothes", "outfit_male_casualsuit04_dye.jpg", [(EVERYWHERE, (0.27, 0.23, 0.21)), (SHIRT, (0.34, 0.46, 0.53))], cover=PRINT)
    cloth(CONTENTS, people, "merchant shoes", "outfit_shoes03.jpg", (0.35, 0.22, 0.16), rough=0.6, size=512)


def at_the_counter(rig):
    """Hands on the counter, a nod to who comes by."""
    ease = standing(rig)

    def pose(t):
        p = ease(t)
        p.lean("spine_01", [1, 0, 0], 5)
        p.lean("spine_02", [1, 0, 0], 4)
        p.lean("head", [1, 0, 0], -9 + 5 * np.sin(4 * np.pi * t))
        for n, s in SIDES:
            p.reach(f"upperarm_{n}", f"lowerarm_{n}", f"hand_{n}", (0.27 * s, 1.135, 0.40), (s, -0.4, -0.5))
            p.aim(f"hand_{n}", (-0.25 * s, -0.42, 0.85))
        return p
    return pose


# --- The guard ----------------------------------------------------------------------

GRIP = np.array([-0.36, 1.16, 0.26])  # where the right hand holds the spear


def guard(people):
    rig = actor("guard", people, {
        "macrodetails/caucasian-male-young": 1.0, "macrodetails/universal-male-young-maxmuscle-averageweight": 0.7,
        "macrodetails/universal-male-young-averagemuscle-averageweight": 0.3},
        {"clothes": "outfit_male_casualsuit04", "boots": "shoes_shoes02", "hair": "hair_short02", **FACE}, "guard ", 2.6)
    # A leather coat over the shirt, a belt over the coat.
    over(rig, "guard clothes", "guard coat", lambda p, n: np.minimum(within(0.86, 1.50, p[:, 1]), 0.205 - np.abs(p[:, 0])), 0.014)
    over(rig, "guard clothes", "guard belt", lambda p, n: np.minimum(within(1.005, 1.075, p[:, 1]), 0.205 - np.abs(p[:, 0])), 0.024)
    cover_head(rig, "guard ", kettle_hat)
    rig.bone("spear", "root", GRIP * [1, 0, 1], GRIP)
    wear(rig, spear(), "spear", GRIP * [1, 0, 1])
    rig.clip("idle", 7.0, on_watch(rig))
    rig.write(CONTENTS / "meshes" / "guard.glb")
    looks(CONTENTS, people, "guard ", eyes="eyes_grey.png", dye=(0.30, 0.20, 0.14))
    dyed(CONTENTS, people, "guard clothes", "outfit_male_casualsuit04_dye.jpg", [(EVERYWHERE, (0.20, 0.19, 0.20)), (SHIRT, (0.52, 0.09, 0.07))], cover=PRINT)
    cloth(CONTENTS, people, "guard boots", "outfit_shoes02.jpg", (0.62, 0.48, 0.36), rough=0.6, size=512)
    material(CONTENTS / "materials", "guard coat", (0.115, 0.055, 0.028), rough=0.5, normal_texture='Some("textures/guard clothes_normal.jpg")')
    material(CONTENTS / "materials", "guard belt", (0.03, 0.018, 0.012), rough=0.4)


def on_watch(rig):
    ease = standing(rig)

    def pose(t):
        p = ease(t)
        p.reach("upperarm_r", "lowerarm_r", "hand_r", GRIP + [0.030, -0.03, -0.065], (-1, -0.6, -0.5))
        p.aim("hand_r", (-0.30, 0.10, 0.95))
        return p
    return pose


def spear(long=2.25):
    m = Mesh()
    m.lathe("spear shaft", [(0.0, 0.0), (0.015, 0.01), (0.017, long * 0.5), (0.014, long - 0.32)], sides=14)
    m.lathe("steel", [(0.020, long - 0.42), (0.022, long - 0.40), (0.017, long - 0.27), (0.009, long - 0.25)], sides=14)
    blade = [(0.007, long - 0.27), (0.036, long - 0.19), (0.026, long - 0.09), (0.0, long)]
    for s in (-1, 1):
        for side in (-1, 1):
            rows = [[(side * w, y, 0), (0, y, s * (0.006 if w else 0))] for w, y in blade]
            m.grid("steel", rows, np.zeros((4, 2, 2)), flip=side * s > 0, normals=np.tile([side * 0.3, 0, s], (4, 2, 1)))
    return m


def kettle_hat(half):
    """An iron hat with a brim; its top is a finger above the origin."""
    m, (x, _, z) = Mesh(), half + 0.010
    a = np.linspace(0, 2 * np.pi, 49)
    outline = [(0.0, 0.030), (0.30, 0.026), (0.62, 0.008), (0.86, -0.030), (0.98, -0.078), (1.0, -0.092), (1.45, -0.125), (1.47, -0.131), (1.0, -0.102)]
    rows = [np.stack([(x + 0.0) * r * np.cos(a), 0 * a + y, -z * r * np.sin(a)], -1) for r, y in outline]
    m.grid("hat iron", rows, [[(b, y) for b in a] for _, y in outline], closed=True, flip=True)
    m.tube("hat iron", np.stack([1.46 * x * np.cos(a), 0 * a - 0.128, -1.46 * z * np.sin(a)], -1), 0.0045, 6, False)
    m.tube("hat iron", [(0, y + 0.002, z * r) for r, y in reversed(outline[:6])] + [(0, y + 0.002, -z * r) for r, y in outline[:6]], 0.005, 6)
    return m


def cover_head(rig, whose, hat):
    """`hat(half)` for half the size of head and hair together, its origin at
    their top."""
    skin, hair = (np.concatenate([part[0] for part in rig.parts[whose + name]]) for name in ("skin", "hair"))
    points = np.concatenate([skin, hair])
    # The crown only: not the ears, the nose and the hair in the neck.
    top = points[:, 1].max()
    crown = points[points[:, 1] > top - 0.10]
    low, high = crown.min(0), crown.max(0)
    wear(rig, hat((high - low) / 2), "head", ((low[0] + high[0]) / 2, top, (low[2] + high[2]) / 2))


def felt_hat(half):
    """Soft, with a wide brim that dips in front and a band."""
    m, (x, _, z) = Mesh(), half + 0.006
    a = np.linspace(0, 2 * np.pi, 65)
    outline = [(0.0, 0.034), (0.45, 0.040), (0.78, 0.036), (0.92, 0.018), (0.98, -0.020), (1.02, -0.074), (1.10, -0.084), (1.35, -0.086), (1.62, -0.076), (1.64, -0.080), (1.35, -0.092), (1.0, -0.088)]
    rows = []
    for r, y in outline:
        brim = np.clip((r - 1.05) / 0.55, 0, 1)
        pinch = 0.022 * np.exp(-((x * r * np.cos(a)) / 0.022) ** 2) * (r < 0.95)
        rows.append(np.stack([x * r * np.cos(a), y - pinch + brim * (0.030 * np.cos(a) ** 2 - 0.022 * np.sin(-a).clip(0)), -z * r * np.sin(a)], -1))
    m.grid("felt", rows, [[(b * 0.1, k * 0.03) for b in a] for k in range(len(outline))], closed=True, flip=True)
    band = [np.stack([x * r * np.cos(a), 0 * a + y, -z * r * np.sin(a)], -1) for r, y in ((1.012, -0.040), (1.038, -0.078))]
    m.grid("boot leather", band, np.zeros((2, 65, 2)), closed=True, flip=True)
    return m


def over(rig, below, name, where, thick):
    """Another layer over part of a piece of clothing. `where`: for points and
    the way they look, how far inside its rim they are, in metres. Beyond the
    rim it dips under the cloth below, which cuts it off cleanly."""
    layers = []
    for points, normals, uvs, faces, bones, share in rig.parts[below]:
        faces, inside = faces.reshape(-1, 3), where(points, normals)
        push = np.clip(inside * 1.2, -0.012, thick)
        layers.append((points + normals * push[:, None], normals, uvs, faces[(inside[faces] > -0.008).any(1)].reshape(-1), bones, share))
    rig.parts[name] = layers


def within(low, high, value):
    return np.minimum(value - low, high - value)


def wear(rig, mesh, bone, at):
    """A stiff mesh of several materials on one bone."""
    for name, part in mesh.parts.items():
        piece, placed = Mesh(), Mesh()
        piece.parts = {name: part}
        placed.put(piece, at)
        rig.put(name, placed, bone)


# --- The cat --------------------------------------------------------------------------

def cat():
    """It sits, its tail around its paws."""
    rig = Rig("cat")
    rig.bone("root", None, [0, 0, 0], [0, 0.05, 0])
    rig.bone("hips", "root", [0, 0.06, -0.07], [0, 0.12, -0.05])
    rig.bone("chest", "hips", [0, 0.14, -0.03], [0, 0.22, 0.02])
    rig.bone("neck", "chest", [0, 0.235, 0.03], [0, 0.27, 0.045])
    rig.bone("head", "neck", [0, 0.285, 0.05], [0, 0.295, 0.10])
    rig.bone("tail_1", "root", [0.05, 0.022, -0.13], [0.11, 0.020, -0.08])
    rig.bone("tail_2", "tail_1", [0.12, 0.020, -0.06], [0.125, 0.018, 0.03])
    rig.bone("tail_3", "tail_2", [0.12, 0.018, 0.045], [0.07, 0.018, 0.115])
    for n, s in SIDES:
        rig.bone(f"ear_{n}", "head", [0.030 * s, 0.335, 0.045], [0.040 * s, 0.375, 0.042])
        rig.bone(f"front_{n}", "chest", [0.034 * s, 0.17, 0.045], [0.030 * s, 0.01, 0.075])
    f = Flesh(rig, 0.030)
    f.limb("hips", [0, 0.080, -0.075], [0, 0.125, -0.045], 0.078, 0.070, 1.06)
    f.limb("chest", [0, 0.135, -0.035], [0, 0.205, 0.012], 0.068, 0.050, 0.96)
    f.limb("chest", [0, 0.165, 0.035], [0, 0.215, 0.032], 0.038, 0.036, 1.0)
    f.limb("neck", [0, 0.215, 0.020], [0, 0.275, 0.040], 0.043, 0.037, 1.0)
    f.limb("head", [0, 0.300, 0.050], [0, 0.297, 0.070], 0.047, 0.044, 1.08)
    f.limb("head", [0, 0.282, 0.098], [0, 0.279, 0.110], 0.0185, 0.0125, 1.25, 0.018)
    tail = [rig.ends["tail_1"][0], rig.ends["tail_2"][0], rig.ends["tail_3"][0], rig.ends["tail_3"][1]]
    for bone, a, b, ra, rb in zip(("tail_1", "tail_2", "tail_3"), tail, tail[1:], (0.021, 0.019, 0.017), (0.019, 0.017, 0.012)):
        f.limb(bone, a, b, ra, rb, 1.0, 0.012)
    for n, s in SIDES:
        f.limb("hips", [0.056 * s, 0.072, -0.030], [0.062 * s, 0.056, 0.012], 0.050, 0.036, 0.85)
        f.limb("hips", [0.060 * s, 0.017, 0.010], [0.056 * s, 0.014, 0.062], 0.019, 0.016, 1.1, 0.014)
        f.limb(f"front_{n}", [0.033 * s, 0.165, 0.042], [0.030 * s, 0.030, 0.068], 0.029, 0.0165, 1.0, 0.018)
        f.limb(f"front_{n}", [0.030 * s, 0.017, 0.070], [0.030 * s, 0.014, 0.090], 0.0175, 0.0155, 1.12, 0.010)
        f.limb("head", [0.020 * s, 0.282, 0.092], [0.016 * s, 0.279, 0.104], 0.0165, 0.0125, 1.0, 0.012)
        for dx, dz, r in ((-0.013, 0, 0.009), (0.013, -0.004, 0.009), (0, -0.002, 0.012)):
            f.limb(f"ear_{n}", [(0.031 + dx) * s, 0.333, 0.050 + dz], [0.040 * s, 0.380, 0.046], r, 0.0028, 1.0, 0.007)
    points, normals, faces = f.skin(0.0045)
    points[:, 1] = np.maximum(points[:, 1], 0.0)
    low, high = np.array([-0.16, 0.0, -0.17]), np.array([0.16, 0.40, 0.15])
    which, uv, faces = three_views(points, normals, faces, low, high)
    rig.add("cat coat", points[which], normals[which], uv, faces, f.follows(points, 0.010)[which])

    nose, eyes, pupils, whiskers = Mesh(), Mesh(), Mesh(), Mesh()
    ball = lambda r, tall=1.0: [(r * np.sin(t), -r * tall * np.cos(t)) for t in np.linspace(0, np.pi, 11)]
    nose.lathe("cat nose", ball(0.0062, 0.75), (0, 0.2885, 0.1235), 14, crease=80)
    for _, s in SIDES:
        look = turn(16 * s) @ turn(-6, "x")
        eyes.lathe("cat eyes", ball(0.0118), (0.0205 * s, 0.306, 0.1015), 20, look, crease=80)
        pupils.lathe("cat pupils", ball(0.0036, 2.3), np.array([0.0205 * s, 0.306, 0.1015]) + look @ [0, 0, 0.0094], 12, look, crease=80)
        for k in range(4):
            start = np.array([0.018 * s, 0.281 - 0.003 * k, 0.112])
            whiskers.tube("whiskers", [start, start + [0.035 * s, 0.006 - 0.005 * k, 0.004], start + [0.062 * s, 0.004 - 0.010 * k, -0.004]], [0.0006, 0.0005, 0.0002], 4)
    for name, mesh in (("cat nose", nose), ("cat eyes", eyes), ("cat pupils", pupils), ("whiskers", whiskers)):
        rig.put(name, mesh, "head")
    rig.idle("head", [0, 1, 0], 24, 1)
    rig.idle("head", [1, 0, 0], 5, 2, 0.3)
    rig.idle("chest", [1, 0, 0], 1.2, 3)
    rig.idle("ear_l", [0, 0, 1], 9, 4, 0.1)
    rig.idle("ear_r", [0, 0, 1], 7, 3, 0.4)
    rig.idle("tail_3", [0, 1, 0], 16, 3)
    rig.idle("tail_3", [1, 0, 0], -7, 3, 0.1)
    rig.write(CONTENTS / "meshes" / "cat.glb", seconds=8.0, keys=65)
    ginger(low, high)
    make = lambda name, color, rough, **more: material(CONTENTS / "materials", name, color, rough=rough, **more)
    material(CONTENTS / "materials", "cat coat", surface="cat_coat", metal=0.0)
    make("cat nose", (0.55, 0.20, 0.17), 0.4)
    make("cat eyes", (0.42, 0.50, 0.08), 0.05, emissive="(0.05, 0.06, 0.005)")
    make("cat pupils", (0.004, 0.004, 0.004), 0.03)
    make("whiskers", (0.8, 0.78, 0.72), 0.5)


def ginger(low, high, n=768):
    """Ginger with darker stripes, white below, on the paws and the muzzle."""
    third = n // 3
    down, right = (np.mgrid[0:third, 0:n] + 0.5) / [[[third]], [[n]]]
    patch, hair = surfaces.noise(n, 5, 12), surfaces.noise(n, 6, 170, 0.4)
    step = surfaces.smooth
    color, hairs = np.zeros((n, n, 3)), hair
    red, dark, white = np.array([0.74, 0.45, 0.23]), np.array([0.47, 0.24, 0.10]), np.array([0.93, 0.88, 0.80])
    for view in range(3):
        here = slice(view * third, (view + 1) * third)
        a, b = np.clip((right - 0.02) / 0.96, 0, 1), np.clip((down - 0.02) / 0.96, 0, 1)
        z = high[2] - a * (high[2] - low[2]) if view != 2 else np.full_like(a, 0.10)
        y = high[1] - b * (high[1] - low[1]) if view != 1 else np.full_like(a, 0.20)
        x = {0: np.full_like(a, 0.05), 1: b * high[0], 2: a * high[0]}[view]
        wave = 0.006 * patch[here]
        head = step(y, 0.255, 0.27) if view != 1 else step(z, 0.02, 0.04)
        bands = np.sin((z * 0.75 + y * 0.35 + wave) * 2 * np.pi / 0.030)
        crown = np.cos((x + wave * 0.5) * 2 * np.pi / 0.022) * step(y, 0.318, 0.330)
        cheek = np.sin((y + wave) * 2 * np.pi / 0.022) * step(x, 0.026, 0.040)
        stripes = step(np.where(head > 0.5, np.maximum(crown, cheek) if view == 2 else bands * 0.8, bands), 0.15, 0.75)
        c = red * (1 + 0.05 * patch[here])[..., None]
        c = c + (dark - c) * (0.80 * stripes)[..., None]
        bib = step(0.034 - x + wave, 0, 0.012) * (1 - step(y, 0.250, 0.262)) if view == 2 else step(z + wave, 0.062, 0.078) * (1 - step(y, 0.24, 0.26)) * (view == 0)
        paws = (1 - step(y + wave, 0.030, 0.042)) * (z > -0.03) if view != 1 else 0 * a
        muzzle = step(0.026 - x, 0, 0.007) * step(y, 0.262, 0.268) * (1 - step(y, 0.291, 0.297)) if view == 2 else step(z, 0.092, 0.10) * (1 - step(y, 0.293, 0.299)) * step(y, 0.255, 0.265) * (view == 0)
        for amount in (bib, paws, muzzle):
            c = c + (white - c) * np.clip(amount, 0, 1)[..., None]
        color[here] = c * (1 + 0.07 * hair[here])[..., None]
    surfaces.save(CONTENTS / "textures", "cat_coat", color, 0.0004 * hairs, 0.32, 0.80 - 0.04 * hairs)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        folder = Path(sys.argv[1])
        merchant(folder)
        guard(folder)
        palette.MATERIALS.update({
            "hat iron": dict(color=(0.42, 0.43, 0.45), rough=0.38, metal=1.0), "spear shaft": dict(color=(0.23, 0.12, 0.055), rough=0.6),
            "felt": dict(color=(0.115, 0.07, 0.04), surface="canvas"), "apron": dict(color=(0.24, 0.085, 0.04), surface="canvas")})
        palette.write(CONTENTS, ["hat iron", "spear shaft", "felt", "apron", "steel", "boot leather"], redraw=False)
    cat()
