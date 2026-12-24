#!/usr/bin/env python3
"""Writes the place the creatures stand in: a village square, and the scene.

    python3 tools/make_square.py            # everything
    python3 tools/make_square.py --scene    # all but the textures

Needs numpy and Pillow, and the creatures of `make_creatures.py`. Run it again
after changing a number here or in `../../tools/demo_kit`; what was changed in
the editor is then written over.
"""
import json
import shutil
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import farm, nature, palette, surfaces, village as v  # noqa: E402
from demo_kit.scene import Scene, number, place, spin, triple  # noqa: E402
from demo_kit.shapes import turn  # noqa: E402

CONTENTS = HERE.parent / "contents"
TREES = HERE.parent.parent / "weather-demo" / "contents" / "meshes"
WARM = (1.0, 0.62, 0.30)


def ground(x, z):
    far = np.hypot(x, z)
    return 1.5 * nature.bumps(x, z, 34, 6) * surfaces.smooth(far, 30, 55) + 46 * surfaces.smooth(far, 46, 220)


@nature.surfaces_by(["cobbles", "meadow", "hills"])
def surface(x, y, z):
    far = np.hypot(x, z)
    return (far + 1.2 * nature.bumps(x, z, 7, 9) > 21).astype(int) + (far > 62)


def materials_in(name):
    data = (CONTENTS / "meshes" / f"{name}.glb").read_bytes()
    return [m["name"] for m in json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])["materials"]]


def steps():
    """Two broad steps of stone, 0.12 m each, before a low platform."""
    m = v.mesh(81)
    for top, z0, z1 in ((0.12, -5.0, -3.0), (0.24, -6.0, -4.0)):
        for i in range(7):
            m.box("stone", (-4.5 + (i + 0.5) * 9 / 7, top / 2 - 0.05, (z0 + z1) / 2), (9 / 7 - 0.006, top + 0.1, z1 - z0), bevel=0.018, grain=0)
    return m


