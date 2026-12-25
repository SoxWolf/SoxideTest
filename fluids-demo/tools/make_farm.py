#!/usr/bin/env python3
"""Writes the farmyard of the fluids demo: tank, fence, straw, house, scene.

    python3 tools/make_farm.py            # everything
    python3 tools/make_farm.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import farm, nature, palette, surfaces, village as v  # noqa: E402
from demo_kit.scene import Scene, looking, number, place, spin, triple  # noqa: E402

CONTENTS = HERE.parent / "contents"
TREES = HERE.parent.parent / "weather-demo" / "contents" / "meshes"
WARM = (1.0, 0.72, 0.42)
# Inside of the tank and of the house, as (x, z). The script counts on them.
TANK = (-8.0, -2.0), (-2.0, 2.0)
HOUSE = (-4.4, -11.0), (4.4, -7.0)
CEILING, LINTEL, HATCH = 2.8, 2.0, (1.9, -10.0, 3.3, -8.6)


def ground(x, z):
    far = np.hypot(x / 1.25, z + 3)
    return (0.03 * nature.bumps(x, z, 5, 4) * surfaces.smooth(far, 15, 20) + 1.6 * nature.bumps(x, z, 34, 6) * surfaces.smooth(far, 20, 50)
            + 46 * surfaces.smooth(far, 44, 220))


@nature.surfaces_by(["earth", "meadow", "hills"])
def surface(x, y, z):
    far = np.hypot(x / 1.35, z + 3) + 1.6 * nature.bumps(x, z, 8, 9)
    return (far > 11.5).astype(int) + (far > 60)


def build():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    parts = {name: save(name, mesh) for name, mesh in {
        "tank": farm.tank(*TANK, 1.42, 0.72, -5.55), "gate": farm.gate(), "gate frame": farm.gate_frame(), "pillar": farm.pillar(), "spout": farm.spout(),
        "drain": farm.drain(), "straw": farm.straw_patch(5.0, 3.6), "packing crate": farm.packing_crate(1.0, 2), "packing crate 2": farm.packing_crate(1.0, 5),
        "nozzle": farm.nozzle(), "nozzle stand": farm.nozzle_stand(), "hose": farm.coil(),
        "open house": farm.open_house(*HOUSE, CEILING, LINTEL, HATCH, (0.0, 0.1, -9.5, -8.5, 2.2)), "sliding door": farm.sliding_door(), "hatch": farm.hatch_lid(),
        "stove": farm.stove(), "dresser": farm.dresser(), "table": v.table(1.5, 0.75), "bench": v.bench(1.4),
        "barrel": v.barrel(1), "crate": v.crate(0.8, 0.62, 0.6, seed=3), "woodpile": v.woodpile(1.8, 0.95), "lantern": v.lantern(),
        "gable house": v.house(7.0, 7.0, 2, 3.0, seed=1, dark=1.0), "balcony house": v.house(8.2, 7.0, 2, 3.1, seed=4, braces=False, balcony=True, dark=1.0),
        "boulder": nature.rock((1.5, 1.1, 1.2), 9, "dark stone"), "slab": nature.rock((2.4, 0.8, 1.6), 14, "dark stone"),
    }.items()}
    tower, nave = v.church()
    parts["church tower"], parts["church nave"] = save("church tower", tower), save("church nave", nave)
    parts["open house"] = v.painted(parts["open house"])
    parts["dresser"] = v.painted(parts["dresser"], shutter="green")

    def thing(name, mesh, at, yaw=0.0, size=1.0, *more):
        s.mesh(name, f"meshes/{mesh}.glb", parts[mesh], at, yaw, size, *more)

    body = lambda kind, size, mass=0.0: (
        f"rigid_body: Some((kind: {kind}, mass: {number(mass)}))",
        f"collider: Some((shape: Cuboid(half_extents: {triple(np.divide(size, 2))}), restitution: 0.05, friction: 0.6))")
    burns = lambda cell, resistance, seconds, size=None: (
        f"flammable: Some(({f'size: Some({triple(size)}), ' if size else ''}cell: {number(cell)}, resistance: {number(resistance)}, burn_seconds: {number(seconds)}))")

    # --- Light and land ---
    s.add("camera", place((0.4, 5.4, 9.2), spin(0, -24)),
          "camera3d: Some((active: true, fov_y_radians: 0.9, z_near: 0.1, z_far: 1200.0, clear_color: (0.4, 0.6, 0.8, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (-0.5, -1.0, -0.45), color: (1.0, 0.95, 0.86), intensity: 3.0, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 16.5, day_length_minutes: 0.0, latitude_deg: 44.0, north_deg: 210.0, clouds: (coverage: 0.35)))")
    s.add("weather", "fire_weather: Some((wind: (0.0, 0.0, 0.0), rain: 0.0))")
    s.mesh("land", "meshes/land.glb", save("land", nature.land(ground, nature.lines(230, (-24, 24), 0.8, 44), nature.lines(230, (-24, 20), 0.8, 44), surface)), (0, 0, 0))
    s.solid("ground", (0, -0.5, 0), (60, 1, 60))

    # --- The tank ---
    (x0, z0), (x1, z1) = TANK
    thing("tank", "tank", (0, 0, 0))
    for name, at, size in (("floor", (-5.0, 0.02, 0), (6.4, 0.08, 4.4)), ("west", (-8.15, 0.75, 0), (0.3, 1.5, 4.6)), ("east", (-1.85, 0.75, 0), (0.3, 1.5, 4.6)),
                           ("back", (-5.0, 0.75, -2.15), (6.6, 1.5, 0.3)), ("front", (-5.0, 0.4, 2.15), (6.6, 0.8, 0.3)), ("front left", (-6.93, 1.1, 2.15), (2.76, 0.8, 0.3))):
        s.solid(f"tank {name}", at, size)
    thing("pillar", "pillar", (-4.4, 0.05, -0.4))
    s.solid("pillar solid", (-4.4, 0.75, -0.4), (0.5, 1.5, 0.5))
    thing("gate", "gate", (-5.8, 0.8, 0.0), 0, 1.0, *body("Kinematic", (0.15, 1.6, 3.98)))
    thing("gate frame", "gate frame", (-5.8, 0, 0))
    s.add("basin water", place((-5.0, 1.36, 0.0)),
          "liquid_volume: Some((size: (6.0, 2.6, 4.0), cell: 0.1, fill_from: (0.0, 0.0, 0.0), fill_to: (0.35, 0.5, 1.0), max_particles: 140000, "
          "color: (0.015, 0.10, 0.11), foam: 0.6))")
    thing("spout", "spout", (-2.6, 1.95, -1.55), 0)
    s.add("basin tap", place((-2.6, 1.93, -1.55)), "liquid_tap: Some((open: false, action: Pour(flow: 60.0, speed: 3.0), radius: 0.1))")
    thing("drain grate", "drain", (-2.42, 0.06, 1.58))
    s.add("drain", place((-2.4, 0.1, 1.6)), "liquid_tap: Some((open: false, action: Drain, radius: 0.35))")
    for i, (x, z, yaw) in enumerate([(-3.4, 1.0, 20), (-2.8, -0.6, 70), (-3.6, -1.3, 0)]):
        inside = s.group(f"float {i + 1}", (x, 0.42, z), yaw)
        s.things[-1][1].extend(body("Dynamic", (0.44, 0.62, 0.44), 9.0))
        inside.mesh(f"float {i + 1} looks", "meshes/barrel.glb", parts["barrel"], (0, -0.31, 0), 0, 0.67)

    # --- What burns ---
    for i, (x, y, z, yaw) in enumerate([(4.4, 0.5, -1.2, 0), (5.5, 0.5, -1.2, 0), (4.95, 1.5, -1.2, 4), (8.2, 0.5, -1.4, 14)]):
        thing(f"crate {i + 1}", ("packing crate", "packing crate 2")[i % 2], (x, y, z), yaw, 1.0, *body("Dynamic", (1, 1, 1), 120.0), burns(0.3, 2.5, 25.0))
    for i in range(9):
        name = f"post {i + 1}"
        parts[name] = save(name, farm.fence_post((0.3, -0.2) if i < 8 else None, seed=i))
        thing(name, name, (1.6 + 0.3 * i, 0.6, 0.6 - 0.2 * i), 0, 1.0, *body("Fixed", (0.2, 1.2, 0.12)), burns(0.3, 2.0, 18.0))
    thing("grass", "straw", (6.6, 0.06, 1.15), 0, 1.0, *body("Fixed", (5.0, 0.12, 3.6)), burns(0.4, 0.8, 7.0, (5.0, 0.6, 3.6)))
    s.add("yard water", place((5.0, 1.96, 0.6)),
          "liquid_volume: Some((size: (9.0, 3.9, 6.6), cell: 0.1, fill_to: (0.0, 0.0, 0.0), max_particles: 60000, walls: false, color: (0.015, 0.10, 0.11), foam: 0.6))")
    s.mesh("hose", "meshes/nozzle.glb", parts["nozzle"], (0.9, 1.3, 2.9), 0, 1.0, "liquid_tap: Some((open: false, action: Pour(flow: 40.0, speed: 8.5), radius: 0.07))")
    s.things[-1][1][0] = place((0.9, 1.3, 2.9), spin(0, 90))
    thing("nozzle stand", "nozzle stand", (0.9, 0.0, 2.9), 40)
    thing("hose coil", "hose", (0.35, 0.0, 3.25), 200)

    # --- The house ---
    (x0, z0), (x1, z1) = HOUSE
    thing("open house", "open house", (0, 0, 0))
    for name, at, size in (("floor", (0, 0.02, -9.0), (9.2, 0.08, 4.4)), ("west", (-4.5, 1.4, -9.0), (0.2, 2.8, 4.4)), ("east", (4.5, 1.4, -9.0), (0.2, 2.8, 4.4)),
                           ("back", (0, 1.4, -11.1), (8.8, 2.8, 0.2)), ("lintel", (0, 2.4, -6.9), (8.8, 0.8, 0.2)),
                           ("roof west", (-1.35, 2.9, -9.0), (6.5, 0.2, 4.4)), ("roof east", (3.95, 2.9, -9.0), (1.3, 0.2, 4.4)),
                           ("roof front", (2.6, 2.9, -7.7), (1.4, 0.2, 1.8)), ("roof back", (2.6, 2.9, -10.6), (1.4, 0.2, 1.2))):
        s.solid(f"house {name}", at, size)
    for name, at, size in (("back", (0, 1.4, -10.25), (0.2, 2.8, 1.5)), ("front", (0, 1.4, -7.75), (0.2, 2.8, 1.5)), ("top", (0, 2.5, -9.0), (0.2, 0.6, 1.0))):
        s.solid(f"divider {name}", at, size)
    thing("hatch", "hatch", (2.6, 3.08, -9.3), 0, 1.0, *body("Kinematic", (1.7, 0.16, 1.7)))
    thing("door", "sliding door", (0.22, 1.1, -9.0), 0, 1.0, *body("Kinematic", (0.2, 2.24, 1.2)))
    for i, (x, y, z, yaw) in enumerate([(-3.0, 0.46, -9.8, 0), (-2.1, 0.46, -9.7, 0), (-2.55, 1.26, -9.75, 6)]):
        s.add(f"house crate {i + 1}", place((x, y, z), spin(yaw), (0.8,) * 3),
              f'mesh3d: Some((mesh_path: Some("meshes/packing crate.glb"), materials: [{", ".join(f"""Some("materials/{m}.soxmaterial")""" for m in parts["packing crate"])}]))',
              *body("Dynamic", (1, 1, 1), 70.0), burns(0.27, 2.0, 40.0))
    thing("stove", "stove", (2.6, 0.06, -8.2), 0, 1.0, *body("Fixed", (0.5, 0.36, 0.5)))
    s.add("steam", place((2.6, 0.7, -8.2)), "gas_emitter: Some((on: false, radius: 0.25, smoke: 0.0, vapour: 8.0, heat: 0.25, speed: 1.5))")
    thing("dresser", "dresser", (1.55, 0.06, -10.98), 0)
    thing("table", "table", (3.55, 0.06, -9.9), 90)
    thing("bench", "bench", (2.9, 0.06, -9.9), 90, 0.9)
    thing("house barrel", "barrel", (-4.0, 0.06, -10.55), 0)
    for i, x in enumerate((-2.2, 2.4)):
        thing(f"house lantern {i + 1}", "lantern", (x, 1.93, -6.95), 0)
        s.lamp(f"house lamp {i + 1}", (x, 1.65, -7.3), WARM, 5.0, 8.0)
    s.add("house air", place((0.0, 3.6, -8.3)), "gas_volume: Some((size: (10.8, 7.2, 6.0), cell: 0.15, thickness: 2.5, soot: (0.09, 0.085, 0.08), fade: 12.0))")

    # --- Around the yard ---
    thing("barrel 1", "barrel", (5.3, 0, -7.1), 30)
    thing("barrel 2", "barrel", (6.0, 0, -7.5), 80)
    thing("crate of apples", "crate", (-5.4, 0, -7.0), 15)
    thing("woodpile", "woodpile", (-6.6, 0, -8.6), 8)
    for i, (kind, x, z, yaw, plaster, shutter) in enumerate([("gable house", -20.0, -27.0, 26, "ochre", "red"), ("balcony house", 17.0, -28.0, -20, "cream", "green"),
                                                             ("gable house", -33.0, -20.0, 52, "rose", "blue"), ("balcony house", -9.0, -46.0, 8, "cream", "red"),
                                                             ("gable house", 32.0, -36.0, -34, "white", "green")]):
        s.mesh(f"house {i + 1}", f"meshes/{kind}.glb", v.painted(parts[kind], plaster, shutter), (x, ground(x, z) - 0.15, z), yaw)
    for name in ("church tower", "church nave"):
        s.mesh(name, f"meshes/{name}.glb", v.painted(parts[name]), (6.0, ground(6.0, -62.0) - 0.1, -62.0), -6)
    for i, (x, z, yaw, size) in enumerate([(-13.5, 4.5, 10, 1.2), (12.5, -6.0, 200, 1.4), (-14.0, -8.0, 90, 0.9), (14.5, 3.0, 40, 1.1)]):
        thing(f"rock {i + 1}", ("boulder", "slab")[i % 2], (x, ground(x, z) + 0.12, z), yaw, size)
    for kind in ("pine", "broadleaf", "grass"):
        shutil.copy(TREES / f"{kind}.glb", CONTENTS / "meshes")
    sway = "wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, flutter: 0.02, gusts: 0.6))"
    for i, (x, z, half_x, half_z, count) in enumerate([(-120, -40, 60, 110, 700), (120, -40, 60, 110, 700), (0, -145, 60, 52, 420)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {count}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.6, max_slope: 60.0, "
              "ground_offset: 0.2, translucency: 0.3, inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, "
              f"impostor: Some((distance: 45.0, resolution: 128)), {sway}))")
    for i, (kind, x, z) in enumerate([("broadleaf", -12.0, -14.5), ("broadleaf", 11.5, -15.5), ("pine", -25.0, -20.0), ("broadleaf", 23.0, -20.5), ("broadleaf", -3.0, -31.0),
                                      ("pine", 26.0, -33.0), ("broadleaf", -27.0, -36.0)]):
        s.add(f"tree {i + 1}", place((x, ground(x, z), z)), f'foliage: Some((mesh_path: "meshes/{kind}.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: 0.9, max_scale: 1.1, translucency: 0.45, inner_shade: 0.5, two_sided: true, {sway}))")
    s.write(CONTENTS / "scenes" / "fluids.soxscene")


if __name__ == "__main__":
    build()
    palette.write(CONTENTS, palette.used_by([CONTENTS / "scenes" / "fluids.soxscene"]), redraw="--scene" not in sys.argv)
