#!/usr/bin/env python3
"""Writes the village of the weather demo: meshes, textures, materials, scene.

    python3 tools/make_village.py            # everything
    python3 tools/make_village.py --scene    # only meshes, materials and scene

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
`CREDITS.md` says where the photographed surfaces come from.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import surfaces, village as v  # noqa: E402
from demo_kit.scene import Scene, looking, material, number, place, spin, triple  # noqa: E402
from demo_kit.shapes import turn  # noqa: E402

CONTENTS = HERE.parent / "contents"
WARM = (1.0, 0.62, 0.30)
SQUARE = (13.5, -9.5, 14.0)  # half its width, back edge, front edge
STREET = (-1.9, 3.5, -40.0)  # left edge, right edge, end


def textures():
    out = CONTENTS / "textures"
    surfaces.cobbles(out)
    surfaces.masonry(out)
    surfaces.fired_clay(out)
    surfaces.forged_iron(out)
    surfaces.earth(out)
    surfaces.hewn_stone(out)
    surfaces.wooded_hills(out)
    surfaces.lit_room(out / "room_color.jpg")


def materials():
    out = CONTENTS / "materials"
    make = lambda name, *a, **k: material(out, name, *a, **k)
    make("cobbles", surface="cobbles")
    make("earth", surface="earth")
    make("hills", surface="hills")
    make("masonry", surface="masonry")
    make("stone", surface="stone")
    make("clay", surface="clay")
    make("shingles", (0.10, 0.095, 0.10), "planks")
    make("iron", surface="iron")
    make("timber", (0.24, 0.17, 0.125), "beam")
    make("planks", (0.80, 0.66, 0.54), "planks")
    make("frame", (0.62, 0.55, 0.45), "beam")
    make("bark", (0.45, 0.33, 0.24), "beam")
    make("cut wood", (0.62, 0.42, 0.24), rough=0.85)
    for name, tint in (("cream", (1.0, 0.80, 0.52)), ("rose", (1.0, 0.56, 0.40)), ("ochre", (1.0, 0.62, 0.26)),
                       ("white", (1.0, 0.92, 0.78))):
        make(f"plaster {name}", tint, "plaster")
    for name, tint in (("green", (0.16, 0.30, 0.20)), ("blue", (0.15, 0.25, 0.36)), ("red", (0.42, 0.10, 0.07))):
        make(f"shutter {name}", tint, "beam")
    glow = {"emissive": "(2.6, 1.9, 1.2)", "emissive_texture": 'Some("textures/room_color.jpg")'}
    make("window lit", (0.02, 0.02, 0.02), rough=0.08, **glow)
    make("window dark", (0.02, 0.025, 0.03), rough=0.06)
    make("glow", (1.0, 0.8, 0.5), rough=0.5, emissive="(14.0, 7.6, 3.0)")
    make("clock", (0.70, 0.62, 0.46), rough=0.6, emissive="(0.07, 0.05, 0.028)")
    make("petals", (0.72, 0.05, 0.06), rough=0.7, double_sided="true")
    make("leaves", (0.09, 0.17, 0.05), rough=0.7, double_sided="true")
    make("apples red", (0.55, 0.05, 0.035), rough=0.32)
    make("apples green", (0.36, 0.46, 0.07), rough=0.35)
    make("flag", (0.55, 0.04, 0.05), rough=0.85, double_sided="true")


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


def order(names, swap):
    """The materials of a mesh in its order, some of them exchanged."""
    return [swap.get(n, n) for n in names]


def build():
    meshes = CONTENTS / "meshes"
    s = Scene()

    def save(name, mesh):
        mesh.write(meshes / f"{name}.glb")
        return mesh.materials()

    eye, target = (2.6, 1.7, 11.6), (-0.4, 2.35, -6.0)
    s.add("camera", place(eye, looking(eye, target)),
          "camera3d: Some((active: true, fov_y_radians: 0.92, z_near: 0.1, z_far: 1500.0, clear_color: (0.5, 0.6, 0.7, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (-0.5, -0.8, -0.4), color: (1.0, 0.95, 0.88), intensity: 3.0, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 19.1, day_length_minutes: 0.0, latitude_deg: 46.0, north_deg: 35.0))")
    s.add("weather", """weather: Some((
                    now: (clouds: 0.5, wind: 5.0),
                    wind_heading_deg: 70.0,
                    forecast: [
                        (weather: Cloudy, minutes: 0.4, change_minutes: 0.0),
                        (weather: Rain, minutes: 0.9, change_minutes: 0.3),
                        (weather: Storm, minutes: 1.0, change_minutes: 0.3),
                        (weather: Clear, minutes: 0.9, change_minutes: 0.3),
                        (weather: Snow, minutes: 1.5, change_minutes: 0.3),
                        (weather: Fog, minutes: 0.8, change_minutes: 0.4),
                    ],
                    ground: (puddles: 0.45, wet_seconds: 15.0, dry_seconds: 45.0, snow_seconds: 30.0, melt_seconds: 50.0),
                    thunder_sound: "sounds/thunder.soxsound",
                ))""")
    for name in ("rain", "wind"):
        s.add(f"{name} sound", place((0, 2, 0)), f'audio_source: Some((clip_path: "sounds/{name}.soxsound"))')

    # --- Ground ---
    fixed = "rigid_body: Some((kind: Fixed, mass: 0.0))"
    as_drawn = "collider: Some((shape: Mesh(convex: false), restitution: 0.05, friction: 0.7))"
    s.mesh("square", "meshes/square.glb", save("square", land()), (0, 0, 0), 0, 1, fixed, as_drawn)
    s.mesh("valley", "meshes/valley.glb", save("valley", valley()), (0, 0, 0), 0, 1, fixed, as_drawn)

    # --- Houses: gable house, wide house with a balcony, narrow house ---
    kinds = {
        "gable house": (7.0, 7.0, v.house(7.0, 7.0, 2, 3.0, seed=1)),
        "balcony house": (8.2, 7.0, v.house(8.2, 7.0, 2, 3.1, seed=4, braces=False, balcony=True)),
        "tall house": (6.2, 6.6, v.house(6.2, 6.6, 3, 2.9, seed=9)),
    }
    names = {kind: save(kind, mesh) for kind, (_, _, mesh) in kinds.items()}
    houses = [("balcony house", -5.9, -9.9, 4, "cream", "green"), ("gable house", 7.8, -10.4, -5, "ochre", "blue"),
              ("tall house", -13.9, -1.0, 88, "rose", "blue"), ("gable house", -14.2, 7.6, 93, "white", "red"),
              ("tall house", 14.0, 3.2, -90, "white", "green"), ("balcony house", 14.3, 12.0, -88, "rose", "green"),
              ("balcony house", -5.0, 14.8, 180, "ochre", "red"), ("gable house", 5.5, 14.9, 178, "cream", "blue"),
              ("tall house", -2.3, -21.5, 90, "ochre", "red"), ("gable house", 3.9, -21.9, -92, "cream", "green"),
              ("gable house", -2.5, -30.2, 90, "white", "blue"), ("tall house", 4.0, -30.6, -90, "rose", "red")]
    for i, (kind, x, z, yaw, plaster, shutter) in enumerate(houses):
        wide, deep, _ = kinds[kind]
        s.mesh(f"house {i + 1}", f"meshes/{kind}.glb", order(names[kind], {"plaster": f"plaster {plaster}", "shutter": f"shutter {shutter}"}),
               (x, 0, z), yaw)
        tall = {"tall house": 9.6}.get(kind, 7.0)
        middle = np.array([x, tall / 2, z]) + turn(yaw) @ [0, 0, -deep / 2]
        s.solid(f"house {i + 1} walls", middle, (wide, tall, deep), yaw)

    tower, nave = v.church()
    swap = {"plaster": "plaster white"}
    s.mesh("church tower", "meshes/church tower.glb", order(save("church tower", tower), swap), (0.9, 0, -46), 6)
    s.mesh("church nave", "meshes/church nave.glb", order(save("church nave", nave), swap), (0.9, 0, -46), 6)

    # --- Market shelter ---
    at = np.array([7.6, 0.0, -2.6])
    s.mesh("shelter", "meshes/shelter.glb", save("shelter", v.shelter()), at)
    s.solid("shelter roof", at + [0, 3.9, -2.3], (8.7, 0.5, 6.2))
    s.solid("shelter floor", at + [0, 0.03, -2.3], (7.9, 0.1, 5.3))
    s.solid("shelter wall", at + [0, 1.4, -4.65], (7.4, 2.6, 0.1))
    s.mesh("market table", "meshes/table.glb", save("table", v.table()), at + [1.3, 0.08, -2.9], 3)
    red = save("crate of red apples", v.crate(seed=1, apples="apples red"))
    green = save("crate of green apples", v.crate(seed=2, apples="apples green"))
    empty = save("crate", v.crate(0.8, 0.62, 0.6, seed=3))
    shelf = 0.08 + 0.78
    for i, (x, y, z, yaw, kind, mats) in enumerate([
            (0.65, shelf, -2.9, 4, "crate of red apples", red), (1.35, shelf, -2.88, -3, "crate of green apples", green),
            (2.02, shelf, -2.93, 6, "crate of red apples", red), (0.2, 0.08, -1.55, 28, "crate of green apples", green),
            (-3.2, 0.08, -3.9, 5, "crate", empty), (-3.25, 0.70, -3.95, -9, "crate", empty), (-2.35, 0.08, -4.0, -4, "crate", empty)]):
        s.mesh(f"crate {i + 1}", f"meshes/{kind}.glb", mats, at + [x, y, z], yaw)
    cask = save("barrel", v.barrel(1))
    for i, (x, y, z, yaw) in enumerate([(at[0] + 3.1, 0.08, at[2] - 3.9, 10), (at[0] + 3.15, 0.08, at[2] - 3.1, 70),
                                        (2.75, 0.0, -9.0, 25), (-9.2, 0.0, -8.9, 140), (-8.45, 0.0, -9.0, 60)]):
        s.mesh(f"barrel {i + 1}", "meshes/barrel.glb", cask, (x, y, z), yaw)
    seat = save("bench", v.bench())
    for i, (x, y, z, yaw) in enumerate([(at[0] - 1.6, 0.08, at[2] - 0.45, 0), (at[0] - 3.0, 0.08, at[2] - 1.9, 90), (-3.9, 0, 3.6, 60)]):
        s.mesh(f"bench {i + 1}", "meshes/bench.glb", seat, (x, y, z), yaw)
    hanging = save("lantern", v.lantern())
    for i, x in enumerate((-1.9, 1.7)):
        s.mesh(f"shelter lantern {i + 1}", "meshes/lantern.glb", hanging, at + [x, 2.62, -1.2])
        s.lamp(f"shelter light {i + 1}", at + [x, 2.16, -1.2], WARM, 16.0, 11.0, i == 0)

    # --- Two equal fires: one in the open, one under the roof ---
    basket, wood = save("brazier", v.brazier()), save("firewood", v.firewood())
    for name, spot in (("fire in the open", np.array([-1.7, 0.0, 3.2])), ("fire under the roof", at + [-2.0, 0.08, -1.75])):
        s.mesh(f"basket of the {name}", "meshes/brazier.glb", basket, spot)
        s.mesh(f"wood of the {name}", "meshes/firewood.glb", wood, spot + [0, 0.66, 0])
        s.add(name, place(spot + [0, 0.80, 0], scale=(0.5, 0.26, 0.5)), fixed,
              "collider: Some((shape: Cuboid(half_extents: (0.5, 0.5, 0.5)), restitution: 0.05, friction: 0.7))",
              "flammable: Some((cell: 0.13, resistance: 2.0, burn_seconds: 0.0, lit: true))")

    # --- Fountain ---
    spot, yaw = np.array([-6.4, 0.0, -3.4]), 24
    s.mesh("fountain", "meshes/fountain.glb", save("fountain", v.fountain()), spot, yaw)
    s.solid("fountain stone", spot + [0, 0.25, 0], (2.5, 0.5, 1.15), yaw)
    s.add("fountain water", place(spot + [0, 0.5, 0], spin(yaw)),
          "water_surface: Some((size: (2.24, 0.88), height: 0.0, depth: 0.4, wave_height: 0.004, wave_length: 0.5, "
          "ripples: 0.5, clarity: 1.2, color: (0.02, 0.05, 0.05), foam: 0.0))")

    # --- Lamps ---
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
    s.mesh("woodpile", "meshes/woodpile.glb", save("woodpile", v.woodpile()), (11.7, 0, -10.2), -5)

    # --- Flag ---
    pole = np.array([-9.6, 0.0, -6.6])
    mast = v.mesh(24)
    mast.lathe("stone", [(0.0, 0.0), (0.42, 0.0), (0.42, 0.16), (0.28, 0.22), (0.28, 0.42), (0.0, 0.46)], sides=8)
    mast.lathe("frame", [(0.06, 0.4), (0.045, 7.0), (0.0, 7.0)], sides=12)
    mast.lathe("iron", [(0.0, 6.98), (0.09, 7.05), (0.10, 7.12), (0.05, 7.2), (0.0, 7.22)], sides=12, crease=80)
    s.mesh("flag pole", "meshes/flag pole.glb", save("flag pole", mast), pole)
    s.add("flag", place(pole + [1.1, 6.2, 0]),
          'cloth: Some((size: (2.0, 1.25), cells: (16, 10), hold: Left, material: "materials/flag.soxmaterial"))')

    # --- Plants ---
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
    s.write(CONTENTS / "scenes" / "square.soxscene")


if __name__ == "__main__":
    if "--scene" not in sys.argv:
        textures()
    materials()
    build()
