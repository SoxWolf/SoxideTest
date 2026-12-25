#!/usr/bin/env python3
"""Writes the cloister in ruins: walls, vault, tower, garden, geckos,
butterflies.

    python3 tools/make_cloister.py            # everything
    python3 tools/make_cloister.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import castle, cloister as cl, gecko, hall, nature, palette, planting, surfaces, village  # noqa: E402
from demo_kit.scene import Scene, looking, number, place  # noqa: E402
from demo_kit.shapes import turn  # noqa: E402

CONTENTS = HERE.parent / "contents"
PLANTS = HERE.parent.parent / "foliage-demo" / "contents" / "meshes"
GECKOS, HUNTERS, BUTTERFLIES = 40, 9, 5
TOWER = (10.9, 0.0, cl.MIDDLE)
BALL = 0.09  # the radius of what a gecko is to the engine


def ground(x, z):
    away = np.hypot(np.maximum(np.abs(x) - 14, 0), np.maximum(np.maximum(z - 9, -z - 9), 0))
    hills = 30 * surfaces.smooth(away, 14, 150) + 4 * nature.bumps(x, z, 60, 5) * surfaces.smooth(away, 8, 50)
    return hills + 0.07 * nature.bumps(x, z, 7, 7) * surfaces.smooth(away, 0, 4) - 0.004


def worn(x, z):
    """1 where people walk, 0 where grass grows."""
    path = np.exp(-((z - 2.2) / 1.5) ** 2) * (np.abs(x) < 13) + np.exp(-((x + 1.0 + 0.6 * np.sin(z * 0.5)) / 1.1) ** 2) * (z > 1)
    return path + 0.35 * nature.bumps(x, z, 3.1, 4)


@nature.surfaces_by(["earth", "meadow", "hills"])
def surface(x, y, z):
    far = np.hypot(x, z) > 55
    return np.where(far, 2, np.where(worn(x, z) > 0.42, 0, 1))


def build():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    fixed = "rigid_body: Some((kind: Fixed, mass: 0.0))"
    as_drawn = "collider: Some((shape: Mesh(convex: false), restitution: 0.1, friction: 0.7))"

    # --- Light ---
    eye, aim = (4.6, 2.0, 6.6), (-0.6, 2.65, -1.2)
    s.add("camera", place(eye, looking(eye, aim)),
          "camera3d: Some((active: true, fov_y_radians: 0.9, z_near: 0.05, z_far: 900.0, clear_color: (0.4, 0.6, 0.8, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (-0.4, -1.0, -0.35), color: (1.0, 0.93, 0.82), intensity: 3.2, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 15.7, day_length_minutes: 0.0, latitude_deg: 42.0, north_deg: 0.0, clouds: (coverage: 0.30)))")

    # --- The place ---
    land = nature.land(ground, nature.lines(170, (-18, 18), 0.45, 34), nature.lines(170, (-12, 14), 0.45, 34), surface)
    s.mesh("land", "meshes/land.glb", save("land", land), (0, 0, 0), 0, 1, fixed, as_drawn)
    s.mesh("cloister", "meshes/cloister.glb", save("cloister", cl.walls()), (0, 0, 0), 0, 1, fixed, as_drawn)
    s.mesh("rubble", "meshes/rubble.glb", save("rubble", cl.rubble()), (0, 0, 0), 0, 1, fixed, as_drawn)
    s.mesh("dressed stones", "meshes/dressed stones.glb", save("dressed stones", cl.dressing()))
    s.mesh("tower", "meshes/tower.glb", save("tower", castle.tower(1.7, 7.4, False, (20, -45))), TOWER, 0, 1, fixed, as_drawn)
    front, up, out = cl.THICK / 2, (0, 1, 0), (0, 0, 1)
    spots = [((cl.LEFT + cl.BAY * i, 0.0, front), up, (1, 0, 0), out, high, wide) for i, high, wide in ((0, 5.0, 0.9), (1, 2.6, 0.45), (3, 4.2, 0.55), (5, 3.0, 0.5))]
    for a, high in ((25, 6.0), (-20, 3.6), (70, 4.6)):
        way = turn(a)
        spots.append((np.add(TOWER, way @ [0, 0, 1.75]), up, way @ [1, 0, 0], way @ [0, 0, 1], high, 0.55))
    s.mesh("ivy", "meshes/ivy.glb", save("ivy", cl.ivy(spots)))
    whole, broken = save("column", hall.column(3.4, 0.25)), save("column stump", stump())
    for i, (x, z, name) in enumerate([(-6.6, 4.4, "column"), (-3.4, 4.9, "column stump"), (8.4, 3.9, "column stump")]):
        s.mesh(f"column {i + 1}", f"meshes/{name}.glb", whole if name == "column" else broken, (x, 0, z), 12 * i, 1, fixed, as_drawn)
    drum = save("drum", fallen())
    s.mesh("fallen column", "meshes/drum.glb", drum, (-4.6, 0.24, 3.2), 24, 1, fixed, as_drawn)

    # --- The beam from the terrace to the tower; the script swings it ---
    inside = s.group("beam", (cl.END - 0.12, cl.DECK + 0.14, cl.MIDDLE))
    s.things[-1][1].append("rigid_body: Some((kind: Kinematic, mass: 0.0))")
    long = TOWER[0] - 1.66 - cl.END + 0.12
    inside.mesh("beam wood", "meshes/beam.glb", save("beam", cl.beam(long)))
    inside.add("beam solid", place((long / 2, 0, 0)), f"collider: Some((shape: Cuboid(half_extents: ({number(long / 2)}, 0.13, 0.17)), restitution: 0.1, friction: 0.7))")

    # --- Lanterns under the vault ---
    lantern = save("lantern", hanging())
    for i, bay in enumerate((0, 2)):
        x = cl.LEFT + (bay + 0.5) * cl.BAY
        s.mesh(f"lantern {i + 1}", "meshes/lantern.glb", lantern, (x, cl.SPRING + cl.R, cl.MIDDLE))
        s.lamp(f"lantern light {i + 1}", (x, cl.SPRING + cl.R - 1.5, cl.MIDDLE), (1.0, 0.62, 0.30), 5.0, 7.0, True)

    # --- Where one climbs and flies ---
    s.add("ruin", place((1.2, 4.6, -1.0)), "nav_volume: Some((half_extents: (13.0, 5.0, 7.0), voxel: 0.15, medium: Air))")

    # --- Geckos and butterflies ---
    rng = np.random.default_rng(5)
    kinds = {"day gecko": (("gecko green", "gecko red", "gecko pale"), "spots"), "tokay": (("gecko slate", "gecko orange", "gecko pale"), "spots"),
             "banded gecko": (("gecko sand", "gecko brown", "gecko pale"), "bands")}
    rigs = {name: gecko.gecko(colors, pattern, 3 + i) for i, (name, (colors, pattern)) in enumerate(kinds.items())}
    rigs["butterfly"] = gecko.butterfly()
    for name, rig in rigs.items():
        rig.write(CONTENTS / "meshes" / f"{name}.glb")
    gecko.graph(CONTENTS / "animations" / "gecko.soxanimgraph")

    def mover(mode, speed, push, turning):
        return (f'character_mover: Some((mode: "{mode}", settings: (max_speed: {number(speed)}, acceleration: {number(push)}, deceleration: {number(push)}, '
                f"capsule_half_height: 0.0, capsule_radius: {number(BALL)}, turn_rate_deg: {number(turning)})))")

    for i in range(GECKOS):
        name, kind = f"gecko {i + 1}", list(kinds)[i % 3]
        if i % 2:
            at = (rng.uniform(cl.LEFT + 0.6, cl.END - 0.5), rng.uniform(2.0, 2.9), cl.BACK + front + BALL + 0.01)
        else:
            at = (rng.uniform(-8, 4.5), BALL + 0.03, rng.uniform(-3.3, 3.2))
        body = s.group(name, at, rng.uniform(0, 360))
        script = '(path: "logic/hunter.rhai")' if i < HUNTERS else '(path: "logic/wanderer.rhai")'
        s.things[-1][1].extend([
            mover("climbing", rng.uniform(0.9, 1.4), 7.0, 540), "nav_agent_3d: Some((moves: Climb, arrive_radius: 0.25))",
            "avoidance: Some((radius: 0.17, neighbor_dist: 1.2, time_horizon: 0.7))", f"scripts: Some([{script}])"])
        # The meshes look along +Z, what moves along -Z.
        body.mesh(f"{name} body", f"meshes/{kind}.glb", rigs[kind].materials(), (0, -BALL - 0.002, 0), 180, rng.uniform(0.85, 1.12),
                  'animation_graph: Some((graph: "animations/gecko.soxanimgraph"))')
    for i in range(BUTTERFLIES):
        name = f"butterfly {i + 1}"
        body = s.group(name, (rng.uniform(-7, 4), rng.uniform(1.5, 4), rng.uniform(0.8, 2.5)))
        s.things[-1][1].extend([
            mover("flying", 1.5, 5.0, 300), "nav_agent_3d: Some((turn_radius: 0.4, arrive_radius: 0.3))",
            "avoidance: Some((radius: 0.12, neighbor_dist: 1.5, time_horizon: 1.0))", 'scripts: Some([(path: "logic/butterfly.rhai")])'])
        body.mesh(f"{name} body", "meshes/butterfly.glb", rigs["butterfly"].materials(), (0, 0, 0), 180, 1.0,
                  f'animation_player: Some((clip: "flutter", time: {number(rng.uniform(0, 0.16))}))')

    # --- Plants ---
    for kind in ("pine", "broadleaf", "grass", "flowers", "bush"):
        shutil.copy(PLANTS / f"{kind}.glb", CONTENTS / "meshes")
    built = lambda x, z: ((x > cl.LEFT - 0.9) & (x < cl.RIGHT + 0.2) & (z < 0.45) & (z > cl.BACK - 0.45)) | (np.hypot(x - TOWER[0], z - TOWER[2]) < 2.2)
    open_ = lambda x, z: ~built(x, z) * np.clip((0.55 - worn(x, z)) * 3, 0, 1)
    planting.layer(s, "grass", "grass", 26, lambda x, z: open_(x, z) * (np.hypot(x, z) < 30), 32, 3, 1, "altitude: Some((-1.0, 0.6))")
    islands = planting.patches(9, 4.0, 0.25)
    planting.layer(s, "flowers", "flowers", 5, lambda x, z: open_(x, z) * islands(x, z) * (np.hypot(x, z) < 22), 32, 4, 1, "altitude: Some((-1.0, 0.6))")
    clumps = planting.patches(12, 6.0, 0.3)
    planting.layer(s, "bushes", "bush", 0.35, lambda x, z: clumps(x, z) * (np.hypot(x, z + 1) > 13) * (z < 7) * (np.hypot(x, z) < 34), 48, 6)
    sway = "wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, flutter: 0.02, gusts: 0.6))"
    for i, (x, z, half_x, half_z, count) in enumerate([(-78, 0, 52, 90, 620), (82, 0, 52, 90, 620), (0, -74, 40, 48, 480)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {count}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.7, max_slope: 60.0, "
              "ground_offset: 0.2, translucency: 0.3, inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, "
              f"impostor: Some((distance: 45.0, resolution: 128)), {sway}))")
    for i, (x, z, size) in enumerate([(-15.5, -7.0, 1.1), (3.5, -12.5, 1.3), (17.0, -9.0, 1.2)]):
        s.add(f"tree {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/broadleaf.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: {size - 0.1:.1f}, max_scale: {size:.1f}, translucency: 0.4, inner_shade: 0.5, two_sided: true, {sway}))")
    s.write(CONTENTS / "scenes" / "cloister.soxscene")


def stump():
    m = village.mesh(141)
    m.box("stone", (0, 0.10, 0), (0.70, 0.22, 0.70), bevel=0.03)
    m.lathe("stone", [(0.35, 0.21), (0.355, 0.27), (0.31, 0.33), (0.26, 0.42), (0.25, 0.5), (0.245, 1.12), (0.20, 1.2), (0.0, 1.13)], sides=28, crease=40)
    return m


def fallen():
    """Two drums of a column that lie one behind the other."""
    m, flat = village.mesh(142), turn(90, "z")
    for x, long in ((-0.72, 1.1), (0.62, 1.3)):
        m.lathe("stone", [(0.0, -long / 2), (0.225, -long / 2), (0.25, -long / 2 + 0.03), (0.25, long / 2 - 0.03), (0.225, long / 2), (0.0, long / 2)], (x, 0, 0.04 * np.sign(x)), 28, flat, 30)
    return m


def hanging(chain=1.05):
    m = village.mesh(143)
    m.tube("iron", [(0, 0, 0), (0, -chain, 0)], 0.008, 6)
    m.put(village.lantern(0.5), (0, -chain, 0))
    return m


if __name__ == "__main__":
    build()
    needed = palette.used_by([CONTENTS / "scenes" / "cloister.soxscene"])
    palette.write(CONTENTS, needed, redraw="--scene" not in sys.argv)
