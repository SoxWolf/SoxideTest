#!/usr/bin/env python3
"""Writes the lake of the water demo: land, village, raft, pier, scene.

    python3 tools/make_lake.py            # everything
    python3 tools/make_lake.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import nature, palette, surfaces, village as v  # noqa: E402
from demo_kit.scene import Scene, looking, number, place, spin, triple  # noqa: E402
from demo_kit.shapes import turn  # noqa: E402

CONTENTS = HERE.parent / "contents"
TREES = HERE.parent.parent / "weather-demo" / "contents" / "meshes"
WARM = (1.0, 0.62, 0.30)
SHORE = 1.1  # height of the ground the village stands on
RAFT = (3.0, 0.5, 2.2)


def inland(x, z):
    """Metres from the water's edge, below 0 on the lake."""
    return (np.hypot(x / 62, (z - 22) / 58) - 1) * 60 + 2.5 * nature.bumps(x, z, 45, 3) * surfaces.smooth(np.abs(x + 6), 5, 20)


def ground(x, z):
    d = inland(x, z)
    under = -5.0 * surfaces.smooth(-d, 0, 26) ** 0.8
    beach = SHORE * surfaces.smooth(d, -1.5, 9.0)
    hills = 42 * surfaces.smooth(d, 40, 200) + 5 * nature.bumps(x, z, 70, 5) * surfaces.smooth(d, 36, 90)
    return under + beach + hills + 0.05 * nature.bumps(x, z, 6, 7) * surfaces.smooth(np.abs(d), 1, 6)


@nature.surfaces_by(["sand", "meadow", "hills"])
def surface(x, y, z):
    d = inland(x, z) + 0.8 * nature.bumps(x, z, 7, 9)
    return (d > 5.5).astype(int) + (d > 40)


