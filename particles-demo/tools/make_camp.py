#!/usr/bin/env python3
"""Writes the camp of the particles demo: land, tent, rocket, scene.

    python3 tools/make_camp.py            # everything
    python3 tools/make_camp.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
The effects in `contents/effects/` are written by hand.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import nature, palette, surfaces, village as v  # noqa: E402
from demo_kit.scene import Scene, looking, number, place, spin  # noqa: E402

CONTENTS = HERE.parent / "contents"
TREES = HERE.parent.parent / "weather-demo" / "contents" / "meshes"
WARM = (1.0, 0.62, 0.30)
# The script and the effects count on these places.
FIRE, SPARKS, RAIN = np.array([-6.0, 0.0, 0.0]), np.array([0.0, 0.0, 0.0]), np.array([6.0, 0.0, 0.0])


def ground(x, z):
    far = np.hypot(x / 1.25, z + 1)
    return (0.05 * nature.bumps(x, z, 5, 4) * surfaces.smooth(far, 12, 16) + 1.2 * nature.bumps(x, z, 30, 6) * surfaces.smooth(far, 16, 40)
            + 34 * surfaces.smooth(far, 26, 170))


@nature.surfaces_by(["earth", "meadow", "hills"])
def surface(x, y, z):
    far = np.hypot(x / 1.25, z + 1) + 1.4 * nature.bumps(x, z, 8, 9)
    return (far > 11).astype(int) + (far > 45)


def build():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    parts = {name: save(name, mesh) for name, mesh in {
        "tent": nature.tent(), "log seat": nature.seat_log(), "stump": nature.stump(), "firewood": v.firewood(), "woodpile": v.woodpile(1.8, 0.95),
        "fire stone": nature.rock((0.44, 0.36, 0.38), 3), "boulder": nature.rock((1.5, 1.1, 1.2), 9, "dark stone"), "slab": nature.rock((2.4, 0.8, 1.6), 14, "dark stone"),
        "barrel": v.barrel(1), "crate": v.crate(0.8, 0.62, 0.6, seed=3), "trough": v.fountain(), "lantern": v.lantern(),
        "cabin": v.house(7.0, 7.0, 2, 3.0, seed=1), "rocket": nature.rocket(),
    }.items()}
    pipe = v.mesh(40)
    pipe.lathe("iron", [(0.0, -0.26), (0.055, -0.26), (0.055, 0.12), (0.075, 0.13), (0.075, 0.24), (0.045, 0.26), (0.04, 0.10), (0.0, 0.10)], sides=24)
    parts["nozzle"] = save("nozzle", pipe)
    parts["cabin"] = v.painted(parts["cabin"], "ochre", "green")
    thing = lambda name, mesh, at, yaw=0.0, size=1.0, *more: s.mesh(name, f"meshes/{mesh}.glb", parts[mesh], at, yaw, size, *more)
    fixed = "rigid_body: Some((kind: Fixed, mass: 0.0))"

    eye, aim = (0.0, 2.7, 12.6), (0.0, 2.4, 0.0)
    s.add("camera", place(eye, looking(eye, aim)),
          "camera3d: Some((active: true, fov_y_radians: 0.85, z_near: 0.1, z_far: 1000.0, clear_color: (0.02, 0.03, 0.05, 1.0)))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 18.55, day_length_minutes: 0.0, north_deg: 20.0, clouds: (coverage: 0.25)))")
    s.add("sun", "directional_light: Some((direction: (-0.5, -1.0, -0.4), color: (0.6, 0.7, 1.0), intensity: 0.4, cast_shadows: true))")
    s.add("ambient", "ambient_light: Some((color: (0.5, 0.6, 0.9), intensity: 0.3))")
    s.mesh("land", "meshes/land.glb", save("land", nature.land(ground, nature.lines(210, (-20, 20), 0.7, 44), nature.lines(210, (-18, 18), 0.7, 44), surface)),
           (0, 0, 0), 0, 1, fixed, "collider: Some((shape: Mesh(convex: false), restitution: 0.1, friction: 0.6))")

    # --- The campfire ---
    thing("firewood", "firewood", FIRE + [0, 0.03, 0], 0, 1.8)
    for i in range(9):
        a = i / 9 * 2 * np.pi
        thing(f"fire stone {i + 1}", "fire stone", FIRE + [1.0 * np.cos(a), 0.10, 1.0 * np.sin(a)], i * 77, 0.85 + 0.25 * ((i * 7) % 5) / 5)
    s.add("campfire", place(FIRE + [0, 0.25, 0]), 'fx_emitter: Some((fx_path: "effects/campfire.soxfx"))')
    thing("log seat 1", "log seat", FIRE + [-0.6, 0, 2.6], -14)
    thing("log seat 2", "log seat", FIRE + [-2.7, 0, 0.6], 82)
    thing("stump 1", "stump", FIRE + [2.2, 0, -1.3], 30)
    thing("tent", "tent", FIRE + [-2.4, 0, -3.3], 32, 1.25)
    thing("woodpile", "woodpile", FIRE + [2.3, 0, -4.2], -12)

    # --- The sparks: a pipe on a barrel ---
    thing("sparks stand", "barrel", SPARKS)
    s.add("sparks", place(SPARKS + [0, 1.35, 0]), 'fx_emitter: Some((fx_path: "effects/sparks.soxfx"))')
    thing("nozzle", "nozzle", SPARKS + [0, 1.2, 0])
    thing("crate 1", "crate", SPARKS + [1.15, 0, -1.1], 25)
    thing("lantern", "lantern", SPARKS + [1.15, 0.62, -1.1], 10)
    s.lamp("lantern light", SPARKS + [1.15, 0.80, -0.80], WARM, 3.0, 6.0)

    # --- What the cloud rains on ---
    thing("trough", "trough", RAIN + [0.2, 0, -0.1], 14)
    s.add("trough water", place(RAIN + [0.2, 0.5, -0.1], spin(14)),
          "water_surface: Some((size: (2.24, 0.88), height: 0.0, depth: 0.4, wave_height: 0.004, wave_length: 0.5, ripples: 0.5, clarity: 1.2, "
          "color: (0.02, 0.05, 0.05), foam: 0.0))")
    thing("boulder 1", "boulder", RAIN + [2.1, 0.3, -1.3], 40)
    thing("barrel 1", "barrel", RAIN + [-1.8, 0, -1.2], 60)
    thing("slab 1", "slab", RAIN + [2.4, 0.12, 1.3], 100, 0.7)
    s.add("cloud", place(RAIN + [0, 5.0, 0]), 'fx_emitter: Some((fx_path: "effects/cloud.soxfx"))')

    s.add_file("rocket", "entities/rocket.soxentity", place((9.0, 5.6, -3.0)))
    thing("cabin", "cabin", (12.5, ground(12.5, -20.0) - 0.1, -20.0), -22, 1.0)
    for i, (x, z, yaw, size) in enumerate([(-11.5, 5.5, 10, 1.2), (11.5, 4.8, 200, 1.4), (-12.8, 1.0, 90, 0.9), (3.5, -8.5, 40, 1.3), (-1.5, -10.0, 260, 1.0)]):
        thing(f"rock {i + 1}", ("boulder", "slab")[i % 2], (x, ground(x, z) + 0.12, z), yaw, size)

    # --- Plants ---
    for kind in ("pine", "broadleaf", "grass"):
        shutil.copy(TREES / f"{kind}.glb", CONTENTS / "meshes")
    sway = "wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, flutter: 0.02, gusts: 0.6))"
    for i, (x, z, half_x, half_z, count) in enumerate([(-58, -10, 36, 60, 330), (60, -10, 36, 60, 330), (-8, -62, 30, 34, 190), (-8, -20, 11, 4, 9)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {count}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.6, max_slope: 60.0, "
              "ground_offset: 0.2, translucency: 0.3, inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, "
              f"impostor: Some((distance: 45.0, resolution: 128)), {sway}))")
    for i, (x, z) in enumerate([(-15.0, -5.0), (-17.5, 2.5), (16.5, -7.5), (19.0, 0.5), (5.0, -16.0)]):
        s.add(f"tree {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/{("pine", "broadleaf")[i % 2]}.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: 0.9, max_scale: 1.1, translucency: 0.45, inner_shade: 0.5, two_sided: true, {sway}))")
    s.write(CONTENTS / "scenes" / "particles.soxscene")


if __name__ == "__main__":
    build()
    needed = palette.used_by([CONTENTS / "scenes" / "particles.soxscene", CONTENTS / "entities" / "rocket.soxentity"])
    palette.write(CONTENTS, needed, redraw="--scene" not in sys.argv)
