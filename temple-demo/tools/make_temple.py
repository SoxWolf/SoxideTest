#!/usr/bin/env python3
"""Writes the temple in its gorge, stone by stone.

    python3 tools/make_temple.py            # everything, half a minute
    python3 tools/make_temple.py --scene    # only the scene

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import nature, palette, planting, savanna, surfaces, temple  # noqa: E402
from demo_kit.scene import Scene, looking, place, spin  # noqa: E402
from demo_kit.shapes import triangles_of  # noqa: E402

CONTENTS = HERE.parent / "contents"
TOP = 2.55          # of the terrace
HALF, BACK = 20.0, -28.0
STEPS = 12
STAIR = 4.0         # half its width


def ground(x, z):
    """Sand: flat before the temple, dunes further out, blown up against the
    end of the terrace and the foot of the cliffs."""
    away = surfaces.smooth(np.hypot(np.maximum(np.abs(x) - 16, 0), np.maximum(z - 12, 0)), 0, 26)
    y = 0.10 * nature.bumps(x, z, 7, 3) + 0.9 * away * nature.bumps(x, z, 21, 5) + 0.35 * away
    y += 1.15 * np.exp(-((x - 19.5) / 4.0) ** 2 - ((z - 0.2) / 2.6) ** 2)
    y += 0.55 * np.exp(-((x + 14.5) / 3.0) ** 2 - ((z - 0.1) / 1.4) ** 2)
    ripple = 0.022 * np.sin(5.2 * (z + 0.55 * x) + 2.6 * nature.bumps(x, z, 9, 7)) * surfaces.smooth(nature.bumps(x, z, 13, 8), -0.5, 0.3)
    under = (np.abs(x) < HALF - 1) & (z < -1.5) & (z > BACK - 2)
    return np.where(under, -0.5, y + ripple)


PIECES = {
    "guards": lambda: temple.panel("guards", seed=1),
    "gifts": lambda: temple.panel("gifts", seed=2),
    "horses": lambda: temple.panel("horses", seed=3),
    "column": lambda: temple.column(seed=1),
    "broken column": lambda: temple.column(broken=3.4, seed=4),
    "drum": lambda: temple.drum(),
    "guardian": lambda: temple.guardian(),
    "gate": lambda: temple.gate(),
    "paving": lambda: temple.paving(),
    "step": lambda: temple.plain((4.0, 0.24, 0.62), 0.021, 6, 0.045, 0.02),
    "block": lambda: temple.plain((1.60, 0.64, 0.90), 0.021, 7, 0.05, 0.03),
    "cliff": lambda: temple.cliff(),
    "boulder": lambda: temple.boulder(2),
    "sand": lambda: temple.dunes(nature.lines(900, (-74, 74), 0.37, 34), nature.lines(900, (-60, 60), 0.37, 34), ground),
}


def carve(name):
    mesh = PIECES[name]()
    mesh.write(CONTENTS / "meshes" / f"{name}.glb")
    (CONTENTS / "meshes" / f"{name}.soxmesh").write_text(
        f'(\n    source: "{name}.glb",\n    // As much of it as the screen can show, piece by piece.\n    virtual_geometry: true,\n)\n')


LOOKS = {"cliff": "cliff", "boulder": "cliff", "sand": "sand"}


def build():
    s, rng, used = Scene(), np.random.default_rng(12), []

    def stone(name, kind, at, yaw=0.0, scale=1.0, tilt=None):
        look = LOOKS.get(kind, "sandstone")
        used.append(kind)
        turned = spin(yaw) if tilt is None else spin(yaw, tilt)
        s.add(name, place(at, turned, (scale,) * 3), f'mesh3d: Some((mesh_path: Some("meshes/{kind}.soxmesh"), materials: [Some("materials/{look}.soxmaterial")]))')

    eye, aim = (15.5, 3.2, 17.0), (-3.0, 3.6, -6.0)
    s.add("camera", place(eye, looking(eye, aim)),
          "camera3d: Some((active: true, fov_y_radians: 0.90, z_near: 0.05, z_far: 900.0, clear_color: (0.7, 0.6, 0.5, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (0.62, -0.50, -0.60), color: (1.0, 0.82, 0.60), intensity: 4.2, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 15.8, day_length_minutes: 0.0, latitude_deg: 29.0, north_deg: 320.0, haze: 0.35, clouds: (coverage: 0.22)))")
    stone("sand", "sand", (0, 0, 0))

    # --- The terrace: pictures in front, plain blocks at its sides ---
    front = [(-20, "guards"), (-16, "horses"), (-12, "guards"), (-8, "gifts"), (4, "gifts"), (8, "guards"), (12, "horses"), (16, "guards")]
    for i, (x, kind) in enumerate(front):
        stone(f"relief {i + 1}", kind, (x, 0, 0))
    n = 0
    for side in (-1, 1):
        for row in range(4):
            for k in range(17):
                n += 1
                z = -1.35 - k * 1.61 - 0.8 * (row % 2) + rng.normal(0, 0.01)
                stone(f"wall {n}", "block", (side * (HALF - 0.46) + rng.normal(0, 0.015), 0.32 + row * 0.63, z), 90 + rng.normal(0, 0.5) + 180 * (k % 2))
    n = 0
    for i in range(10):
        for k in range(8):
            n += 1
            stone(f"paving {n}", "paving", (-18.0 + 4 * i, TOP - 0.175 + rng.normal(0, 0.008), -1.85 - 4 * k), 90 * int(rng.integers(4)))

    # --- The stair, and the walls beside it ---
    rise, tread, n = TOP / STEPS, 0.40, 0
    for i in range(STEPS):
        for x in (-2.0, 2.0):
            n += 1
            stone(f"step {n}", "step", (x + rng.normal(0, 0.01), rise * (i + 1) - 0.12 + rng.normal(0, 0.004), tread * (STEPS - i) - 0.26), 180 * int(rng.integers(2)) + rng.normal(0, 0.3))
    n = 0
    for side in (-1, 1):
        for row in range(4):
            for k in range(4 - row):
                n += 1
                stone(f"cheek {n}", "block", (side * (STAIR + 0.44), 0.32 + 0.635 * row, 0.72 + 1.60 * k * 0.97 + (0.35 if row % 2 else 0.0) * (k < 3 - row)), 90 + rng.normal(0, 0.8))

    # --- Columns: many stand, some broke, two are gone ---
    spots = [(x, z) for z in (-6.0, -12.5, -19.0) for x in (-17.0, -11.0, -5.2, 5.2, 11.0, 17.0)]
    broken, gone, n = {0: 0.0, 4: 150.0, 9: 60.0, 11: 210.0, 17: 100.0}, (5, 7), 0
    for i, (x, z) in enumerate(spots):
        if i in gone:
            continue
        n += 1
        stone(f"column {n}", "broken column" if i in broken else "column", (x, TOP - 0.02, z), broken.get(i, 90.0 * (i % 4) + 7 * i), 1.0)
    fallen = [(15.2, -7.4, 24), (13.6, -7.9, 12), (11.9, -8.6, 35), (17.6, -4.1, 80), (-9.0, -14.2, -20), (-7.4, -14.5, 6), (-8.6, -10.6, 66), (9.2, 3.4, 40), (11.6, 4.9, 118)]
    for i, (x, z, yaw) in enumerate(fallen):
        floor = TOP if z < 0 else float(ground(np.array(x), np.array(z)))
        stone(f"drum {i + 1}", "drum", (x, floor + 0.42, z), yaw)
    for i, (x, z, yaw, tilt) in enumerate([(6.6, 2.6, 20, 8), (7.9, 3.9, 70, -14), (-6.4, 6.4, 40, 5), (-9.8, 2.8, 110, 12), (14.6, 3.6, 15, -9), (-13.2, -5.0, 33, 0), (2.2, -9.3, 75, 0)]):
        floor = TOP + 0.05 if z < 0 else float(ground(np.array(x), np.array(z)))
        stone(f"fallen block {i + 1}", "block", (x, floor + 0.22, z), yaw, 1.0, tilt)

    # --- Who keeps the stair, and the door into the rock ---
    for i, x in enumerate((-2.9, 2.9)):
        stone(f"guardian {i + 1}", "guardian", (x, TOP + 0.28, -2.6), 0.0, 1.08)
    stone("gate", "gate", (0, TOP, BACK + 0.6), 0.0, 1.05)
    s.add("darkness", place((0, TOP + 2.95, BACK - 0.6), scale=(2.9, 6.0, 0.4)),
          'mesh3d: Some((mesh_path: None, materials: [Some("materials/gap.soxmaterial")]))')

    # --- The gorge: one wall of rock, again and again ---
    walls = [(0, -36.5, 0, 1.0), (-37, -30, 62, 1.05), (39, -22, -72, 1.1), (44, 18, -98, 1.15),
             (-84, -34, 40, 1.7), (-30, -88, 8, 2.2), (62, -80, -22, 2.4), (-120, 30, 84, 2.2), (96, 46, -108, 2.1)]
    for i, (x, z, yaw, scale) in enumerate(walls):
        stone(f"cliff {i + 1}", "cliff", (x, 0, z), yaw, scale)
    n = 0
    foot = [(-24 - 3 * rng.random(), z) for z in np.linspace(-30, -6, 9)] + [(26.5 + 4 * rng.random(), z) for z in np.linspace(-34, 24, 18)] + \
           [(x, z) for x, z in ((-23, 6), (-25.5, 9), (-28, 3), (22.5, 9.5), (-12.5, 11.5), (-34, 16), (-31, 21), (18.5, 13.0), (-19, 18), (8, 22))]
    for x, z in foot:
        for size, near in ((rng.uniform(1.1, 2.6), 0.0), (rng.uniform(0.35, 0.8), 1.7), (rng.uniform(0.2, 0.5), 2.2)):
            n += 1
            a = rng.uniform(0, 2 * np.pi)
            px, pz = x + near * np.cos(a), z + near * np.sin(a)
            stone(f"boulder {n}", "boulder", (px, float(ground(np.array(px), np.array(pz))) + 0.26 * size, pz), rng.uniform(0, 360), size, rng.uniform(-25, 25))

    # --- Dry tufts in the sand ---
    planting.KINDS["dry_grass"] = planting.KINDS["tall_grass"]
    clumps = planting.patches(21, 7.0, 0.72, 128.0)
    free = lambda x, z: (z > 1.4) & (np.hypot(x, z - 3) > 6.5) & (np.abs(x) < 40) & (z < 40)
    planting.layer(s, "grass", "dry_grass", 3.0, lambda x, z: free(x, z) * clumps(x, z), 64, 3, 2)
    s.write(CONTENTS / "scenes" / "temple.soxscene")
    count = lambda kind: triangles_of(CONTENTS / "meshes" / f"{kind}.glb")
    print(f"{sum(map(count, used))} triangles in {len(used)} stones, {sum(map(count, set(used)))} in their files")


def sandstone(folder, name="sandstone", metres=2.4, n=1024, seed=64):
    """Warm, fine, with thin layers, pores and dark crusts where rain runs."""
    y = np.mgrid[0:n, 0:n][0] / n
    bend, grain, pores = surfaces.noise(n, seed, 4, 1.2), surfaces.noise(n, seed + 1, 240, 0.2), surfaces.noise(n, seed + 2, 90, 0.8)
    layers = np.sin(2 * np.pi * (19 * y + 0.8 * bend)) * 0.6 + np.sin(2 * np.pi * (47 * y + 1.7 * bend)) * 0.4
    crust = surfaces.smooth(surfaces.noise(n, seed + 3, 5, 1.0), 0.5, 2.2)
    hole = surfaces.smooth(-pores, 1.5, 2.4)
    warm = np.array([0.665, 0.535, 0.385]) + 0.030 * bend[..., None] * np.array([1.0, 0.4, -0.2])
    color = warm * (1 + 0.035 * layers + 0.055 * grain - 0.20 * hole)[..., None]
    color = color + (np.array([0.40, 0.325, 0.25]) - color) * 0.32 * crust[..., None]
    surfaces.save(folder, name, color, 0.0004 * layers + 0.00035 * grain - 0.0016 * hole, metres, 0.90, 1 - 0.3 * hole)


def layered_rock(folder, name="layered_rock", metres=9.0, n=1024, seed=72):
    """Bands of red and pale rock; V runs down."""
    y = np.mgrid[0:n, 0:n][0] / n
    bend, grain, blotch = surfaces.noise(n, seed, 3, 1.4), surfaces.noise(n, seed + 1, 200, 0.3), surfaces.noise(n, seed + 2, 24, 0.9)
    line = np.random.default_rng(seed).uniform(-1, 1, 64)
    at = ((y + 0.012 * bend) % 1) * 64
    k = at.astype(int) % 64
    t = surfaces.smooth(at % 1, 0.0, 0.5)
    band = line[k - 1] * (1 - t) + line[k] * t
    color = np.array([0.60, 0.385, 0.255]) + band[..., None] * np.array([0.055, 0.060, 0.050]) + blotch[..., None] * 0.018
    streak = surfaces.smooth(surfaces.blur(np.repeat(np.random.default_rng(seed + 4).standard_normal((1, n)), n, 0), 5) * 4 + 0.5 * bend, 0.6, 2.0)
    color = color * (1 + 0.09 * grain - 0.26 * streak)[..., None]
    surfaces.save(folder, name, color, 0.010 * band + 0.004 * blotch + 0.0025 * grain, metres, 0.93)


OWN = {"sandstone": dict(surface="sandstone"), "cliff": dict(surface="layered_rock"), "sand": dict(color=(1.0, 0.86, 0.72), surface="sand")}

if __name__ == "__main__":
    fresh = "--scene" not in sys.argv
    palette.MATERIALS.update(OWN)
    palette.DRAWN.update(sandstone=sandstone, layered_rock=layered_rock)
    if fresh:
        with ProcessPoolExecutor(4) as pool:
            list(pool.map(carve, PIECES))
        savanna.dry_grass(CONTENTS)
    build()
    palette.write(CONTENTS, palette.used_by([CONTENTS / "scenes" / "temple.soxscene"]), redraw=fresh)