def build():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    def thing(name, mesh, at, yaw=0.0, *more):
        s.mesh(name, f"meshes/{mesh}.glb", parts[mesh], at, yaw, 1.0, *more)

    fixed = "rigid_body: Some((kind: Fixed, mass: 0.0))"
    box = lambda size: (f"collider: Some((shape: Cuboid(half_extents: {triple(np.divide(size, 2))}), restitution: 0.1, friction: 0.5))")
    floats = lambda mass, size, lift, drag=None: (f"rigid_body: Some((kind: Dynamic, mass: {number(mass)}))", box(size),
                                                  f"buoyancy: Some((lift: {number(lift)}{f', drag: {number(drag)}' if drag else ''}))")

    # --- Light ---
    eye, aim = (0.0, 4.6, -2.0), (0.0, 2.2, -14.0)
    s.add("camera", place(eye, looking(eye, aim)),
          "camera3d: Some((active: true, fov_y_radians: 0.9, z_near: 0.1, z_far: 1500.0, clear_color: (0.4, 0.6, 0.8, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (-0.4, -1.0, -0.35), color: (1.0, 0.96, 0.88), intensity: 3.0, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 17.3, day_length_minutes: 0.0, latitude_deg: 46.0, north_deg: 320.0, "
          "clouds: (coverage: 0.38)))")

    # --- Land and water ---
    s.mesh("land", "meshes/land.glb", save("land", nature.land(ground, nature.lines(260, (-48, 48), 0.8, 42), nature.lines(260, (-48, -30), 0.5, 60), surface)), (0, 0, 0), 0, 1, fixed,
           "collider: Some((shape: Mesh(convex: false), restitution: 0.1, friction: 0.5))")
    s.add("water", place((0, -2.5, 0)),
          "collider: Some((shape: Cuboid(half_extents: (80.0, 2.5, 80.0)), restitution: 0.0, friction: 0.0, sensor: true))",
          "water_volume: Some((buoyancy: 1.3, drag: 2.0))",
          "water_surface: Some((size: (160.0, 160.0), height: 2.5, depth: 5.0, wave_height: 0.16, wave_length: 7.0, clarity: 3.2, "
          "color: (0.012, 0.055, 0.060)))")

    # --- The village ---
    parts = {name: save(name, mesh) for name, mesh in {
        "gable house": v.house(7.0, 7.0, 2, 3.0, seed=1), "balcony house": v.house(8.2, 7.0, 2, 3.1, seed=4, braces=False, balcony=True),
        "tall house": v.house(6.2, 6.6, 3, 2.9, seed=9), "barrel": v.barrel(1), "crate": v.crate(0.9, 0.9, 0.9, seed=3),
        "woodpile": v.woodpile(), "bench": v.bench(), "pier": nature.pier(17.0), "boat": nature.boat(),
        "stone": nature.rock((0.8, 0.62, 0.7), 5), "boulder": nature.rock((2.6, 1.7, 2.1), 9, "dark stone"), "slab": nature.rock((3.4, 1.0, 2.2), 14, "dark stone"),
    }.items()}
    tower, nave = v.church()
    parts["church tower"], parts["church nave"] = save("church tower", tower), save("church nave", nave)
    post, bulb = v.lamp_post()
    parts["lamp post"] = save("lamp post", post)
    deck, lantern = nature.raft(*np.take(RAFT, [0, 2, 1]))
    parts["raft"] = save("raft", deck)
    parts["lantern"] = save("lantern", v.lantern())

    for i, (kind, x, z, yaw, plaster, shutter) in enumerate([
            ("gable house", -27.0, -40.5, 24, "white", "red"), ("balcony house", -15.5, -45.0, 10, "ochre", "green"),
            ("tall house", 6.5, -47.0, -4, "rose", "blue"), ("balcony house", 17.0, -45.5, -13, "cream", "red"),
            ("gable house", 28.0, -40.0, -30, "ochre", "blue"), ("tall house", -6.5, -58.0, 6, "cream", "green"), ("gable house", 13.0, -60.0, -8, "white", "green")]):
        s.mesh(f"house {i + 1}", f"meshes/{kind}.glb", v.painted(parts[kind], plaster, shutter), (x, SHORE - 0.05, z), yaw)
    for name in ("church tower", "church nave"):
        s.mesh(name, f"meshes/{name}.glb", v.painted(parts[name]), (0.5, SHORE + 0.8, -66), 4)

    # --- The pier ---
    head = np.array([-6.0, 0.0, -36.5])
    thing("pier", "pier", head)
    s.solid("pier solid", head + [0, 0.25, 8.5], (2.3, 1.1, 17.0))
    for i, (dx, dz) in enumerate([(-1.35, 1.0), (1.35, 9.5)]):
        at = head + [dx, 0.7 if i else SHORE * 0.6, dz]
        thing(f"lamp post {i + 1}", "lamp post", at, 90 if i else 0)
        s.lamp(f"lamp {i + 1}", at + turn(90 if i else 0) @ (bulb + [0, -0.16, 0]), WARM, 14.0, 14.0)
    for i, (name, dx, dz, yaw) in enumerate([("barrel", -0.7, 13.6, 20), ("barrel", -0.75, 12.8, 80), ("crate", 0.55, 14.8, 12), ("crate", 0.6, 3.6, -20)]):
        thing(f"{name} on the pier {i + 1}", name, head + [dx, 0.77, dz], yaw)
    for i, (x, z, yaw) in enumerate([(4.6, -36.6, 158), (8.2, -36.9, 205), (-12.5, -35.8, 170)]):
        thing(f"boat {i + 1}", "boat", (x, ground(x, z) - 0.06, z), yaw)
    thing("bench 1", "bench", (-11.5, SHORE, -39.8), 8)
    thing("woodpile", "woodpile", (22.0, SHORE, -41.0), -16)

    # --- Rocks along the shore ---
    rng = np.random.default_rng(12)
    count = 0
    for a in np.linspace(0, 2 * np.pi, 58, endpoint=False):
        a += rng.uniform(-0.05, 0.05)
        reach = rng.uniform(0.94, 1.015)
        x, z = 62 * reach * np.sin(a), 22 - 58 * reach * np.cos(a)
        if abs(x + 4) < 16 and z < 0 or rng.random() < 0.25:
            continue
        count += 1
        size = rng.uniform(0.5, 1.5)
        s.mesh(f"rock {count}", f"meshes/{('boulder', 'slab')[count % 2]}.glb", ["dark stone"], (x, ground(x, z) + 0.12 * size, z), rng.uniform(0, 360), size)

    # --- What floats ---
    at = np.array([0.0, 0.3, -14.0])
    boards = s.group("raft", at, 0)
    s.things[-1][1].extend(floats(60.0, RAFT, 2.5, 0.6))
    boards.mesh("raft boards", "meshes/raft.glb", parts["raft"])
    boards.mesh("raft lantern", "meshes/lantern.glb", parts["lantern"], lantern - [0, 0.42, 0])
    boards.lamp("raft light", lantern - [0, 0.45, 0], WARM, 2.5, 7.0)
    for i, (name, x, y, z, yaw) in enumerate([("crate", -5.0, 2.0, -17.0, 20), ("crate", 4.5, 4.0, -19.0, -30), ("barrel", -3.2, 5.0, -22.0, 0), ("barrel", 7.5, 2.0, -15.0, 60)]):
        body = floats(20.0, (0.9, 0.9, 0.9), 2.0) if name == "crate" else floats(16.0, (0.6, 0.9, 0.6), 2.0)
        adrift(s, f"{name} {i + 1}", name, parts[name], (x, y, z), yaw, body)
    adrift(s, "stone 5", "stone", parts["stone"], (6.0, 3.0, -15.0), 0, floats(80.0, (0.7, 0.55, 0.6), 0.4))

    # --- Plants ---
    for kind in ("pine", "broadleaf", "grass"):
        shutil.copy(TREES / f"{kind}.glb", CONTENTS / "meshes")
    sway = "wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, flutter: 0.02, gusts: 0.6))"
    for i, (x, z, half_x, half_z, count) in enumerate([(-122, 0, 55, 110, 900), (122, 0, 55, 110, 900), (0, -128, 66, 46, 520), (0, 150, 66, 50, 300)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {count}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.7, max_slope: 60.0, altitude: Some((1.4, 80.0)), "
              "ground_offset: 0.2, translucency: 0.3, inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, "
              f"impostor: Some((distance: 45.0, resolution: 128)), {sway}))")
    for i, (kind, x, z) in enumerate([("broadleaf", -21.0, -37.5), ("pine", -34.0, -36.0), ("broadleaf", 23.5, -37.5), ("pine", 35.5, -34.0), ("pine", 1.0, -53.0), ("pine", -21.0, -55.0),
                                      ("broadleaf", 24.0, -54.0)]):
        s.add(f"tree {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/{kind}.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: 0.9, max_scale: 1.1, translucency: 0.45, inner_shade: 0.5, two_sided: true, {sway}))")
    s.add("grass", place((0, 0, -45)), 'foliage: Some((mesh_path: "meshes/grass.glb", count: 30000, seed: 1, half_extents: (45.0, 14.0), '
          "min_scale: 0.6, max_scale: 1.2, altitude: Some((0.85, 3.0)), cull_distance: 60.0, shadow_distance: 15.0, translucency: 0.6, "
          "inner_shade: 0.65, two_sided: true, wind: Some((strength: 0.16, frequency: 0.7, direction: (1.0, 0.0), bend_by_height: 0.0, gusts: 0.7))))")
    s.write(CONTENTS / "scenes" / "water.soxscene")

    # --- What the script throws in ---
    one = Scene()
    adrift(one, "crate", "crate", parts["crate"], (0, 0, 0), 0, floats(20.0, (0.9, 0.9, 0.9), 2.0))
    adrift(one, "stone", "stone", parts["stone"], (0, 0, 0), 0, floats(80.0, (0.7, 0.55, 0.6), 0.4))
    for entity in one.things:
        one.write_entity(entity, CONTENTS / "entities" / f"{entity[0]}.soxentity")


def adrift(s, name, mesh, materials, at, yaw, body):
    """Its box has the origin in the middle, the meshes stand on theirs."""
    inside = s.group(name, at, yaw)
    s.things[-1][1].extend(body)
    down = {"crate": 0.45, "barrel": 0.46}.get(mesh, 0.0)
    inside.mesh(f"{name} looks", f"meshes/{mesh}.glb", materials, (0, -down, 0))


if __name__ == "__main__":
    build()
    needed = palette.used_by([CONTENTS / "scenes" / "water.soxscene", *(CONTENTS / "entities").glob("*.soxentity")])
    palette.write(CONTENTS, needed, redraw="--scene" not in sys.argv)
