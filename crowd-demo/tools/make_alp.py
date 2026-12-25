#!/usr/bin/env python3
"""Writes the alp: a village between two meadows, three lanes with a gate
each, and the flock.

    python3 tools/make_alp.py            # everything
    python3 tools/make_alp.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import farm, nature, palette, pasture, planting, sheep, surfaces, village as v  # noqa: E402
from demo_kit.scene import Scene, looking, number, place  # noqa: E402
from demo_kit.shapes import turn  # noqa: E402

CONTENTS = HERE.parent / "contents"
PLANTS = HERE.parent.parent / "foliage-demo" / "contents" / "meshes"
FLOCK = 300
MEADOW = 55.0      # how far from the middle of the village a meadow's middle is
END = 25.4         # where the lanes begin
STREET = 3.2       # half the width of the main street
LANE = (14.7, 18.1)  # from the garden wall to the fronts, on both sides
EDGE = (92, 46)    # half the ground one can walk on
BALL = 0.30        # what a sheep is to the engine: a capsule of this radius


def ground(x, z):
    """Level in the village, soft meadows, then the sides of the valley."""
    out = np.maximum(np.abs(x) - 30, np.abs(z) - 27)
    meadows = 0.55 * nature.bumps(x, z, 34, 3) * surfaces.smooth(out, 0, 14)
    away = np.hypot(np.maximum(np.abs(x) - 78, 0), np.maximum(np.abs(z) - 33, 0))
    side = 0.35 + 0.65 * surfaces.smooth(np.abs(z), 30, 120)
    hills = (95 * side + 16 * nature.bumps(x, z, 110, 5)) * surfaces.smooth(away, 0, 230) + 6 * nature.bumps(x, z, 45, 6) * surfaces.smooth(away, 8, 70)
    return meadows + hills - 0.05


def trodden(x, z):
    """1 on the way of the flock, 0 where grass grows."""
    path = 0.0
    for gate in (0.0, -16.4, 16.4):
        t = np.clip((np.abs(x) - END) / (MEADOW - 14 - END), 0, 1)
        middle = gate * (1 - t * t * (3 - 2 * t)) + 1.2 * np.sin(x * 0.16 + gate) * t
        path = np.maximum(path, np.exp(-((z - middle) / (1.5 + 1.2 * (1 - t))) ** 2) * (np.abs(x) < MEADOW - 9))
    lanes = (np.abs(x) < END + 1) & (np.abs(np.abs(z) - 16.4) < 2.4)
    return np.maximum(path, lanes) + 0.30 * nature.bumps(x, z, 3.3, 4)


def in_garden(x, z):
    return (np.abs(x) < END) & (np.abs(z) > 9.5) & (np.abs(z) < LANE[0] - 0.2) & ~((np.abs(x) < 9.2) & (z < 0))


@nature.surfaces_by(["earth", "meadow", "hills"])
def surface(x, y, z):
    far = (np.abs(x) > EDGE[0] + 6) | (np.abs(z) > EDGE[1] + 8)
    return np.where(far, 2, np.where((trodden(x, z) > 0.45) & ~in_garden(x, z), 0, 1))


def paving():
    """The street and the square."""
    m = v.mesh(4)
    for x0, z0, x1, z1 in ((-END - 1.2, -STREET - 0.3, END + 1.2, STREET + 0.3), (-9.6, -LANE[0] - 0.2, 9.6, -STREET - 0.3), (-1.9, STREET + 0.3, 1.9, LANE[0] + 0.2)):
        xs, zs = np.linspace(x0, x1, 12), np.linspace(z0, z1, 6)
        m.grid("cobbles", np.array([[(x, 0.0, z) for x in xs] for z in zs[::-1]]), [[(x, z) for x in xs] for z in zs[::-1]])
    return m


def build():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        # In the morning nobody has a light on.
        return [m.replace("window lit", "window dark") for m in mesh.materials()]

    fixed = "rigid_body: Some((kind: Fixed, mass: 0.0))"
    as_drawn = "collider: Some((shape: Mesh(convex: false), restitution: 0.1, friction: 0.7))"

    # --- Light ---
    eye, aim = (-46.0, 14.0, 20.0), (-16.0, 0.0, -1.5)
    s.add("camera", place(eye, looking(eye, aim)),
          "camera3d: Some((active: true, fov_y_radians: 0.85, z_near: 0.1, z_far: 1500.0, clear_color: (0.45, 0.6, 0.8, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (0.55, -0.75, -0.45), color: (1.0, 0.94, 0.84), intensity: 3.2, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 9.3, day_length_minutes: 0.0, latitude_deg: 46.0, north_deg: 40.0, clouds: (coverage: 0.35)))")

    # --- Ground: what one walks on, and the valley around it ---
    xs = np.arange(-EDGE[0], EDGE[0] + 0.1, 0.8)
    zs = np.arange(-EDGE[1], EDGE[1] + 0.1, 0.8)
    s.mesh("meadows", "meshes/meadows.glb", save("meadows", nature.land(ground, xs, zs, surface)), (0, 0, 0), 0, 1, fixed, as_drawn)
    s.mesh("valley", "meshes/valley.glb", save("valley", around(xs, zs)))
    s.mesh("paving", "meshes/paving.glb", save("paving", paving()))

    # --- Houses along the street and the outer sides of the lanes ---
    kinds = {
        "gable house": (7.0, 7.0, 7.0, v.house(7.0, 7.0, 2, 3.0, seed=1)),
        "balcony house": (8.2, 7.0, 7.0, v.house(8.2, 7.0, 2, 3.1, seed=4, braces=False, balcony=True)),
        "tall house": (6.2, 6.6, 9.6, v.house(6.2, 6.6, 3, 2.9, seed=9)),
    }
    names = {kind: save(kind, mesh) for kind, (*_, mesh) in kinds.items()}
    front, lane = STREET + 0.2, LANE[1]
    houses = [("gable house", -21.4, -front, "cream", "green"), ("balcony house", -13.3, -front, "rose", "blue"),
              ("balcony house", 13.4, -front, "ochre", "green"), ("tall house", 21.7, -front, "white", "red"),
              ("tall house", -21.8, front, "ochre", "blue"), ("balcony house", -14.1, front, "white", "red"), ("gable house", -6.0, front, "cream", "green"),
              ("tall house", 5.6, front, "rose", "blue"), ("gable house", 12.7, front, "ochre", "red"), ("balcony house", 20.8, front, "cream", "green"),
              ("balcony house", -17.0, -lane, "white", "blue"), ("tall house", -5.0, -lane, "ochre", "green"), ("gable house", 15.0, -lane, "rose", "red"),
              ("gable house", -19.0, lane, "ochre", "blue"), ("tall house", 9.0, lane, "white", "green"), ("balcony house", 19.5, lane, "rose", "red")]
    for i, (kind, x, z, plaster, shutter) in enumerate(houses):
        wide, deep, tall, _ = kinds[kind]
        yaw = 0 if z < 0 else 180
        s.mesh(f"house {i + 1}", f"meshes/{kind}.glb", v.painted(names[kind], plaster, shutter), (x, 0, z), yaw)
        s.solid(f"house {i + 1} walls", np.array([x, tall / 2, z]) + turn(yaw) @ [0, 0, -deep / 2], (wide, tall, deep), yaw)
    tower, nave = v.church()
    s.mesh("church tower", "meshes/church tower.glb", v.painted(save("church tower", tower)), (5.0, 0, -24.5), 0)
    s.mesh("church nave", "meshes/church nave.glb", v.painted(save("church nave", nave)), (5.0, 0, -24.5), 0)
    s.solid("church walls", (5.0, 5.0, -32.0), (9.0, 10.0, 15.5))

    # --- Walls of loose stones ---
    pieces = [save(f"dry wall {i + 1}", pasture.dry_wall(4.0, seed=60 + i)) for i in range(3)]
    count = 0

    def wall(name, a, b):
        nonlocal count
        a, b = np.asarray(a, float), np.asarray(b, float)
        way, long = b - a, np.hypot(*(b - a))
        yaw, n = np.degrees(np.arctan2(-way[1], way[0])), max(1, int(round(long / 4.0)))
        for i in range(n):
            x, z = a + way * (i + 0.5) / n
            piece = (count * 5 + i) % 3
            low = min(ground(np.array(x + d * way[0] / n), np.array(z + d * way[1] / n)) for d in (-0.5, 0.0, 0.5))
            s.add(f"{name} {i + 1}", place((x, max(low, -0.05) if abs(x) < 30 and abs(z) < 27 else low, z), spin_y(yaw + 180 * ((count + i) % 2)), (long / n / 4.0, 1, 1)),
                  f'mesh3d: Some((mesh_path: Some("meshes/dry wall {piece + 1}.glb"), materials: ['
                  + ", ".join(f'Some("materials/{m}.soxmaterial")' for m in pieces[piece]) + "]))")
        middle = (a + b) / 2
        s.solid(f"{name} stones", (middle[0], 0.6, middle[1]), (long, 1.9, 0.55), yaw)
        count += 1
    back, garden = 10.1, LANE[0]
    for side, name in ((-1, "north"), (1, "south")):
        inner = 9.3 if side < 0 else 2.6
        for end, where in ((-1, "west"), (1, "east")):
            wall(f"{name} garden {where}", (end * (END - 0.3), side * garden), (end * inner, side * garden))
            wall(f"{name} garden {where} side", (end * (END - 0.5), side * back), (end * (END - 0.5), side * garden))
            wall(f"{name} garden {where} back", (end * inner, side * back), (end * inner, side * garden))
        wall(f"{name} lane", (-END, side * (lane + 0.3)), (END, side * (lane + 0.3)))
        # Nobody goes around the village.
        wall(f"{name} boundary", (-1.0, side * 26.0), (-1.0, side * EDGE[1]))

    # --- Gates at the western ends; the script swings the leaves ---
    pillar = save("pillar", farm.pillar(0.5, 1.45))
    for name, middle, half, room in (("main gate", 0.0, 1.75, STREET + 0.4), ("north gate", -16.4, 1.35, 1.75), ("south gate", 16.4, 1.35, 1.75)):
        leaf = f"leaf {name.split()[0] if half > 1.5 else 'lane'}"
        looks = save(leaf, pasture.field_gate(half - 0.06))
        for side, hand in ((-1, "left"), (1, "right")):
            hinge = np.array([-END, 0.0, middle + side * half])
            s.mesh(f"{name} {hand} pillar", "meshes/pillar.glb", pillar, hinge + [0, 0, side * 0.27])
            s.solid(f"{name} {hand} pillar stone", hinge + [0, 0.7, side * 0.27], (0.5, 1.6, 0.5))
            if room - half > 0.7:
                wall(f"{name} {hand} wall", (-END, middle + side * (half + 0.5)), (-END, middle + side * room))
            # Shut, the leaf lies across the lane; open, along it, inside.
            inside = s.group(f"{name} {hand}", hinge, 0.0)
            inside.mesh(f"{name} {hand} boards", f"meshes/{leaf}.glb", looks)
            long = half - 0.04
            inside.add(f"{name} {hand} bar", place((long / 2, 0.65, 0)), "rigid_body: Some((kind: Kinematic, mass: 0.0))",
                       f"collider: Some((shape: Cuboid(half_extents: ({number(long / 2)}, 0.6, 0.05)), restitution: 0.1, friction: 0.7))",
                       f"nav_obstacle: Some((shape: Box(half_extents: ({number(long / 2)}, 0.6, 0.05), yaw: 0.0)))")

    # --- Things in the square, the gardens and the meadows ---
    spot = np.array([0.0, 0.0, -7.6])
    s.mesh("fountain", "meshes/fountain.glb", save("fountain", v.fountain()), spot, 0)
    s.solid("fountain stone", spot + [0, 0.4, 0], (2.5, 0.8, 1.15))
    s.add("fountain water", place(spot + [0, 0.5, 0]),
          "water_surface: Some((size: (2.24, 0.88), height: 0.0, depth: 0.4, wave_height: 0.004, wave_length: 0.5, "
          "ripples: 0.5, clarity: 1.2, color: (0.02, 0.05, 0.05), foam: 0.0))")
    cask, seat, post = save("barrel", v.barrel(1)), save("bench", v.bench()), save("lamp post", v.lamp_post()[0])
    for i, (x, z, yaw) in enumerate([(-8.9, -4.2, 10), (-8.8, -5.1, 70), (8.8, -12.9, 25), (24.6, 2.8, 140)]):
        s.mesh(f"barrel {i + 1}", "meshes/barrel.glb", cask, (x, 0, z), yaw)
        s.solid(f"barrel {i + 1} wood", (x, 0.45, z), (0.6, 0.9, 0.6))
    for i, (x, z, yaw) in enumerate([(-9.0, -8.4, 90), (9.0, -8.0, -90)]):
        s.mesh(f"bench {i + 1}", "meshes/bench.glb", seat, (x, 0, z), yaw)
        s.solid(f"bench {i + 1} wood", (x, 0.4, z), (0.5, 0.8, 1.7))
    for i, (x, z, yaw) in enumerate([(-9.0, -13.2, 0), (9.0, -4.0, 180)]):
        s.mesh(f"lamp post {i + 1}", "meshes/lamp post.glb", post, (x, 0, z), yaw)
        s.solid(f"lamp post {i + 1} iron", (x, 1.5, z), (0.3, 3.0, 0.3))
    s.mesh("woodpile", "meshes/woodpile.glb", save("woodpile", v.woodpile()), (17.4, 0, -10.9), 0)
    rack = save("hay rack", pasture.hay_rack())
    for i, (x, z, yaw) in enumerate(RACKS):
        y = float(ground(np.array(x), np.array(z)))
        s.mesh(f"hay rack {i + 1}", "meshes/hay rack.glb", rack, (x, y, z), yaw)
        s.solid(f"hay rack {i + 1} wood", (x, y + 0.6, z), (2.7, 1.6, 0.9), yaw)

    # --- The flock ---
    rng = np.random.default_rng(7)
    coats = [("fleece", "sheep dark"), ("fleece", "sheep pale"), ("fleece old", "sheep dark"), ("fleece brown", "sheep dark")]
    looks = {}
    for i, coat in enumerate(coats):
        rig = sheep.sheep(coat, 11 + i, 0.021)
        rig.write(CONTENTS / "meshes" / f"sheep {i + 1}.glb")
        looks[i] = rig.materials()
    sheep.graph(CONTENTS / "animations" / "sheep.soxanimgraph")
    spots = []
    while len(spots) < FLOCK:
        x, z = rng.uniform(-MEADOW - 19, -MEADOW + 17), rng.uniform(-19, 19)
        free = all(np.hypot(x - a, z - b) > 1.25 for a, b in spots) and all(np.hypot(x - a, z - b) > 2.6 for a, b in [r[:2] for r in RACKS] + TREES)
        if free and np.hypot((x + MEADOW) / 1.05, z) < 18.5:
            spots.append((x, z))
    for i, (x, z) in enumerate(spots):
        name, kind = f"sheep {i + 1}", int(rng.choice(4, p=(0.45, 0.28, 0.17, 0.10)))
        size = rng.uniform(0.88, 1.10)
        y = float(ground(np.array(x), np.array(z)))
        body = s.group(name, (x, y + BALL + 0.10 + 0.05, z), rng.uniform(0, 360))
        s.things[-1][1].extend([
            f"character_mover: Some((settings: (max_speed: {number(rng.uniform(2.3, 3.0))}, acceleration: 5.0, deceleration: 6.0, "
            f"capsule_half_height: 0.1, capsule_radius: {number(BALL)}, turn_rate_deg: 260.0)))",
            "nav_agent: Some((lookahead: 1.2, slowdown_radius: 1.5, stop_radius: 0.5))",
            "avoidance: Some((radius: 0.42, neighbor_dist: 2.5, time_horizon: 0.8))"])
        # The meshes look along +Z, what moves along -Z.
        body.mesh(f"{name} body", f"meshes/sheep {kind + 1}.glb", looks[kind], (0, -BALL - 0.10, 0), 180, size,
                  'animation_graph: Some((graph: "animations/sheep.soxanimgraph"))')

    # --- Plants ---
    for kind in ("pine", "broadleaf", "grass", "flowers", "bush"):
        shutil.copy(PLANTS / f"{kind}.glb", CONTENTS / "meshes")
    built = lambda x, z: (np.abs(x) < END + 0.6) & (np.abs(z) < 27)
    # Plants grow on anything solid, a hay rack too.
    racks = lambda x, z: np.any([np.hypot(x - a, z - b) < 1.7 for a, b, _ in RACKS], 0)
    open_ = lambda x, z: (~built(x, z) | in_garden(x, z)) * ~racks(x, z) * np.clip((0.55 - trodden(x, z)) * 3, 0, 1)
    planting.layer(s, "grass", "grass", 16, lambda x, z: open_(x, z) * (np.abs(x) < 84) * (np.abs(z) < 42), 96, 3, 1,
                   "altitude: Some((-2.0, 2.5))", "interaction: Some((bend: 1.0, crush: 0.4))")
    islands = planting.patches(9, 5.0, 0.22)
    planting.layer(s, "flowers", "flowers", 3.0, lambda x, z: open_(x, z) * islands(x, z) * (np.abs(x) < 80) * (np.abs(z) < 40), 96, 4, 1, "altitude: Some((-2.0, 2.5))")
    clumps = planting.patches(12, 5.0, 0.35)
    planting.layer(s, "bushes", "bush", 0.5, lambda x, z: clumps(x, z) * in_garden(x, z), 32, 6)
    sway = "wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, flutter: 0.02, gusts: 0.6))"
    woods = [(0, -118, 190, 62, 1900), (0, 122, 190, 64, 1700), (-165, 0, 58, 50, 460), (165, 0, 58, 50, 460)]
    for i, (x, z, half_x, half_z, many) in enumerate(woods):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {many}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.7, max_slope: 60.0, "
              "ground_offset: 0.2, translucency: 0.3, inner_shade: 0.5, two_sided: true, shadow_distance: 70.0, "
              f"impostor: Some((distance: 50.0, resolution: 128)), {sway}))")
    for i, (x, z) in enumerate(TREES + GARDEN_TREES):
        y = float(ground(np.array(x), np.array(z)))
        s.add(f"tree {i + 1}", place((x, y, z)), f'foliage: Some((mesh_path: "meshes/broadleaf.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: 0.9, max_scale: 1.2, translucency: 0.4, inner_shade: 0.5, two_sided: true, {sway}))")
        s.solid(f"tree {i + 1} trunk", (x, y + 1.0, z), (0.5, 2.6, 0.5))
    s.write(CONTENTS / "scenes" / "alp.soxscene")


RACKS = [(-61.0, 7.0, 25), (-49.0, -9.0, 100), (60.0, -6.0, 70), (48.0, 8.5, -20)]
TREES = [(-70.0, -13.0), (-45.0, -15.5), (-63.0, 17.5), (45.0, -13.0), (66.0, 12.0), (57.0, -17.0), (-36.0, -24.0), (35.0, 25.0)]
GARDEN_TREES = [(-20.5, -12.4), (22.0, -12.5), (-9.0, 12.6), (16.0, 12.5)]


def around(xs, zs):
    """The valley without the piece in its middle, which has a mesh of its own."""
    far = lambda line, reach: np.concatenate([line[0] - (reach - line[-1]) * (np.arange(1, 46) / 45)[::-1] ** 2, line[::4], line[-1] + (reach - line[-1]) * (np.arange(1, 46) / 45) ** 2])
    m = nature.land(ground, far(xs, 420), far(zs, 380), surface)
    for part in m.parts.values():
        points, faces = np.concatenate(part.points), np.concatenate(part.faces)
        middle = points[faces].mean(1)
        inside = (np.abs(middle[:, 0]) < EDGE[0]) & (np.abs(middle[:, 2]) < EDGE[1])
        part.faces = [faces[~inside]]
        part.points, part.normals, part.uvs = [points], [np.concatenate(part.normals)], [np.concatenate(part.uvs)]
    m.parts = {name: part for name, part in m.parts.items() if len(part.faces[0])}
    return m


def spin_y(yaw):
    a = np.radians(yaw) / 2
    return (0.0, np.sin(a), 0.0, np.cos(a))


if __name__ == "__main__":
    build()
    needed = palette.used_by([CONTENTS / "scenes" / "alp.soxscene"])
    palette.write(CONTENTS, needed, redraw="--scene" not in sys.argv)
