"""A village square to put things in: ground, houses, a church down the street,
lamps, and a valley with woods around. Several demos stand in it.

Every function adds to a `Scene`. `save(name, mesh)` writes a mesh file and
gives back its materials. The square is level at y = 0, 27 m wide, and open to
a camera that looks along -Z.
"""
import numpy as np

from . import surfaces, village as v
from .scene import number, place, spin
from .shapes import turn

WARM = (1.0, 0.62, 0.30)
SQUARE = (13.5, -9.5, 14.0)  # half its width, back edge, front edge
STREET = (-1.9, 3.5, -40.0)  # left edge, right edge, end
FIXED = "rigid_body: Some((kind: Fixed, mass: 0.0))"


def ground_height(x, z):
    """Level around the square, a valley with wooded sides further out."""
    far = np.hypot(x, z + 6)
    rise = surfaces.smooth(far, 34, 170)
    side = 0.55 + 0.45 * np.clip(np.abs(x) / 60, 0, 1)
    bumps = 7 * np.sin(x * 0.041 + 1) * np.cos(z * 0.037) + 4 * np.sin(x * 0.09 + z * 0.06) + 2 * np.sin(z * 0.17 - x * 0.05)
    small = 0.05 * np.sin(x * 0.9) * np.cos(z * 0.8 + 1)
    return -0.08 + small * surfaces.smooth(far, 16, 30) + rise * (62 * side + bumps * 1.6)


def land():
    """The square, the street behind it and the valley."""
    m = v.mesh(2)
    half, back, front = SQUARE
    left, right, end = STREET
    flat = [(-half, back, half, front), (left, end, right, back)]
    for x0, z0, x1, z1 in flat:
        xs, zs = np.linspace(x0, x1, 14), np.linspace(z0, z1, 14)
        points = np.array([[(x, 0.0, z) for x in xs] for z in zs[::-1]])
        m.grid("cobbles", points, [[(x, z) for x in xs] for z in zs[::-1]])
    rng = np.random.default_rng(5)
    edges = [((-half, back), (-half, front)), ((half, front), (half, back)), ((-half, front), (half, front)),
             ((left, back), (-half, back)), ((half, back), (right, back)), ((left, end), (left, back)), ((right, back), (right, end))]
    for a, b in edges:
        a, b = np.array([a[0], 0, a[1]]), np.array([b[0], 0, b[1]])
        count = int(np.linalg.norm(b - a) / 0.9)
        for i in range(count):
            p, q = a + (b - a) * i / count, a + (b - a) * (i + 0.985) / count
            sink = rng.uniform(-0.012, 0.012)
            m.beam("stone", p + [0, sink, 0], q + [0, sink, 0], 0.26, 0.17, bevel=0.022)
    return m


def valley():
    m = v.mesh(3)
    line = np.sinh(np.linspace(-3.6, 3.6, 150)) / np.sinh(3.6) * 260
    points = np.array([[(x, 0, z - 6) for x in line] for z in line[::-1]])
    points[..., 1] = ground_height(points[..., 0], points[..., 2])
    near = np.hypot(points[..., 0], points[..., 2] + 6) < 40
    uvs = points[..., [0, 2]]
    m.grid("earth", points, uvs)
    part = m.parts["earth"]
    faces = part.faces[0]
    close = near.reshape(-1)[faces].any(1)
    part.faces[0] = faces[close]
    m.add("hills", part.points[0], part.normals[0], uvs.reshape(-1, 2), faces[~close])
    return m


def ground(s, save):
    as_drawn = "collider: Some((shape: Mesh(convex: false), restitution: 0.05, friction: 0.7))"
    s.mesh("square", "meshes/square.glb", save("square", land()), (0, 0, 0), 0, 1, FIXED, as_drawn)
    s.mesh("valley", "meshes/valley.glb", save("valley", valley()), (0, 0, 0), 0, 1, FIXED, as_drawn)


def houses(s, save):
    """Three kinds: gable house, wide house with a balcony, narrow house."""
    kinds = {
        "gable house": (7.0, 7.0, v.house(7.0, 7.0, 2, 3.0, seed=1)),
        "balcony house": (8.2, 7.0, v.house(8.2, 7.0, 2, 3.1, seed=4, braces=False, balcony=True)),
        "tall house": (6.2, 6.6, v.house(6.2, 6.6, 3, 2.9, seed=9)),
    }
    names = {kind: save(kind, mesh) for kind, (_, _, mesh) in kinds.items()}
    rows = [("balcony house", -5.9, -9.9, 4, "cream", "green"), ("gable house", 7.8, -10.4, -5, "ochre", "blue"),
              ("tall house", -13.9, -1.0, 88, "rose", "blue"), ("gable house", -14.2, 7.6, 93, "white", "red"),
              ("tall house", 14.0, 3.2, -90, "white", "green"), ("balcony house", 14.3, 12.0, -88, "rose", "green"),
              ("balcony house", -5.0, 14.8, 180, "ochre", "red"), ("gable house", 5.5, 14.9, 178, "cream", "blue"),
              ("tall house", -2.3, -21.5, 90, "ochre", "red"), ("gable house", 3.9, -21.9, -92, "cream", "green"),
              ("gable house", -2.5, -30.2, 90, "white", "blue"), ("tall house", 4.0, -30.6, -90, "rose", "red")]
    for i, (kind, x, z, yaw, plaster, shutter) in enumerate(rows):
        wide, deep, _ = kinds[kind]
        s.mesh(f"house {i + 1}", f"meshes/{kind}.glb", v.painted(names[kind], plaster, shutter),
               (x, 0, z), yaw)
        tall = {"tall house": 9.6}.get(kind, 7.0)
        middle = np.array([x, tall / 2, z]) + turn(yaw) @ [0, 0, -deep / 2]
        s.solid(f"house {i + 1} walls", middle, (wide, tall, deep), yaw)

    tower, nave = v.church()
    s.mesh("church tower", "meshes/church tower.glb", v.painted(save("church tower", tower)), (0.9, 0, -46), 6)
    s.mesh("church nave", "meshes/church nave.glb", v.painted(save("church nave", nave)), (0.9, 0, -46), 6)


