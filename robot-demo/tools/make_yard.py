#!/usr/bin/env python3
"""Writes the test yard: a workshop, a course of obstacles, a robot on four
legs and a Highland cow on the meadow beside it.

    python3 tools/make_yard.py            # everything
    python3 tools/make_yard.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
The networks are not made here: `contents/*.onnx` come from
`soxide-editor train`, see the README. Train again after changing the robot.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import nature, palette, pasture, planting, racing, robot, surfaces, village as v  # noqa: E402
from demo_kit.bodywork import Shell, outline  # noqa: E402
from demo_kit.scene import Scene, material, number, place, triple  # noqa: E402
from demo_kit.shapes import materials_of, turn  # noqa: E402

CONTENTS = HERE.parent / "contents"
PLANTS = HERE.parent.parent / "foliage-demo" / "contents" / "meshes"
HAIR = HERE.parent.parent / "hair-demo" / "contents"
WARM = (1.0, 0.62, 0.30)
YARD = outline((-15.5, -9.0), (15.5, -9.0), (15.5, 10.5), (-15.5, 10.5), round=1.6)
HOME, COW = (-10.5, 5.5), (24.5, 2.5)
FIXED = ("rigid_body: Some((kind: Fixed, mass: 0.0))", "collider: Some((shape: Mesh(convex: false), restitution: 0.05, friction: 0.9))")
ROBOT = {"robot paint": ((0.80, 0.36, 0.012), 0.24), "robot dark": ((0.030, 0.032, 0.036), 0.42)}


def ground(x, z):
    """Level where one walks, a rising meadow with woods, and mountains."""
    away = np.hypot(np.maximum(np.abs(x - 6) - 34, 0), np.maximum(np.abs(z) - 22, 0))
    behind = surfaces.smooth(-z, -30, 130)
    hills = (10 + 96 * behind + 24 * nature.bumps(x, z, 150, 5)) * surfaces.smooth(away, 0, 260) + 5 * nature.bumps(x, z, 45, 6) * surfaces.smooth(away, 5, 70)
    return hills + (60 * surfaces.smooth(z, 200, 420) - 22 * surfaces.smooth(z, 40, 160)) * (1 - behind)


def land():
    near = nature.lines(420, (-44, 44), 0.9, 40)

    @nature.surfaces_by(["meadow"])
    def grass(x, y, z):
        return np.zeros(x.shape, int)

    skin = Shell.of(nature.land(ground, near, near, grass), "meadow")
    skin.paint("hills", "top", lambda x, z: 52 - np.hypot(x, z), "top", -2)
    skin.paint("earth", "top", lambda x, z: YARD(x, z) - 1.1 - 0.5 * nature.bumps(x, z, 5, 4), "top", -2)
    skin.paint("asphalt", "top", YARD, "top", -2)
    # The course, painted on the ground: a lane there and a lane back.
    for low, high in ((3.6, 7.4), (-2.4, 1.4)):
        for z in (low, high):
            skin.paint("road paint", "top", outline((-8.2, z - 0.04), (11.2, z - 0.04), (11.2, z + 0.04), (-8.2, z + 0.04)), "top", -2)
    skin.paint("road paint", "top", outline((-8.3, 3.6), (-8.05, 3.6), (-8.05, 7.4), (-8.3, 7.4)), "top", -2)
    m = v.mesh(1)
    skin.into(m)
    return m


# --- What stands in its way ------------------------------------------------------

def slats():
    """Squared timbers across the lane, a little higher each."""
    m = v.mesh(21)
    for i, tall in enumerate((0.03, 0.04, 0.05, 0.06, 0.05)):
        m.box("timber" if i % 2 else "planks", (-1.8 + 0.8 * i, tall / 2, 0), (0.13, tall, 3.3), turn((-3, 2, 4, -2, 1)[i]), bevel=0.012)
    return m


def stones(many=(9, 7), size=0.5):
    """A field of slabs, no two of the same height."""
    m, rng = v.mesh(22), np.random.default_rng(12)
    for i in range(many[0]):
        for k in range(many[1]):
            tall = 0.012 + 0.058 * rng.random() * min(1, i / 2 + 0.3, (many[0] - 1 - i) / 2 + 0.3)
            at = ((i - (many[0] - 1) / 2) * size, tall / 2 - 0.02, (k - (many[1] - 1) / 2) * size)
            m.box("stone" if rng.random() < 0.7 else "dark stone", at, (size - 0.012, tall + 0.04, size - 0.012), turn(rng.normal(0, 0.6)), bevel=0.012, grain=int(rng.integers(0, 2)) * 2)
    return m


def bridge(tall=0.42, long=3.0, top=2.2, wide=2.4):
    """Up a ramp of planks, along a deck, and down again."""
    m = v.mesh(23)
    half = top / 2
    for s in (-1, 1):
        a, b = np.array([s * (half + long), 0.015, 0.0]), np.array([s * half, tall, 0.0])
        way, size = (b - a) / np.linalg.norm(b - a), np.linalg.norm(b - a)
        spin = np.column_stack([way, np.cross((0, 0, 1), way), (0, 0, 1)])
        spin[:, 1] *= np.sign(spin[1, 1])
        spin[:, 2] = np.cross(spin[:, 0], spin[:, 1])
        n = int(size / 0.2)
        for i in range(n):
            m.box("planks", a + way * (i + 0.5) * size / n - spin[:, 1] * 0.025, (size / n - 0.008, 0.05, wide), spin, 0.006)
            if i % 2:
                m.box("frame", a + way * (i + 0.5) * size / n + spin[:, 1] * 0.006, (0.03, 0.014, wide - 0.2), spin, 0.004)
        for z in (-wide / 2 + 0.1, 0, wide / 2 - 0.1):
            m.beam("timber", a + [0, -0.06, z], b + [0, -0.11, z], 0.10, 0.10)
    n = int(top / 0.2)
    for i in range(n):
        m.box("planks", (-half + (i + 0.5) * top / n, tall - 0.025, 0), (top / n - 0.008, 0.05, wide), bevel=0.006)
    for x in (-half + 0.06, half - 0.06):
        for z in (-wide / 2 + 0.1, 0, wide / 2 - 0.1):
            m.beam("timber", (x, 0, z), (x, tall - 0.05, z), 0.10, 0.10)
    for z in (-wide / 2 + 0.06, wide / 2 - 0.06):
        for x in (-half + 0.05, 0, half - 0.05):
            m.beam("kerb red", (x, tall, z), (x, tall + 0.62, z), 0.055, 0.055)
        for y in (0.34, 0.62):
            m.beam("road paint", (-half - 0.05, tall + y, z), (half + 0.05, tall + y, z), 0.035, 0.07)
    return m


def cobble_heap(wide=3.4, deep=3.2):
    """A low hump paved with round stones, and its collider: solid stones,
    where a mesh would let a foot in between its triangles."""
    solid = []
    m, rng = v.mesh(24), np.random.default_rng(6)
    nx, nz = int(wide / 0.19), int(deep / 0.19)
    for i in range(nx):
        for k in range(nz):
            x, z = (i + 0.5 + 0.5 * (k % 2)) * wide / nx - wide / 2, (k + 0.5) * deep / nz - deep / 2
            up = 0.19 * np.cos(np.pi / 2 * min(1, abs(2 * x / wide))) ** 1.3 + rng.uniform(0, 0.018)
            m.box("stone", (x, up - 0.03, z), (0.18, 0.09, 0.18), turn(rng.uniform(-8, 8)) @ turn(rng.uniform(-4, 4), "x"), bevel=0.035)
            solid.append(f"(translation: {triple((x, (up + 0.015) / 2, z))}, rotation: (0.0, 0.0, 0.0, 1.0), "
                         f"shape: Cuboid(half_extents: {triple((wide / nx / 2, (up + 0.015) / 2, deep / nz / 2))}))")
    m.box("earth", (0, 0.004, 0), (wide * 0.97, 0.02, deep * 0.99), bevel=0.005)
    return m, f"collider: Some((shape: Compound([{', '.join(solid)}]), restitution: 0.05, friction: 0.9))"


def goal(wide=2.4, tall=1.3):
    m = v.mesh(25)
    for s in (-1, 1):
        m.tube("paint white", [(s * wide / 2, 0, 0), (s * wide / 2, tall, 0)], 0.035, 14)
        m.tube("paint white", [(s * wide / 2, tall, 0), (s * wide / 2, 0.02, -0.75)], 0.018, 10)
        m.tube("paint white", [(s * wide / 2, 0.02, 0), (s * wide / 2, 0.02, -0.75)], 0.018, 10)
    m.tube("paint white", [(-wide / 2 - 0.035, tall, 0), (wide / 2 + 0.035, tall, 0)], 0.035, 14)
    m.tube("paint white", [(-wide / 2, 0.02, -0.75), (wide / 2, 0.02, -0.75)], 0.018, 10)
    # The net: along the slope behind, and at the sides.
    for x in np.linspace(-wide / 2, wide / 2, 21):
        m.tube("rope", [(x, tall, 0), (x, 0.02, -0.75)], 0.003, 4)
    for t in np.linspace(0.06, 0.94, 12):
        m.tube("rope", [(-wide / 2, tall * (1 - t), -0.75 * t), (wide / 2, tall * (1 - t), -0.75 * t)], 0.003, 4)
    return m


def ball(r=0.11):
    """Leather, dark patches where the corners of an icosahedron are."""
    m = v.mesh(26)
    m.lathe("ball light", [(r * np.sin(a), -r * np.cos(a)) for a in np.linspace(0, np.pi, 26)], (0, 0, 0), 40, None, 60)
    skin = Shell.of(m, "ball light")
    g = (1 + 5**0.5) / 2
    for a in (-1, 1):
        for b in (-g, g):
            for p in ((0, a, b), (a, b, 0), (b, 0, a)):
                p = np.array(p) / np.hypot(1, g)
                near = skin.points @ p / r
                # A patch is where the ball sticks out of a plane.
                from demo_kit.skin import split
                skin.points, skin.normals, skin.faces, under, own = split(skin.points, skin.normals, skin.faces, 0.925 - near)
                skin.kind = skin.kind[own]
                if "robot dark" not in skin.names:
                    skin.names.append("robot dark")
                skin.kind[under] = 1
    out = v.mesh(26)
    skin.into(out)
    return out


# --- The place ----------------------------------------------------------------------

def scene():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    def on(x, z, up=0.0):
        return (x, float(ground(np.array(x), np.array(z))) + up, z)

    def thing(name, shape, at, yaw=0.0, *more):
        s.mesh(name, f"meshes/{name}.glb", save(name, shape), at, yaw, 1.0, *more)

    s.add("camera", place((-14, 2.6, 9.5)), "camera3d: Some((active: true, fov_y_radians: 0.80, z_near: 0.05, z_far: 1500.0, clear_color: (0.45, 0.6, 0.8, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (-0.62, -0.55, -0.42), color: (1.0, 0.92, 0.80), intensity: 3.1, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 15.9, day_length_minutes: 0.0, latitude_deg: 46.0, north_deg: 237.0, haze: 0.2, clouds: (coverage: 0.4, shadows: 0.2)))")
    s.add("breeze", place((0, 4, 0)), "wind_source: Some((kind: Directional((1.0, -0.35)), speed: 3.0, radius: 12.0, active: true))")

    # --- Those who walk ---
    for name, (color, rough) in ROBOT.items():
        material(CONTENTS / "materials", name, color, rough=rough)
    material(CONTENTS / "materials", "robot eye", (0.01, 0.02, 0.03), rough=0.04, emissive="(0.02, 0.22, 0.34)")
    material(CONTENTS / "materials", "robot light", (0.1, 0.3, 0.35), rough=0.3, emissive="(0.35, 3.0, 3.8)")
    walker = lambda brain, mass, *more: f'physical_body: Some((brain: "{brain}.soxbrain", mass: {number(mass)}))'
    machine = robot.robot()
    machine.write(CONTENTS / "meshes" / "robot.glb")
    names = machine.materials()
    s.mesh("robot", "meshes/robot.glb", names, on(*HOME), 90, 1.0, walker("robot", 32))
    s.write_entity(s.things[-1], CONTENTS / "entities" / "robot.soxentity")
    coats = ", ".join(f'"hair/{style}.soxhair"' for style in ("cow coat", "cow fringe", "cow tail"))
    s.mesh("cow", "meshes/cow.glb", ["cow coat", "bird eye", "pale horn", "horn tip", "nostril"], on(*COW), -90, 1.0, walker("cow", 0), f"hair: Some((styles: [{coats}]))")

    # --- The ground ---
    s.mesh("land", "meshes/land.glb", save("land", land()), (0, 0, 0), 0, 1, *FIXED)
    # Its triangles are large: the yard itself is one flat floor.
    s.solid("floor", (6, -0.5, 0), (68, 1.0, 44))
    thing("slats", slats(), (-4.6, 0, 5.5), 0, *FIXED)
    thing("stones", stones(), (0.9, 0, 5.5), 0, *FIXED)
    thing("bridge", bridge(), (7.4, 0, 5.5), 0, *FIXED)
    heap, heap_solid = cobble_heap()
    thing("cobble heap", heap, (5.6, 0, -0.5), 0, FIXED[0], heap_solid)

    # --- Things to push around ---
    loose = lambda mass, shape, friction=0.6: (f"rigid_body: Some((kind: Dynamic, mass: {number(mass)}))", f"collider: Some((shape: {shape}, restitution: 0.3, friction: {friction}))")
    box = lambda size: f"Cuboid(half_extents: {triple(np.divide(size, 2))})"
    cone = save("cone", racing.cone())
    for i, x in enumerate((1.4, -0.4, -2.2, -4.0)):
        s.mesh(f"cone {i + 1}", "meshes/cone.glb", cone, (x, 0.0, -0.5 + 0.55 * (-1) ** i), 20 * i, 1.0)
        low, high = np.array([-0.19, 0.0, -0.19]), np.array([0.19, 0.5, 0.19])
        s.things[-1][1].extend(loose(1.6, f"Compound([(translation: (0.0, 0.03, 0.0), rotation: (0.0, 0.0, 0.0, 1.0), shape: {box((0.38, 0.06, 0.38))}), (translation: (0.0, 0.28, 0.0), rotation: (0.0, 0.0, 0.0, 1.0), shape: Capsule(half_height: 0.14, radius: 0.09))])"))
    football = save("ball", ball())
    round_ = loose(0.45, "Ball(radius: 0.11)")
    for i, (x, z) in enumerate([(-9.6, -3.9), (-9.2, -4.4), (-10.1, -4.3)]):
        s.mesh(f"ball {i + 1}", "meshes/ball.glb", football, (x, 0.111, z), 70 * i, 1.0, *round_)
    s.mesh("thrown ball", "meshes/ball.glb", football, (0, 0, 0), 0, 1.0, *loose(2.5, "Ball(radius: 0.11)"))
    s.write_entity(s.things.pop(), CONTENTS / "entities" / "ball.soxentity")
    thing("goal", goal(), (-13.6, 0, -4.1), 90)
    s.solid("goal back", (-14.1, 0.5, -4.1), (0.1, 1.0, 2.4))
    crate = v.crate(0.62, 0.40, 0.44, 3)
    crates = save("crate", crate)
    for i, (x, y, z, yaw) in enumerate([(12.9, 0.0, -5.7, 8), (13.65, 0.0, -5.6, -4), (13.25, 0.401, -5.65, 14)]):
        s.mesh(f"crate {i + 1}", "meshes/crate.glb", crates, (x, y, z), yaw, 1.0,
               *loose(4.0, f"Compound([(translation: (0.0, 0.2, 0.0), rotation: (0.0, 0.0, 0.0, 1.0), shape: {box((0.62, 0.40, 0.44))})])"))

    # --- The workshop, and what lies around it ---
    at = np.array([-2.0, 0.0, -11.2])
    shop = racing.workshop()
    s.mesh("workshop", "meshes/workshop.glb", v.painted(save("workshop", shop), "ochre"), at)
    for name, middle, size in (("back", (0, 1.85, -7.3), (13, 3.7, 0.4)), ("left", (-6.3, 1.85, -3.75), (0.4, 3.7, 7.5)), ("right", (6.3, 1.85, -3.75), (0.4, 3.7, 7.5)),
                               ("post", (0, 1.85, -0.2), (1.1, 3.7, 0.4)), ("end", (-5.7, 1.85, -0.2), (1.6, 3.7, 0.4)), ("other end", (5.7, 1.85, -0.2), (1.6, 3.7, 0.4)),
                               ("bench", (-2.8, 0.45, -6.8), (5.2, 0.9, 0.8)), ("roof", (0, 3.8, -3.75), (13, 0.2, 7.5))):
        s.solid(f"workshop {name}", at + middle, size)
    for x in (-2.8, 2.8):
        s.lamp(f"workshop light {'left' if x < 0 else 'right'}", at + (x, 3.2, -3.6), WARM, 9.0, 9.0)
    for name, shape, x, z, yaw, size in (("tool cart", racing.tool_cart(), 0.6, -8.4, 25, (0.8, 0.95, 0.5)), ("drum", racing.drum(), 5.6, -8.0, 0, (0.6, 0.9, 0.6)),
                                         ("tyres", racing.tyres(4, 1), 11.6, -7.0, 0, (0.7, 1.0, 0.7)), ("tyres low", racing.tyres(2, 5), 12.4, -7.5, 0, (0.7, 0.5, 0.7)),
                                         ("bench", v.bench(), -7.6, 9.3, 180, (1.7, 0.5, 0.4)), ("woodpile", v.woodpile(), 6.6, -10.0, 4, (2.2, 1.2, 0.5)),
                                         ("barrel", v.barrel(1), 7.9, -8.9, 0, (0.7, 0.95, 0.7))):
        thing(name, shape, (x, 0, z), yaw)
        s.solid(f"{name} solid", (x, size[1] / 2, z), size, yaw)
    s.mesh("second drum", "meshes/drum.glb", materials_of(CONTENTS / "meshes" / "drum.glb"), (6.25, 0, -8.35), 40)
    s.solid("second drum solid", (6.25, 0.45, -8.35), (0.6, 0.9, 0.6))
    rail = save("barrier", racing.barrier())
    for i, x in enumerate(np.arange(-12, 13.5, 3.0)):
        s.mesh(f"barrier {i + 1}", "meshes/barrier.glb", rail, (x, 0, 11.2), 180)
        s.solid(f"barrier {i + 1} solid", (x, 0.5, 11.2), (3.0, 1.0, 0.12))
    # The cow's meadow, on the other side of a dry wall with a gap in it.
    walls = [save(f"wall {i + 1}", pasture.dry_wall(4.0, 1.05, 0.5, 3 + i)) for i in range(3)]
    for i, z in enumerate((-18.0, -14.1, -10.2, 9.6, 13.5, 17.4)):
        s.mesh(f"wall {i + 1}", f"meshes/wall {i % 3 + 1}.glb", walls[i % 3], on(17.8, z, -0.05), 90 + 2 * (-1) ** i)
        s.solid(f"wall {i + 1} solid", on(17.8, z, 0.5), (0.6, 1.0, 4.0))
    thing("hay rack", pasture.hay_rack(), on(31.0, -6.5), -115)
    s.solid("hay rack solid", on(31.0, -6.5, 0.7), (1.4, 1.4, 2.4), -115 + 90)
    rocks = [save(f"rock {i + 1}", nature.rock((1.3, 0.8, 1.0), 5 + i)) for i in range(3)]
    rng = np.random.default_rng(4)
    for i, (x, z, size) in enumerate([(27.5, 11.5, 1.2), (28.9, 12.3, 0.7), (-20.5, -6.5, 1.4), (-19.2, 8.0, 0.8), (22.0, -13.5, 1.0)]):
        s.mesh(f"rock {i + 1}", f"meshes/rock {i % 3 + 1}.glb", rocks[i % 3], on(x, z, -0.12 * size), rng.uniform(0, 360), size)

    # --- Plants ---
    for kind in ("pine", "broadleaf", "grass", "tall_grass", "flowers"):
        shutil.copy(PLANTS / f"{kind}.glb", CONTENTS / "meshes")
    house = lambda x, z: (np.abs(x + 2) > 7.4) | (z > -10) | (z < -20)
    here = lambda x, z: np.clip((40 - np.hypot(x - 4, z)) / 6, 0, 1) * np.clip((YARD(x, z) - 0.7 - 0.5 * nature.bumps(x, z, 5, 4)) * 1.5, 0, 1) * house(x, z) * ((np.abs(x - 17.8) > 0.4) | (np.abs(z) < 8))
    # Short where the cow grazes, so that one sees its legs.
    grazed = lambda x, z: np.clip((9.0 + 2 * nature.bumps(x, z, 8, 4) - np.hypot(x - 27.0, z - 2.5)) / 2.5, 0, 1)
    planting.layer(s, "grass", "grass", 15, lambda x, z: here(x, z) * (1 - grazed(x, z)), 48, 3, 1)
    planting.layer(s, "grazed grass", "grass", 26, lambda x, z: here(x, z) * grazed(x, z), 48, 6, 1, size=0.4)
    tufts, islands = planting.patches(7, 6.0, 0.30), planting.patches(9, 5.0, 0.25)
    planting.layer(s, "tall grass", "tall_grass", 1.6, lambda x, z: here(x, z) * (YARD(x, z) > 2.2) * np.maximum(tufts(x, z), np.abs(x - 17.8) < 1.4) * (1 - grazed(x, z)), 48, 5)
    planting.layer(s, "flowers", "flowers", 2.4, lambda x, z: here(x, z) * islands(x, z), 48, 4)
    sway = "wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, flutter: 0.02, gusts: 0.6))"
    for i, (x, z, half_x, half_z, many) in enumerate([(-60, -95, 95, 50, 900), (90, -85, 60, 50, 480), (-105, 10, 50, 60, 380), (115, 20, 45, 60, 340)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {many}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.7, max_slope: 60.0, ground_offset: 0.2, translucency: 0.3, "
              f"inner_shade: 0.5, two_sided: true, shadow_distance: 70.0, impostor: Some((distance: 50.0, resolution: 128)), {sway}))")
    for i, (x, z) in enumerate([(-15.5, -16.0), (10.5, -18.5), (30.0, -13.0), (-22.0, 2.5)]):
        s.add(f"tree {i + 1}", place(on(x, z)), f'foliage: Some((mesh_path: "meshes/broadleaf.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: 1.0, max_scale: 1.3, translucency: 0.4, inner_shade: 0.5, two_sided: true, {sway}))")
    s.write(CONTENTS / "scenes" / "yard.soxscene")


def cow():
    """The Highland cow of the hair demo, whole."""
    shutil.copy(HAIR / "meshes" / "cow.glb", CONTENTS / "meshes")
    (CONTENTS / "hair").mkdir(exist_ok=True)
    for style in (HAIR / "hair").glob("cow*.soxhair"):
        shutil.copy(style, CONTENTS / "hair")
    for name in ("cow coat", "bird eye", "pale horn", "horn tip", "nostril", "hair ginger"):
        file = HAIR / "materials" / f"{name}.soxmaterial"
        if file.exists():
            shutil.copy(file, CONTENTS / "materials")
    for picture in (HAIR / "textures").glob("cow*"):
        shutil.copy(picture, CONTENTS / "textures")


if __name__ == "__main__":
    cow()
    scene()
    palette.write(CONTENTS, palette.used_by([CONTENTS / "scenes" / "yard.soxscene", *(CONTENTS / "entities").glob("*.soxentity")]), redraw="--scene" not in sys.argv)
