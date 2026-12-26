#!/usr/bin/env python3
"""Writes the lake with the old aqueduct: land, arches, gates, birds, fish.

    python3 tools/make_aqueduct.py            # everything
    python3 tools/make_aqueduct.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import aqueduct as aq, castle, nature, palette, surfaces, wildlife  # noqa: E402
from demo_kit.scene import Scene, looking, number, place, spin, triple  # noqa: E402

CONTENTS = HERE.parent / "contents"
TREES = HERE.parent.parent / "weather-demo" / "contents" / "meshes"
SHORE = 1.4  # height of the land by the water
DEEP = 6.5
HALF = 5 * aq.BAY / 2  # half the length of the aqueduct
GULLS, CARPS = 36, 40


def inland(x, z):
    """Metres from the water's edge, below 0 on the lake. The lake is long
    from north to south, and narrow where the aqueduct crosses it."""
    waist = 21.5 + 15 * surfaces.smooth(np.abs(z), 6, 40)
    side = np.abs(x) - waist
    end = np.abs(z) - 74
    return np.maximum(side, end) + 2.2 * nature.bumps(x, z, 34, 3) * surfaces.smooth(np.abs(z), 4, 14)


def ground(x, z):
    d = inland(x, z)
    under = -DEEP * surfaces.smooth(-d, 0, 11) ** 0.8
    shore = SHORE * surfaces.smooth(d, -1.0, 5.0)
    # The aqueduct runs into the hills on both sides.
    near = 9.0 * surfaces.smooth(d, 1.5, 16) * surfaces.smooth(-np.abs(z), -26, -3)
    hills = 46 * surfaces.smooth(d, 24, 190) + 5 * nature.bumps(x, z, 70, 5) * surfaces.smooth(d, 14, 60)
    return under + shore + near + hills + 0.05 * nature.bumps(x, z, 6, 7) * surfaces.smooth(np.abs(d), 1, 6)


@nature.surfaces_by(["sand", "meadow", "hills"])
def surface(x, y, z):
    d = inland(x, z) + 0.8 * nature.bumps(x, z, 7, 9)
    return (d > 2.5).astype(int) + (d > 45)


def build():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    fixed = "rigid_body: Some((kind: Fixed, mass: 0.0))"
    as_drawn = "collider: Some((shape: Mesh(convex: false), restitution: 0.1, friction: 0.6))"

    # --- Light ---
    eye, aim = (-7.7, 5.0, 25.9), (0.0, 5.6, 0.0)
    s.add("camera", place(eye, looking(eye, aim)),
          "camera3d: Some((active: true, fov_y_radians: 0.9, z_near: 0.1, z_far: 1500.0, clear_color: (0.4, 0.6, 0.8, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (-0.4, -1.0, -0.35), color: (1.0, 0.96, 0.88), intensity: 3.0, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 16.6, day_length_minutes: 0.0, latitude_deg: 44.0, north_deg: 205.0, clouds: (coverage: 0.36)))")

    # --- Land and water ---
    land = nature.land(ground, nature.lines(260, (-44, 44), 0.9, 42), nature.lines(280, (-80, 80), 0.9, 40), surface)
    s.mesh("land", "meshes/land.glb", save("land", land), (0, 0, 0), 0, 1, fixed, as_drawn)
    s.add("water", place((0, -DEEP / 2, 0)),
          f"collider: Some((shape: Cuboid(half_extents: (60.0, {number(DEEP / 2)}, 90.0)), restitution: 0.0, friction: 0.0, sensor: true))",
          "water_volume: Some((buoyancy: 1.0, drag: 1.0))",
          f"water_surface: Some((size: (120.0, 180.0), height: {number(DEEP / 2)}, depth: {number(DEEP)}, wave_height: 0.05, wave_length: 5.0, clarity: 11.0, "
          "color: (0.016, 0.075, 0.075)))")

    # --- Where one can fly and swim ---
    s.add("air", place((0, 12.0, 0)), "nav_volume: Some((half_extents: (40.0, 12.5, 60.0), voxel: 0.4, medium: Air))")
    s.add("lake", place((0, -DEEP / 2, 0)), f"nav_volume: Some((half_extents: (40.0, {number(DEEP / 2)}, 60.0), voxel: 0.3, medium: Water))")

    # --- The aqueduct and its gates ---
    s.mesh("aqueduct", "meshes/aqueduct.glb", save("aqueduct", aq.walls()), (0, 0, 0), 0, 1, fixed, as_drawn)
    s.mesh("aqueduct stones", "meshes/aqueduct stones.glb", save("aqueduct stones", aq.dressing()))
    grate = save("gate", aq.gate())
    tall, wide = aq.CROWN + 6.2, aq.WIDE - 0.3
    for i in range(5):
        # Down in the lake's bed; the script brings them up.
        bars = s.group(f"gate {i + 1}", ((i - 2) * aq.BAY, -6.6 - tall, 0))
        s.things[-1][1].extend(["rigid_body: Some((kind: Kinematic, mass: 0.0))"])
        bars.mesh("bars", "meshes/gate.glb", grate)
        bars.add("closed", place((0, tall / 2, 0)), f"collider: Some((shape: Cuboid(half_extents: {triple((wide / 2 + 0.1, tall / 2, 0.15))}), restitution: 0.1, friction: 0.5))")

    # --- Rocks in the lake, towers on the shore ---
    parts = {name: save(name, mesh) for name, mesh in {
        "crag": nature.crag((6.0, 12.0, 5.2), 21), "needle": nature.crag((3.9, 14.0, 3.6), 34),
        "boulder": nature.rock((2.6, 1.7, 2.1), 9, "dark stone"), "slab": nature.rock((3.4, 1.0, 2.2), 14, "dark stone"),
        "tower": castle.tower(2.3, 9.0, True, (0, 60, -60)), "ruined tower": castle.tower(2.0, 5.0, False, (0,))}.items()}
    for i, (name, x, y, z, yaw, size) in enumerate([
            ("crag", 14.5, -1.0, 15.0, 30, 1.0), ("needle", 9.0, -2.0, 21.5, 80, 0.85), ("needle", -13.5, -1.0, -15.0, 0, 1.1), ("crag", 3.0, -2.5, -21.0, 120, 1.0),
            ("needle", 17.0, -1.5, -24.0, 200, 1.0), ("crag", -21.0, -3.5, 21.0, 75, 0.9), ("needle", -15.0, -3.6, 14.0, 140, 0.7)]):
        s.mesh(f"crag {i + 1}", f"meshes/{name}.glb", parts[name], (x, y, z), yaw, size, fixed, as_drawn)
    for i, (name, x, z, yaw) in enumerate([("tower", 28.0, -17.0, -60), ("ruined tower", -28.5, -21.0, 50)]):
        y = ground(x, z) - 0.5
        s.mesh(f"tower {i + 1}", f"meshes/{name}.glb", parts[name], (x, y, z), yaw)
        r, up = (2.8, 13.5) if name == "tower" else (2.5, 7.0)
        s.solid(f"tower {i + 1} solid", (x, y + up / 2, z), (2 * r, up, 2 * r), yaw)
    rng = np.random.default_rng(12)
    for i in range(46):
        side, z = rng.choice((-1, 1)), rng.uniform(-60, 44)
        x = side * next(x for x in np.arange(10, 60, 0.25) if inland(side * x, z) > rng.uniform(-1.6, 1.0))
        if abs(z) < 4:
            continue
        size = rng.uniform(0.5, 1.5)
        s.mesh(f"rock {i + 1}", f"meshes/{('boulder', 'slab')[i % 2]}.glb", ["dark stone"], (x, ground(x, z) + 0.12 * size, z), rng.uniform(0, 360), size)

    # --- Birds and fish ---
    plumage = ("gull white", "gull grey", "gull white", "gull grey", "gull white", "gull black", "gull white")
    golden = ("eagle gold", "eagle brown", "eagle dark", "eagle brown", "eagle dark", "eagle dark", "eagle brown")
    rigs = {"gull": wildlife.bird("gull", 0.70, plumage, "beak yellow"), "eagle": wildlife.bird("eagle", 1.35, golden, "beak yellow", 5, 1.15)}
    for i, colors in enumerate((("koi white", "koi orange"), ("koi orange", "koi black"), ("koi gold", "koi white"))):
        rigs[f"carp {i + 1}"] = wildlife.carp(0.85, 4 + i, colors)
    for name, rig in rigs.items():
        rig.write(CONTENTS / "meshes" / f"{name}.glb")
    s_of = lambda i: 1 if i % 2 else -1

    def animal(name, mesh, at, yaw, clip, start, speed, capsule, mover, agent, avoid, script):
        half, r = capsule
        inside = s.group(name, at, yaw)
        s.things[-1][1].extend([
            f'character_mover: Some((mode: "{mover[0]}", settings: (max_speed: {number(mover[1])}, acceleration: {number(mover[2])}, deceleration: {number(mover[2])}, '
            f"capsule_half_height: {number(half)}, capsule_radius: {number(r)}, turn_rate_deg: {number(mover[3])}, swim_speed_scale: 1.0)))",
            f"nav_agent_3d: Some(({agent}))", f"avoidance: Some((radius: {number(r)}, neighbor_dist: {number(avoid)}, time_horizon: 1.5))",
            f"scripts: Some([({script})])"])
        # The meshes look along +Z, what moves along -Z.
        inside.mesh(f"{name} body", f"meshes/{mesh}.glb", rigs[mesh].materials(), (0, 0, 0), 180, 1.0,
                    f'animation_player: Some((clip: "{clip}", time: {number(start)}, speed: {number(speed)}))')

    for i in range(GULLS):
        at = (rng.uniform(-16, 16), rng.uniform(4, 9), s_of(i) * rng.uniform(26, 40))
        animal(f"gull {i + 1}", "gull", at, 0 if s_of(i) > 0 else 180, "fly", rng.uniform(0, 0.6), rng.uniform(0.9, 1.15), (0.02, 0.38), ("flying", rng.uniform(6.0, 7.5), 9.0, 240),
               "turn_radius: 2.5, arrive_radius: 2.5", 7.0, 'path: "logic/traveller.rhai"')
    animal("eagle", "eagle", (0, 14, 34), 0, "fly", 0.0, 0.62, (0.02, 0.6), ("flying", 6.6, 8.0, 180), 'turn_radius: 3.0, arrive_radius: 1.5', 8.0, 'path: "logic/eagle.rhai"')
    for i in range(CARPS):
        at = (rng.uniform(-10, 10), rng.uniform(-2.5, -0.8), s_of(i) * rng.uniform(24, 34))
        animal(f"carp {i + 1}", f"carp {i % 3 + 1}", at, 0 if s_of(i) > 0 else 180, "swim", rng.uniform(0, 1), rng.uniform(0.85, 1.1), (0.02, 0.28), ("swimming", rng.uniform(1.6, 2.3), 3.0, 150),
               "turn_radius: 1.2, arrive_radius: 1.5", 4.0, 'path: "logic/traveller.rhai", values: {"kind": "Carp", "low": -3.2, "high": -0.7, "near": 14.0, "far": 30.0, "lean": 0.0}')

    # --- Plants ---
    for kind in ("pine", "broadleaf", "grass"):
        shutil.copy(TREES / f"{kind}.glb", CONTENTS / "meshes")
    sway = "wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, flutter: 0.02, gusts: 0.6))"
    for i, (x, z, half_x, half_z, count) in enumerate([(-106, 0, 58, 120, 850), (106, 0, 58, 120, 850), (0, -140, 48, 50, 460), (0, 150, 48, 50, 300)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {count}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.7, max_slope: 60.0, altitude: Some((1.5, 90.0)), "
              "ground_offset: 0.2, translucency: 0.3, inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, "
              f"impostor: Some((distance: 45.0, resolution: 128)), {sway}))")
    for i, (kind, x, z, size) in enumerate([("broadleaf", -31.0, -9.0, 1.2), ("pine", 35.0, -9.0, 1.3), ("broadleaf", 33.0, 9.5, 1.2), ("pine", -36.0, 8.0, 1.4), ("pine", 24.5, -34.0, 1.3), ("broadleaf", -35.0, -31.0, 1.2)]):
        s.add(f"tree {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/{kind}.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: {size - 0.1:.1f}, max_scale: {size:.1f}, translucency: 0.4, inner_shade: 0.5, two_sided: true, {sway}))")
    for i, x in enumerate((-38, 38)):
        s.add(f"grass {i + 1}", place((x, 0, 0)), f'foliage: Some((mesh_path: "meshes/grass.glb", count: 26000, seed: {i + 1}, half_extents: (17.0, 50.0), '
              "min_scale: 0.6, max_scale: 1.2, altitude: Some((0.9, 14.0)), cull_distance: 70.0, shadow_distance: 15.0, translucency: 0.6, "
              "inner_shade: 0.65, two_sided: true, wind: Some((strength: 0.16, frequency: 0.7, direction: (1.0, 0.0), bend_by_height: 0.0, gusts: 0.7))))")
    s.write(CONTENTS / "scenes" / "aqueduct.soxscene")


if __name__ == "__main__":
    build()
    needed = palette.used_by([CONTENTS / "scenes" / "aqueduct.soxscene"])
    palette.write(CONTENTS, needed, redraw="--scene" not in sys.argv)