def fountain(s, save, spot=(-6.4, 0.0, -3.4), yaw=24):
    spot = np.asarray(spot, float)
    s.mesh("fountain", "meshes/fountain.glb", save("fountain", v.fountain()), spot, yaw)
    s.solid("fountain stone", spot + [0, 0.25, 0], (2.5, 0.5, 1.15), yaw)
    s.add("fountain water", place(spot + [0, 0.5, 0], spin(yaw)),
          "water_surface: Some((size: (2.24, 0.88), height: 0.0, depth: 0.4, wave_height: 0.004, wave_length: 0.5, "
          "ripples: 0.5, clarity: 1.2, color: (0.02, 0.05, 0.05), foam: 0.0))")


def lamps(s, save):
    """Lamp posts, and two lines of bulbs across the square."""
    post, bulb = v.lamp_post()
    iron = save("lamp post", post)
    for i, (x, z, yaw) in enumerate([(-3.0, 6.6, 20), (2.9, -7.6, 200), (-10.6, 1.8, 0), (10.9, 6.6, 160), (-1.3, -16.0, 0), (3.0, -26.0, 180)]):
        s.mesh(f"lamp post {i + 1}", "meshes/lamp post.glb", iron, (x, 0, z), yaw)
        s.lamp(f"lamp post {i + 1} light", np.array([x, 0, z]) + turn(yaw) @ (bulb + [0, -0.16, 0]), WARM, 30.0, 18.0, i < 3)
    lines = [((-10.6, 6.2, -2.4), (3.9, 4.7, -3.4), 1.0, 20), ((-10.6, 6.0, 1.0), (10.8, 6.4, 1.8), 1.5, 28)]
    for i, (a, b, sag, bulbs) in enumerate(lines):
        mesh, places = v.garland(a, b, sag, bulbs)
        s.mesh(f"garland {i + 1}", f"meshes/garland {i + 1}.glb", save(f"garland {i + 1}", mesh))
        for k in range(3, bulbs, 7):
            s.lamp(f"garland {i + 1} light {k}", places[k] - [0, 0.25, 0], WARM, 8.0, 11.0)


def plants(s):
    """Grass, the woods of the valley and trees between the houses. Their
    meshes are `grass`, `pine` and `broadleaf`."""
    breeze = "wind: Some((strength: 0.16, frequency: 0.7, direction: (1.0, 0.0), bend_by_height: 0.0, gusts: 0.7))"
    sway = ("wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, "
            "flutter: 0.02, gusts: 0.6))")
    s.add("grass", place((0, -0.05, -4)), 'foliage: Some((mesh_path: "meshes/grass.glb", count: 60000, seed: 1, '
          "half_extents: (46.0, 46.0), min_scale: 0.6, max_scale: 1.2, altitude: Some((-3.0, -0.015)), cull_distance: 60.0, "
          f"shadow_distance: 15.0, translucency: 0.6, inner_shade: 0.65, two_sided: true, interaction: Some((bend: 1.0, crush: 0.5)), {breeze}))")
    # Not where houses stand: plants grow on anything solid, roofs too.
    woods = [(-92, -30, 52, 120, 620), (92, -30, 52, 120, 620), (0, -112, 40, 46, 260), (0, 92, 40, 50, 260)]
    for i, (x, z, half_x, half_z, count) in enumerate(woods):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {count}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.7, max_slope: 60.0, "
              "ground_offset: 0.2, translucency: 0.3, inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, "
              f"impostor: Some((distance: 45.0, resolution: 128)), {sway}))")
    gardens = [("pine", -15.5, -13.5), ("broadleaf", 15.5, -8.0), ("pine", -9.5, -24.0), ("broadleaf", 11.0, -24.0), ("pine", 9.5, -40.0),
               ("broadleaf", -9.0, -38.0)]
    for i, (kind, x, z) in enumerate(gardens):
        s.add(f"garden tree {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/{kind}.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: 0.9, max_scale: 1.1, translucency: 0.45, inner_shade: 0.5, two_sided: true, {sway}))")