def build():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    post, bulb = v.lamp_post()
    parts = {name: save(name, mesh) for name, mesh in {
        "steps": steps(), "packing crate": farm.packing_crate(1.0, 2), "fountain": v.fountain(), "barrel": v.barrel(1), "bench": v.bench(),
        "crate of red apples": v.crate(seed=1, apples="apples red"), "crate of green apples": v.crate(seed=2, apples="apples green"), "crate": v.crate(0.8, 0.62, 0.6, seed=3),
        "table": v.table(), "woodpile": v.woodpile(), "lamp post": post, "shelter": v.shelter(),
        "gable house": v.house(7.0, 7.0, 2, 3.0, seed=1, dark=0.9), "balcony house": v.house(8.2, 7.0, 2, 3.1, seed=4, braces=False, balcony=True, dark=0.9),
        "tall house": v.house(6.2, 6.6, 3, 2.9, seed=9, dark=0.9),
    }.items()}
    tower, nave = v.church()
    parts["church tower"], parts["church nave"] = save("church tower", tower), save("church nave", nave)

    def thing(name, mesh, at, yaw=0.0, size=1.0, *more):
        s.mesh(name, f"meshes/{mesh}.glb", parts[mesh], at, yaw, size, *more)

    # --- Light and ground ---
    s.add("camera", place((0.0, 2.0, 5.5)), "camera3d: Some((active: true, fov_y_radians: 0.8, z_near: 0.1, z_far: 1000.0, clear_color: (0.4, 0.6, 0.8, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (-0.45, -1.0, -0.6), color: (1.0, 0.95, 0.87), intensity: 3.0, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 15.8, day_length_minutes: 0.0, latitude_deg: 44.0, north_deg: 235.0, clouds: (coverage: 0.35)))")
    s.mesh("land", "meshes/land.glb", save("land", nature.land(ground, nature.lines(230, (-22, 22), 1.0, 44), nature.lines(230, (-22, 22), 1.0, 44), surface)), (0, 0, 0))
    firm = lambda size: ("rigid_body: Some((kind: Fixed, mass: 0.0))", f"collider: Some((shape: Cuboid(half_extents: {triple(np.divide(size, 2))}), restitution: 0.0, friction: 0.9))")
    s.add("ground", place((0, -0.5, 0)), *firm((80, 1, 80)))
    s.add("step", place((0, 0.06, -4.0)), *firm((9.0, 0.12, 2.0)))
    s.add("high step", place((0, 0.12, -5.0)), *firm((9.0, 0.24, 2.0)))
    thing("steps", "steps", (0, 0, 0))

    # --- The creatures ---
    for name, at, yaw in (("person", (0, 0, 0), 0), ("dog", (-2.4, 0, 0.2), 28.65), ("spider", (2.5, 0, 0.2), -22.92)):
        s.mesh(name, f"meshes/{name}.glb", materials_in(name), at, yaw, 1.0, "animation_player: Some(())", "physical_body: Some(())")

    # --- The square ---
    thing("fountain", "fountain", (-6.6, 0, -4.6), 62)
    s.add("fountain water", place((-6.6, 0.5, -4.6), spin(62)), "water_surface: Some((size: (2.24, 0.88), height: 0.0, depth: 0.4, wave_height: 0.004, wave_length: 0.5, "
          "ripples: 0.5, clarity: 1.2, color: (0.02, 0.05, 0.05), foam: 0.0))")
    s.solid("fountain stone", (-6.6, 0.3, -4.6), (2.5, 0.6, 1.15), 62)
    stall = np.array([9.2, 0.0, -5.2])
    thing("shelter", "shelter", stall, -38)
    on = lambda x, y, z: stall + turn(-38) @ np.array([x, y, z])
    thing("market table", "table", on(1.0, 0.08, -2.2), -36)
    for i, (x, kind) in enumerate(((0.35, "crate of red apples"), (1.05, "crate of green apples"), (1.72, "crate of red apples"))):
        thing(f"apples {i + 1}", kind, on(x, 0.86, -2.2), -36 + 5 * i)
    for i, (kind, x, z, yaw) in enumerate((("barrel", 3.0, -1.0, 0), ("barrel", 3.0, -1.8, 50), ("crate", -2.9, -3.7, 5))):
        thing(f"stall {kind} {i + 1}", kind, on(x, 0.08, z), yaw)
    for i, (x, z, yaw) in enumerate(((-9.6, 2.4, 80), (5.2, -9.8, -8), (-2.6, -9.9, 4))):
        thing(f"bench {i + 1}", "bench", (x, 0, z), yaw)
        s.solid(f"bench {i + 1} solid", (x, 0.24, z), (1.7, 0.48, 0.4), yaw)
    thing("woodpile", "woodpile", (-11.2, 0, -5.8), 65)
    for i, (x, z, yaw) in enumerate(((-5.4, -8.8, 20), (5.6, -8.6, 160), (-9.4, 5.8, 0), (9.0, 5.4, 180))):
        thing(f"lamp post {i + 1}", "lamp post", (x, 0, z), yaw)
        s.lamp(f"lamp post {i + 1} light", np.array([x, 0, z]) + turn(yaw) @ (bulb + [0, -0.16, 0]), WARM, 6.0, 9.0)
    houses = [("balcony house", -5.4, -14.2, 8, "cream", "green"), ("gable house", 5.2, -14.6, -7, "ochre", "blue"), ("tall house", -14.4, -8.6, 48, "rose", "blue"),
              ("tall house", 15.0, -13.0, -44, "white", "red"), ("gable house", -16.6, 1.6, 88, "white", "red"), ("balcony house", 16.4, 2.4, -92, "rose", "green"),
              ("gable house", -13.6, 12.0, 130, "ochre", "green"), ("tall house", -4.4, 16.4, 172, "cream", "red"), ("balcony house", 5.6, 16.6, 186, "ochre", "blue"),
              ("gable house", 14.4, 12.2, -132, "cream", "red")]
    for i, (kind, x, z, yaw, plaster, shutter) in enumerate(houses):
        s.mesh(f"house {i + 1}", f"meshes/{kind}.glb", v.painted(parts[kind], plaster, shutter), (x, 0, z), yaw)
        s.solid(f"house {i + 1} walls", np.array([x, 3.5, z]) + turn(yaw) @ [0, 0, -3.5], (7.0, 7.0, 7.0), yaw)
    for name in ("church tower", "church nave"):
        s.mesh(name, f"meshes/{name}.glb", v.painted(parts[name]), (0.4, 0, -29.0), 3)

    # --- Plants ---
    for kind in ("pine", "broadleaf"):
        shutil.copy(TREES / f"{kind}.glb", CONTENTS / "meshes")
    sway = "wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, flutter: 0.02, gusts: 0.6))"
    for i, (x, z, half_x, half_z, count) in enumerate([(-120, 0, 60, 110, 620), (120, 0, 60, 110, 620), (0, -125, 60, 56, 400), (0, 118, 60, 50, 320)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {count}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.6, max_slope: 60.0, "
              "ground_offset: 0.2, translucency: 0.3, inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, "
              f"impostor: Some((distance: 45.0, resolution: 128)), {sway}))")
    for i, (kind, x, z) in enumerate([("broadleaf", -10.2, -12.6), ("broadleaf", 10.6, -14.8), ("broadleaf", -10.8, 7.4), ("pine", 21.0, -7.0), ("pine", -22.0, -5.0), ("broadleaf", 11.8, 7.6)]):
        s.add(f"tree {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/{kind}.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: 0.8, max_scale: 1.0, translucency: 0.45, inner_shade: 0.5, two_sided: true, {sway}))")
    s.write(CONTENTS / "scenes" / "creatures.soxscene")

    # --- What the script throws ---
    one = Scene()
    names = ", ".join(f'Some("materials/{m}.soxmaterial")' for m in parts["packing crate"])
    one.add("crate", place(scale=(0.35,) * 3), f'mesh3d: Some((mesh_path: Some("meshes/packing crate.glb"), materials: [{names}]))',
            "rigid_body: Some((kind: Dynamic, mass: 20.0))", "collider: Some((shape: Cuboid(half_extents: (0.5, 0.5, 0.5)), restitution: 0.1, friction: 0.6))")
    one.write_entity(one.things[0], CONTENTS / "entities" / "crate.soxentity")


if __name__ == "__main__":
    build()
    palette.write(CONTENTS, palette.used_by([CONTENTS / "scenes" / "creatures.soxscene", CONTENTS / "entities" / "crate.soxentity"]), redraw="--scene" not in sys.argv)
