#!/usr/bin/env python3
"""Writes the scrapyard: crane, belts, separator, heaps of cars, giant toys.

    python3 tools/make_scrapyard.py            # everything
    python3 tools/make_scrapyard.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import farm, junk, nature, palette, planting, racing, scrapyard, surfaces  # noqa: E402
from demo_kit.scene import Scene, looking, number, place, spin, triple  # noqa: E402

CONTENTS = HERE.parent / "contents"
PLANTS = HERE.parent.parent / "foliage-demo" / "contents" / "meshes"
FIXED = "rigid_body: Some((kind: Fixed, mass: 0.0))"
MOVED = "rigid_body: Some((kind: Kinematic, mass: 1.0))"
AS_DRAWN = "collider: Some((shape: Mesh(convex: false), restitution: 0.1, friction: 0.7))"
CRANE_X = -3.0
YARD = (-15.0, 16.5, -12.0, 13.0)     # left, right, back, front
BELTS = {"belt 1": ((-8.0, 0.0, 2.0), 90, 9.0, 2.2), "belt 2": ((-5.0, 0.0, -3.3), 0, 8.0, 1.2)}
CHUTE = (-8.0, 2.55, 5.7)
SEPARATOR = (11.0, 0.0, -6.0)
FAN = (11.0, 1.55, 0.2)
TARPS = {"tarp 1": (9.5, "tarp blue"), "tarp 2": (12.7, "tarp orange")}
TARP_Z = 4.6


def ground(x, z):
    away = np.hypot(np.maximum(np.abs(x) - 24, 0), np.maximum(np.maximum(z - 24, -z - 20), 0))
    return 34 * surfaces.smooth(away, 30, 230) + 5 * nature.bumps(x, z, 66, 5) * surfaces.smooth(away, 12, 70) - 0.01


@nature.surfaces_by(["asphalt", "earth", "meadow", "hills"])
def surface(x, y, z):
    left, right, back, front = YARD
    yard = (x > left) & (x < right) & (z > back) & (z < front + 8)
    muddy = nature.bumps(x, z, 5.0, 4) + 0.5 * nature.bumps(x, z, 1.7, 8)
    out = np.where(np.hypot(x, z) > 60, 3, 2)
    out = np.where(np.hypot(np.maximum(np.abs(x) - 17, 0), np.maximum(np.abs(z) - 14, 0)) < 3 + muddy, 1, out)
    return np.where(yard, np.where(muddy > 0.55, 1, 0), out)


def body(mass, shape, friction=0.6, bounce=0.1):
    return f"rigid_body: Some((kind: Dynamic, mass: {number(mass)}))", f"collider: Some((shape: {shape}, restitution: {number(bounce)}, friction: {number(friction)}))"


def boxes(*parts, friction=0.7):
    rows = ", ".join(f"(translation: {triple(at)}, shape: Cuboid(half_extents: {triple(np.divide(size, 2))}))" for at, size in parts)
    return f"collider: Some((shape: Compound([{rows}]), restitution: 0.05, friction: {number(friction)}))"


def upright(kind, tall, r):
    return f"{kind}(half_height: {number(tall / 2)}, radius: {number(r)})"


IRON = "magnetic: Some((share: 1.0))"
pieces = "ConvexPieces(most: {})".format
dents = lambda strength, deepest: f"dents: Some((strength: {number(strength)}, deepest: {number(deepest)}))"


def drum(color):
    """Around its middle, unlike the one of the race."""
    m = junk.new()
    m.put(racing.drum(color), (0, -0.44, 0))
    return m


# What lies about, and is made anew by the script: its model and what it is.
SCRAP = {
    "drum red": (lambda: drum("rust red"), (*body(17, upright("Cylinder", 0.88, 0.295)), IRON, dents(6, 0.10))),
    "drum blue": (lambda: drum("rust blue"), (*body(17, upright("Cylinder", 0.88, 0.295)), IRON, dents(6, 0.10))),
    "cone": (racing.cone, body(2.5, upright("Cone", 0.60, 0.185), 0.8)),
    "tyre": (junk.old_tyre, body(8, pieces(10), 0.9, 0.3)),
    "rim": (junk.old_rim, (*body(9, upright("Cylinder", 0.18, 0.215)), IRON)),
    "bucket": (junk.bucket, (*body(1.6, pieces(10)), IRON)),
    "chair": (junk.chair, (*body(4.5, pieces(14)), IRON)),
    "gas bottle": (junk.gas_bottle, (*body(14, upright("Cylinder", 0.84, 0.125)), IRON)),
    "pipe": (junk.pipe, (*body(6, upright("Cylinder", 1.3, 0.055)), IRON)),
    "crate": (lambda: farm.packing_crate(0.6, 3), body(12, "Cuboid(half_extents: (0.3, 0.3, 0.3))")),
}


def build():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    def put(name, model, materials, at, yaw=0.0, *more):
        s.mesh(name, f"meshes/{model}.glb", materials, at, yaw, 1, *more)

    # --- Light ---
    eye, aim = (4.6, 5.4, 17.5), (0.4, 1.7, 0.0)
    s.add("camera", place(eye, looking(eye, aim)),
          "camera3d: Some((active: true, fov_y_radians: 0.85, z_near: 0.05, z_far: 900.0, clear_color: (0.5, 0.6, 0.7, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (-0.62, -0.50, -0.60), color: (1.0, 0.80, 0.58), intensity: 3.8, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 16.6, day_length_minutes: 0.0, latitude_deg: 44.0, north_deg: 300.0, haze: 0.18, clouds: (coverage: 0.45)))")

    # --- Land and fence ---
    land = nature.land(ground, nature.lines(230, (-20, 20), 0.5, 36), nature.lines(230, (-16, 24), 0.5, 36), surface)
    s.mesh("land", "meshes/land.glb", save("land", land), (0, 0, 0), 0, 1)
    s.solid("floor", (0.75, -0.5, 4), (80, 1, 80))
    left, right, back, front = YARD
    fences = [save(f"fence {i + 1}", scrapyard.sheet_fence(4.0, 2.7, i)) for i in range(4)]
    runs = [((left, back), (1, 0), 8, 0), ((left, front), (0, -1), 6, 90), ((right, back), (0, 1), 6, -90)]
    count = 0
    for (x, z), (dx, dz), many, yaw in runs:
        for i in range(many):
            k = (3 * count + i) % 4
            count += 1
            put(f"fence {count}", f"fence {k + 1}", fences[k], (x + dx * (4 * i + 2), 0, z + dz * (4 * i + 2)), yaw)
    s.solid("fence back", ((left + right) / 2, 4, back - 0.3), (right - left + 1, 8, 0.6))
    s.solid("fence left", (left - 0.3, 4, (back + front) / 2), (0.6, 8, front - back + 1))
    s.solid("fence right", (right + 0.3, 4, (back + front) / 2), (0.6, 8, front - back + 1))

    # --- Containers and pressed cars along the fence ---
    box = "collider: Some((shape: Compound([(translation: (0.0, 1.295, 0.0), shape: Cuboid(half_extents: (3.03, 1.295, 1.22)))]), friction: 0.7))"
    stuff = save("container", scrapyard.container())
    stacks = [("rust green", (-11.2, 0, -10.2), 0), ("rust blue", (-4.6, 0, -10.3), 180), ("rust red", (-10.6, 2.59, -10.25), 2), ("rust cream", (5.0, 0, -10.2), 0)]
    for i, (color, at, yaw) in enumerate(stacks):
        put(f"container {i + 1}", "container", [color if m == "rust green" else m for m in stuff], at, yaw, FIXED, box)
    car = junk.saloon()
    whole = save("car", car)
    flat = [save(f"pressed car {i + 1}", junk.crushed(junk.saloon(0.06), 0.42, 7 * i + 1)) for i in range(3)]
    paints = ["rust red", "rust blue", "rust cream", "rust green"]
    rng = np.random.default_rng(4)
    spots = [(-13.6, -5.5, 88, 5), (-13.5, -0.6, 93, 4), (-13.7, 4.4, 86, 5), (0.4, -10.4, 92, 4)]
    for i, (x, z, yaw, high) in enumerate(spots):
        for k in range(high):
            color, model = paints[(i + 3 * k) % 4], (i + k) % 3
            put(f"pressed car {i + 1}.{k + 1}", f"pressed car {model + 1}", [color if m == "rust red" else m for m in flat[model]],
                (x + rng.normal(0, 0.05), 0.40 * k, z + rng.normal(0, 0.08)), yaw + 90 + rng.normal(0, 3))
        s.solid(f"pressed cars {i + 1}", (x, 0.2 * high, z), (4.2, 0.40 * high, 1.8), yaw + 0)

    # --- The crane ---
    s.mesh("rail 1", "meshes/rail.glb", save("rail", scrapyard.rail()), (CRANE_X - scrapyard.CRANE_REACH, 0, 0))
    s.mesh("rail 2", "meshes/rail.glb", ["iron dark", "steel"], (CRANE_X + scrapyard.CRANE_REACH, 0, 0))
    legs = [((e * scrapyard.CRANE_REACH, 3.4, z * 1.5), (0.4, 6.6, 0.4)) for e in (-1, 1) for z in (-1, 1)]
    put("gantry", "gantry", save("gantry", scrapyard.gantry()), (CRANE_X, 0, 1.0), 0, MOVED, boxes(*legs))
    put("trolley", "trolley", save("trolley", scrapyard.trolley()), (CRANE_X, scrapyard.BRIDGE, 1.0))
    put("cable", "cable", save("cable", scrapyard.cable()), (CRANE_X, scrapyard.BRIDGE + 0.4, 1.0))
    r = scrapyard.MAGNET_R
    put("magnet", "magnet", save("magnet", scrapyard.magnet()), (CRANE_X, 4.8, 1.0), 0, MOVED,
        f"collider: Some((shape: {upright('Cylinder', 0.34, r)}, friction: 0.9))", "magnet: Some((on: false, strength: 2600.0, reach: 1.5, length: 0.0))")

    # --- Belts ---
    wide = scrapyard.BELT_WIDE
    for name, (at, yaw, long, tall) in BELTS.items():
        rails = [((0, tall + 0.12, e * (wide / 2 + 0.10)), (long, 0.50, 0.07)) for e in (-1, 1)]
        put(f"{name} frame", f"{name} frame", save(f"{name} frame", scrapyard.belt_frame(long, tall)), at, yaw, FIXED, boxes(*rails, friction=0.15))
        put(name, name, save(name, scrapyard.belt(long)), (at[0], tall, at[2]), yaw, FIXED,
            boxes(((0, -0.14, 0), (long - 0.1, 0.28, wide)), friction=1.0), "conveyor: Some((on: true, velocity: (1.1, 0.0, 0.0)))")
    put("chute", "chute", save("chute", scrapyard.chute()), CHUTE, 0, FIXED, AS_DRAWN)
    for i, (dx, dz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        post = junk.new()
        post.beam("crane paint", (0, 0, 0), (0, CHUTE[1] + 0.85, 0), 0.10, 0.10)
        put(f"chute post {i + 1}", "chute post", save("chute post", post), (CHUTE[0] + dx * 0.96, 0, CHUTE[2] + dz * 1.01))
    plate = junk.new()
    plate.box("sheet", (0, 1.95, 0), (2.4, 1.1, 0.03), bevel=0.004, grain=0)
    for x in (-1.1, 1.1):
        plate.beam("crane paint", (x, 0, -0.06), (x, 2.5, -0.06), 0.09, 0.09)
    put("plate", "plate", save("plate", plate), (-8.0, 0, -4.18), 0, FIXED, boxes(((0, 1.9, 0), (2.4, 1.4, 0.05)), friction=0.2))
    s.solid("belt end", (-9.05, 1.6, -3.3), (0.06, 0.9, 1.5))
    s.mesh("belt end look", "meshes/belt end.glb", save("belt end", end_plate()), (-9.05, 0, -3.3))

    # --- The bay the second belt fills ---
    for i, (at, yaw, columns, rows) in enumerate((((-1.0, 0, -6.6), 0, 7, 5), ((4.9, 0, -6.3), -90, 5, 4))):
        wall = save(f"blocks {i + 1}", scrapyard.block_wall(columns, rows, i))
        put(f"blocks {i + 1}", f"blocks {i + 1}", wall, at, yaw, FIXED, boxes(((0.4 * columns, 0.2 * rows, 0), (0.8 * columns, 0.4 * rows, 0.62))))

    # --- The separator ---
    x, _, z = SEPARATOR
    put("separator", "separator", save("separator", scrapyard.separator()), SEPARATOR, 30, FIXED, AS_DRAWN)
    zone = "Cylinder(half_height: 3.1, radius: 2.9)"
    field = lambda name, force, more="": s.add(name, place((x, 3.35, z)), f"force_field: Some((space: {zone}, force: {force}{more}))")
    field("floating", "Planet(0.8)", ", priority: 1")
    field("drift", "Whirl(speed: 1.45, inward: 0.25, lift: 0.0, grip: 0.7)")
    field("whirlwind", "Whirl(speed: 8.0, inward: 5.0, lift: 5.5, grip: 3.2)", ", on: false")
    s.lamp("separator light", (x, 3.2, z), (0.25, 0.85, 1.0), 26.0, 9.0)
    s.lamp("separator floor light", (x, 0.9, z), (0.25, 0.85, 1.0), 12.0, 6.0)

    # --- Fan and tarps ---
    x, y, z = FAN
    put("fan", "fan", save("fan", scrapyard.fan_frame()), FAN, -90, FIXED, boxes(((0, 0, 0), (0.7, 2.3, 2.3)), ((0, -1.2, 0), (1.2, 0.7, 2.0))))
    put("fan blades", "fan blades", save("fan blades", scrapyard.fan_blades()), FAN, -90)
    s.add("wind", place((x, 1.9, z + 4.2)), "force_field: Some((space: Box(half_extents: (3.4, 1.9, 3.8)), force: Stream(velocity: (0.0, 0.6, 7.0), grip: 0.9), soft_edge: 0.5))")
    frame = save("scaffold", scrapyard.scaffold())
    for name, (x, color) in TARPS.items():
        poles = [((e * 1.4, 1.65, 0), (0.06, 3.3, 0.06)) for e in (-1, 1)]
        put(f"{name} frame", "scaffold", frame, (x, 0, TARP_Z), 0, FIXED, boxes(*poles))
        s.add(name, place((x, 1.92, TARP_Z)), 'cloth: Some((size: (2.55, 2.6), cells: (22, 22), weight: 0.35, hold: Top, tears_at: Some(260.0), '
              f'material: "materials/{color}.soxmaterial"))')

    # --- Cars to dent ---
    loose = lambda mass: (*body(mass, pieces(12), 0.6, 0.05), IRON, dents(9, 0.26))
    for i, (color, at, yaw) in enumerate((("car red", (-0.6, 0.36, 5.4), 62), ("car cream", (3.6, 0.36, 4.0), 118), ("car blue", (-0.3, 1.45, 5.3), 70))):
        put(f"car {i + 1}", "car", [color if m == "rust red" else m for m in whole], at, yaw, *loose(190))

    # --- Giant toys ---
    duck = save("duck", junk.duck())
    bear = save("bear", junk.gummy_bear())
    rubber = "soft_object: Some((mass: 14.0, stiffness: 0.35, wobble: 0.6, detail: 5))"
    jelly = "soft_object: Some((mass: 40.0, stiffness: 0.32, wobble: 0.9, detail: 6))"
    for i, (x, z, yaw) in enumerate(((5.6, 9.0, -20), (6.9, 9.8, 15), (6.6, 8.1, -50))):
        put(f"duck {i + 1}", "duck", duck, (x, 0.40, z), yaw, rubber)
    for i, (x, z, yaw, color) in enumerate(((8.4, 9.4, 200, "red"), (9.6, 9.0, 165, "green"), (9.1, 10.4, 185, "yellow"))):
        put(f"bear {i + 1}", "bear", [f"gummy {color}"] * len(bear), (x, 0.52, z), yaw, jelly)

    # --- A wall of drums ---
    known = {name: save(name, make()) for name, (make, _) in SCRAP.items()}
    n = 0
    for row in range(4):
        for i in range(4 - row):
            n += 1
            name = ("drum red", "drum blue")[(i + row) % 2]
            put(f"stacked drum {n}", name, known[name], (-4.9 + 0.62 * (i + row / 2), 0.442 + 0.884 * row, 7.4), 50 * n, *SCRAP[name][1])

    # --- What the script makes ---
    shelf = Scene()
    for name, (_, what) in SCRAP.items():
        shelf.mesh(name, f"meshes/{name}.glb", known[name], (0, 0, 0), 0, 1, *what)
    shelf.mesh("steel ball", "meshes/steel ball.glb", save("steel ball", junk.steel_ball()), (0, 0, 0), 0, 1,
               "rigid_body: Some((kind: Dynamic, mass: 22.0))", "collider: Some((shape: Ball(radius: 0.13), restitution: 0.25, friction: 0.5))")
    for thing in shelf.things:
        shelf.write_entity(thing, CONTENTS / "entities" / f"{thing[0]}.soxentity")

    # --- Plants beyond the fence ---
    for kind in ("pine", "grass", "tall_grass"):
        shutil.copy(PLANTS / f"{kind}.glb", CONTENTS / "meshes")
    outside = lambda x, z: ((x < left - 1.8) | (x > right + 1.8) | (z < back - 1.8)) * (np.hypot(x, z) < 30)
    planting.layer(s, "grass", "grass", 9, outside, 48, 3, 1)
    weeds = planting.patches(5, 2.2, 0.35)
    edge = lambda x, z: ((np.abs(x - left - 0.5) < 0.45) | (np.abs(x - right + 0.5) < 0.45) | (np.abs(z - back - 0.35) < 0.35)) * (z < front) * (z > back)
    planting.layer(s, "weeds", "tall_grass", 7, lambda x, z: edge(x, z) * weeds(x, z), 48, 6, 1)
    for i, (x, z, half_x, half_z, many) in enumerate([(-78, -10, 50, 90, 520), (80, -10, 50, 90, 520), (0, -80, 42, 50, 460)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {many}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.7, max_slope: 60.0, ground_offset: 0.2, translucency: 0.3, "
              f"inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, impostor: Some((distance: 45.0, resolution: 128)), {planting.SWAY.format(0.25, 0.3, 0.06, 0.02)}))")

    s.write(CONTENTS / "scenes" / "scrapyard.soxscene")


def end_plate():
    m = junk.new()
    m.box("sheet", (0, 1.45, 0), (0.03, 0.9, 1.5), bevel=0.004)
    for z in (-0.72, 0.72):
        m.beam("crane paint", (-0.05, 0, z), (-0.05, 1.95, z), 0.08, 0.08)
    return m


if __name__ == "__main__":
    build()
    files = [CONTENTS / "scenes" / "scrapyard.soxscene", *sorted((CONTENTS / "entities").glob("*.soxentity"))]
    palette.write(CONTENTS, palette.used_by(files), redraw="--scene" not in sys.argv)
