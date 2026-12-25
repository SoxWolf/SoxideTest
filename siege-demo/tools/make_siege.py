#!/usr/bin/env python3
"""Writes the besieged castle: ramparts that break, the gate, the great gun,
the camp around it.

    python3 tools/make_siege.py            # everything
    python3 tools/make_siege.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import castle, nature, palette, planting, siege, surfaces  # noqa: E402
from demo_kit.scene import Scene, looking, number, place, spin, triple  # noqa: E402

CONTENTS = HERE.parent / "contents"
PLANTS = HERE.parent.parent / "foliage-demo" / "contents" / "meshes"
GUN = (0.8, 0.0, 19.0)
BIN = (-6.4, 0.0, 6.6)
TOWERS = 12.2
FIXED = "rigid_body: Some((kind: Fixed, mass: 0.0))"
AS_DRAWN = "collider: Some((shape: Mesh(convex: false), restitution: 0.1, friction: 0.7))"

OWN = {
    "core": dict(color=(0.86, 0.80, 0.70), surface="stone"),
    "gun bronze": dict(color=(0.30, 0.20, 0.10), rough=0.42, metal=1.0),
    "shot": dict(color=(0.46, 0.45, 0.44), surface="stone"),
    "gravel": dict(color=(0.74, 0.70, 0.64), surface="stone"),
}


def ground(x, z):
    """Level before the wall, meadows around it, hills in the distance."""
    away = np.hypot(np.maximum(np.abs(x) - 17, 0), np.maximum(np.maximum(z - 24, -z - 27), 0))
    hills = 38 * surfaces.smooth(away, 26, 210) + 5 * nature.bumps(x, z, 66, 5) * surfaces.smooth(away, 10, 60)
    return hills + 0.05 * nature.bumps(x, z, 7, 7) * surfaces.smooth(z, 1.5, 5) - 0.01


def trodden(x, z):
    """1 where carts and men went, 0 where grass grows."""
    road = np.exp(-((x - 0.8 * np.sin(z * 0.16)) / 1.7) ** 2) * (z > -1)
    camp = np.exp(-(((x - 0.6) / 4.2) ** 2 + ((z - 20.0) / 3.4) ** 2))
    yard = 1.0 * ((np.abs(x) < 12) & (z < 0.4) & (z > -28))
    foot = np.exp(-(((z - 1.0) / 1.5) ** 2)) * (np.abs(x) < 13)
    pit = np.exp(-(((x - BIN[0]) / 2.0) ** 2 + ((z - BIN[2]) / 1.8) ** 2))
    return np.maximum.reduce([road, camp, yard, 0.8 * foot, pit]) + 0.3 * nature.bumps(x, z, 3.1, 4)


@nature.surfaces_by(["earth", "meadow", "hills"])
def surface(x, y, z):
    return np.where(np.hypot(x, z) > 60, 2, np.where(trodden(x, z) > 0.42, 0, 1))


def breakable(inside, pieces, strength, density, held_by, crumbs, stay, seed, stretch=None):
    grain = f"stretch: {triple(stretch)}, " if stretch else ""
    return (f'breakable: Some((pieces: {pieces}, seed: {seed}, {grain}inside: "materials/{inside}.soxmaterial", strength: {number(strength)}, '
            f"density: {number(density)}, held_by: {held_by}, crumbs: {crumbs}, debris_seconds: {number(stay)}))")


def boxes(*parts):
    rows = ", ".join(f"(translation: {triple(at)}, shape: Cuboid(half_extents: {triple(np.divide(size, 2))}))" for at, size in parts)
    return f"collider: Some((shape: Compound([{rows}]), restitution: 0.05, friction: 0.7))"


def build():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    # --- Light ---
    eye, aim = (4.6, 2.9, 24.6), (-0.6, 2.3, 0.0)
    s.add("camera", place(eye, looking(eye, aim)),
          "camera3d: Some((active: true, fov_y_radians: 0.85, z_near: 0.05, z_far: 900.0, clear_color: (0.5, 0.6, 0.7, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (0.55, -0.62, -0.62), color: (1.0, 0.88, 0.72), intensity: 3.6, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 16.4, day_length_minutes: 0.0, latitude_deg: 44.0, north_deg: 330.0, haze: 0.3, clouds: (coverage: 0.42)))")

    # --- Land and castle ---
    land = nature.land(ground, nature.lines(230, (-20, 20), 0.5, 36), nature.lines(230, (-6, 28), 0.5, 36), surface)
    s.mesh("land", "meshes/land.glb", save("land", land), (0, 0, 0), 0, 1, FIXED, AS_DRAWN)
    tower = save("tower", castle.tower(2.3, 6.8, True, (0, 60, -60)))
    for side in (-1, 1):
        s.mesh(f"tower {'left' if side < 0 else 'right'}", "meshes/tower.glb", tower, (side * TOWERS, 0, -0.9), 0, 1, FIXED, AS_DRAWN)
    curtain = save("side wall", castle.curtain(18.0, 4.2, 1.5))
    for side in (-1, 1):
        s.mesh(f"side wall {1 if side < 0 else 2}", "meshes/side wall.glb", curtain, (side * (TOWERS - 0.5), 0, -11.5), -90 * side, 1, FIXED, AS_DRAWN)
    s.mesh("keep", "meshes/keep.glb", save("keep", castle.keep(13.0, 9.0, 10.0)), (0, 0, -16.5), 0, 1, FIXED, AS_DRAWN)
    s.mesh("keep door", "meshes/keep door.glb", save("keep door", castle.great_door()), (0, 0, -16.5))
    for i, (x, color) in enumerate(((-TOWERS, "cloth red"), (TOWERS, "cloth red"))):
        banner = save(f"banner {i + 1}", castle.standard(color))
        s.mesh(f"banner {i + 1}", f"meshes/banner {i + 1}.glb", banner, (x, 6.0, -0.9 + 2.42))

    # --- The ramparts, in three pieces that break ---
    tall, thick = 4.2, 1.4
    wall = lambda seed, pieces: breakable("core", pieces, 32.0, 1900.0, "Bottom", 90, 150.0, seed)
    for i, (x, seed) in enumerate(((-6.95, 1), (6.95, 2))):
        long = 6.7
        s.mesh(f"rampart {i + 1}", f"meshes/rampart {i + 1}.glb", save(f"rampart {i + 1}", siege.rampart(long, tall, thick, False, 4, seed)), (x, 0, 0), 0, 1,
               boxes(((0, tall / 2, -thick / 2), (long, tall, thick)), ((0, tall + 0.4, -0.24), (long, 0.8, 0.48))), wall(seed, 170))
    long, (half, spring) = 7.2, siege.GATE
    jamb = long / 2 - half
    s.mesh("gatehouse", "meshes/gatehouse.glb", save("gatehouse", siege.rampart(long, tall, thick, True, 4, 3)), (0, 0, 0), 0, 1,
           boxes(*(((e * (half + jamb / 2), tall / 2, -thick / 2), (jamb, tall, thick)) for e in (-1, 1)),
                 ((0, (tall + spring + half) / 2, -thick / 2), (2 * half, tall - spring - half, thick)), ((0, tall + 0.4, -0.24), (long, 0.8, 0.48))), wall(3, 150))
    s.mesh("gate", "meshes/gate.glb", save("gate", siege.gate_leaves()), (0, 0, -0.55), 0, 1,
           boxes(((0, 1.75, -0.07), (2 * half - 0.05, 3.5, 0.14))), breakable("cut wood", 60, 16.0, 700.0, "Edges", 45, 150.0, 5, (1, 5, 1)))

    # --- A mason's bin; the script fills it ---
    boards = lambda seed, along: breakable("cut wood", 14, 14.0, 600.0, "Bottom", 16, 90.0, seed, along)
    wide, deep, high = 2.6, 1.9, 0.75
    for name, size in (("bin long", wide), ("bin short", deep)):
        save(name, siege.panel(size, high))
    sides = [((0, 0, deep / 2), 0, "bin long", wide), ((0, 0, -deep / 2), 0, "bin long", wide), ((wide / 2, 0, 0), 90, "bin short", deep), ((-wide / 2, 0, 0), 90, "bin short", deep)]
    for i, (at, yaw, name, size) in enumerate(sides):
        s.mesh(f"bin {i + 1}", f"meshes/{name}.glb", ["planks"], np.add(BIN, at), yaw, 1, boxes(((0, high / 2, 0), (size, high, 0.07))), boards(10 + i, (5, 1, 1)))

    # --- What stands before the wall ---
    keg, box = save("keg", siege.keg()), siege.mesh(130)
    box.box("planks", (0, 0, 0), (0.8, 0.8, 0.8), bevel=0.02, grain=0)
    box = save("chest", box)
    loose = lambda seed, along: breakable("cut wood", 16, 12.0, 450.0, "Nothing", 40, 90.0, seed, along)
    body = lambda mass, shape: f"rigid_body: Some((kind: Dynamic, mass: {number(mass)})), collider: Some((shape: {shape}, restitution: 0.1, friction: 0.7))"
    round_ = "Compound([(translation: (0.0, 0.0, 0.0), shape: Capsule(half_height: 0.16, radius: 0.30)), (translation: (0.0, 0.0, 0.0), shape: Cuboid(half_extents: (0.21, 0.455, 0.21)))])"
    kegs = [(3.0, 0.46, 1.5), (3.75, 0.46, 1.35), (3.35, 0.46, 2.15), (4.6, 0.46, 1.6), (-9.4, 0.46, 1.4), (-8.6, 0.46, 1.5)]
    for i, (x, y, z) in enumerate(kegs):
        s.mesh(f"keg {i + 1}", "meshes/keg.glb", keg, (x, y, z), 40 * i, 1, body(45, round_), loose(20 + i, (1, 5, 1)))
    chests = [(6.2, 0.4, 1.7, 8), (7.1, 0.4, 1.6, -4), (6.6, 1.21, 1.65, 15), (-4.4, 0.4, 1.5, 20)]
    for i, (x, y, z, yaw) in enumerate(chests):
        s.mesh(f"chest {i + 1}", "meshes/chest.glb", box, (x, y, z), yaw, 1, body(35, "Cuboid(half_extents: (0.4, 0.4, 0.4))"), loose(30 + i, (1, 4, 1)))

    # --- The gun and its camp ---
    s.mesh("carriage", "meshes/carriage.glb", save("carriage", siege.carriage()), GUN)
    s.mesh("gun", "meshes/gun.glb", save("gun", siege.bombard()), (GUN[0], siege.PINS + 0.12, GUN[2]))
    for i, x in enumerate((-3.1, -2.2, -1.3, 3.0, 3.9)):
        basket = save(f"gabion {i % 3 + 1}", siege.gabion(seed=i % 3))
        s.mesh(f"gabion {i + 1}", f"meshes/gabion {i % 3 + 1}.glb", basket, (x, 0, 17.0 + 0.25 * abs(x - 0.6) / 3), 50 * i, 1,
               "rigid_body: Some((kind: Fixed, mass: 0.0))", "collider: Some((shape: Capsule(half_height: 0.7, radius: 0.42)))")
    s.mesh("shots", "meshes/shots.glb", save("shots", siege.shots()), (2.9, 0, 20.4), 25)
    for i, (x, z, yaw) in enumerate(((-7.5, 21.0, 120), (-10.6, 17.6, 95))):
        s.mesh(f"tent {i + 1}", "meshes/tent.glb", save("tent", nature.tent()), (x, float(ground(np.array(x), np.array(z))), z), yaw, 1.15)
    shot = save("shot", siege.shot())
    ball = Scene()
    ball.mesh("shot", "meshes/shot.glb", shot, (0, 0, 0), 0, 1.0, "rigid_body: Some((kind: Dynamic, mass: 70.0))",
              "collider: Some((shape: Ball(radius: 0.17), restitution: 0.15, friction: 0.6))")
    ball.write_entity(ball.things[0], CONTENTS / "entities" / "shot.soxentity")

    # --- Plants ---
    for kind in ("pine", "broadleaf", "grass", "tall_grass", "flowers", "bush"):
        shutil.copy(PLANTS / f"{kind}.glb", CONTENTS / "meshes")
    outside = lambda x, z: (z > 0.5) | (np.abs(x) > TOWERS + 3) | (z < -28)
    open_ = lambda x, z: outside(x, z) * np.clip((0.5 - trodden(x, z)) * 3, 0, 1)
    planting.layer(s, "grass", "grass", 17, lambda x, z: open_(x, z) * (np.hypot(x, z - 12) < 27) * (0.35 + 0.65 * surfaces.smooth(z, 3, 8)), 48, 3, 1)
    clumps, islands = planting.patches(12, 5.0, 0.4), planting.patches(9, 4.0, 0.22)
    planting.layer(s, "tall grass", "tall_grass", 7, lambda x, z: open_(x, z) * clumps(x, z) * (np.hypot(x, z - 12) < 27) * surfaces.smooth(np.abs(x + 1) - 0.25 * z, 6.5, 9.5), 48, 6, 1)
    planting.layer(s, "flowers", "flowers", 4, lambda x, z: open_(x, z) * islands(x, z) * (np.hypot(x, z - 12) < 24), 48, 4, 1)
    trees = [(-12.8, 8.6, 1.15), (14.6, 8.4, 1.05), (17.2, 13.5, 1.25), (-16.5, 13.0, 1.2), (18.5, 5.0, 1.1)]
    for i, (x, z, size) in enumerate(trees):
        s.add(f"tree {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/broadleaf.glb", count: 1, seed: {i + 1}, half_extents: (0.1, 0.1), '
              f"min_scale: {size - 0.05:.2f}, max_scale: {size:.2f}, translucency: 0.4, inner_shade: 0.5, two_sided: true, {planting.SOLID}, {planting.SWAY.format(0.22, 0.28, 0.07, 0.03)}))")
    for i, (x, z, half_x, half_z, count) in enumerate([(-92, -10, 55, 100, 620), (92, -10, 55, 100, 620), (0, -92, 45, 50, 480)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {count}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.7, max_slope: 60.0, ground_offset: 0.2, translucency: 0.3, "
              f"inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, impostor: Some((distance: 45.0, resolution: 128)), {planting.SWAY.format(0.25, 0.3, 0.06, 0.02)}))")
    s.write(CONTENTS / "scenes" / "siege.soxscene")


if __name__ == "__main__":
    palette.MATERIALS.update(OWN)
    build()
    files = [CONTENTS / "scenes" / "siege.soxscene", CONTENTS / "entities" / "shot.soxentity"]
    palette.write(CONTENTS, sorted({*palette.used_by(files), "gravel"}), redraw="--scene" not in sys.argv)
