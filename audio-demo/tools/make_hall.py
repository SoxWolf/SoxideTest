#!/usr/bin/env python3
"""Writes the place of the audio demo: stone hall, timber room, scene.

    python3 tools/make_hall.py            # everything
    python3 tools/make_hall.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
The sounds come from `make_sounds.py`.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import farm, hall, nature, palette, surfaces, village as v  # noqa: E402
from demo_kit.scene import Scene, number, place, spin  # noqa: E402

CONTENTS = HERE.parent / "contents"
TREES = HERE.parent.parent / "weather-demo" / "contents" / "meshes"
WARM = (1.0, 0.66, 0.36)
# Insides, as (x, z). The script tells the ground from them, the sound its rooms.
HALL, HALL_TALL = ((-12.0, -14.0), (0.0, -2.0)), 6.0
ROOM, ROOM_TALL = ((0.3, -8.0), (6.3, -2.0)), 3.0
WINDOW = (2.3, 3.9, 0.9, 2.1)
PILLARS = [(-9.5, -5.0), (-9.5, -11.0), (-2.5, -5.0), (-2.5, -11.0)]


def ground(x, z):
    far = np.hypot((x + 3) / 1.1, z + 4)
    return (0.03 * nature.bumps(x, z, 5, 4) * surfaces.smooth(far, 16, 22) + 1.8 * nature.bumps(x, z, 34, 6) * surfaces.smooth(far, 24, 55)
            + 46 * surfaces.smooth(far, 48, 220))


@nature.surfaces_by(["meadow", "hills"])
def surface(x, y, z):
    return (np.hypot((x + 3) / 1.1, z + 4) + 2 * nature.bumps(x, z, 8, 9) > 62).astype(int)


def solids(s):
    """What sound and walkers meet, as boxes."""
    for name, at, size in (
            ("hall floor", (-6.0, 0.02, -8.0), (12.0, 0.04, 12.0)), ("hall west", (-12.15, 3.15, -8.0), (0.3, 6.3, 12.6)),
            ("hall back", (-6.0, 3.15, -14.15), (12.0, 6.3, 0.3)), ("hall front left", (-9.5, 3.15, -1.85), (5.0, 6.3, 0.3)),
            ("hall front right", (-2.5, 3.15, -1.85), (5.0, 6.3, 0.3)), ("hall lintel", (-6.0, 4.45, -1.85), (2.0, 3.7, 0.3)),
            ("hall roof", (-6.0, 6.15, -8.0), (12.6, 0.3, 12.6)),
            ("middle back", (0.15, 3.15, -9.95), (0.3, 6.3, 8.7)), ("middle front", (0.15, 3.15, -3.05), (0.3, 6.3, 2.7)),
            ("middle lintel", (0.15, 4.25, -5.0), (0.3, 4.1, 1.2)),
            *((f"pillar {i + 1} solid", (x, 3.0, z), (0.7, 6.0, 0.7)) for i, (x, z) in enumerate(PILLARS)),
            ("room floor", (3.3, 0.025, -5.0), (6.0, 0.05, 6.0)), ("room back", (3.45, 1.6, -8.15), (6.3, 3.2, 0.3)),
            ("room east", (6.45, 1.6, -4.85), (0.3, 3.2, 6.3)), ("room front left", (1.3, 1.6, -1.85), (2.0, 3.2, 0.3)),
            ("room front right", (5.1, 1.6, -1.85), (2.4, 3.2, 0.3)), ("room front below", (3.1, 0.45, -1.85), (1.6, 0.9, 0.3)),
            ("room front above", (3.1, 2.65, -1.85), (1.6, 1.1, 0.3)), ("room roof", (3.45, 3.1, -5.0), (6.3, 0.2, 6.6)),
            ("table solid", (5.3, 0.4, -7.2), (1.4, 0.8, 0.8)), ("long table solid", (-6.0, 0.4, -9.2), (0.9, 0.8, 4.6)),
            ("generator solid", (9.2, 0.5, -5.7), (1.2, 1.0, 1.0)), ("font solid", (-9.0, 0.47, -12.3), (0.84, 0.95, 0.84))):
        s.solid(name, at, size)


def sound(s):
    """Rooms, openings and what makes noise."""
    s.add("hall air", place((-6.0, 3.0, -8.0)), "audio_room: Some((size: (12.0, 6.0, 12.0), decay: 3.2, spaciousness: 0.75, damping: 0.25, "
          'reverb_db: -5.0, walls_db: -35.0, bus: "Rooms"))')
    s.add("room air", place((3.3, 1.5, -5.0)), "audio_room: Some((size: (6.0, 3.0, 6.0), decay: 0.45, spaciousness: 0.25, damping: 0.6, "
          'reverb_db: -9.0, walls_db: -26.0, bus: "Rooms"))')
    s.add("hall entrance", place((-6.0, 1.3, -1.85)), "audio_portal: Some((size: (2.0, 2.6), open: 1.0))")
    s.add("room window", place((3.1, 1.5, -1.85)), "audio_portal: Some((size: (1.6, 1.2), open: 1.0))")
    s.add("doorway", place((0.15, 1.1, -5.0), spin(90)), "audio_portal: Some((size: (1.2, 2.2), open: 0.0))")
    s.add("drips", place((-9.0, 5.5, -12.3)), 'audio_source: Some((clip_path: "sfx/drips.soxsound"))')
    s.add("radio sound", place((5.3, 1.0, -7.0)), 'audio_source: Some((clip_path: "ambience/radio.ogg", output: "Effects", looping: true, volume: 0.8, '
          "min_distance: 1.0, max_distance: 40.0, occlusion: true))")
    s.add("generator sound", place((9.2, 0.8, -5.7)), 'audio_source: Some((clip_path: "ambience/generator.ogg", output: "Ambience", looping: true, volume: 0.7, '
          "min_distance: 1.0, max_distance: 35.0, occlusion: true, spread: 0.2))")


def build():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    parts = {name: save(name, mesh) for name, mesh in {
        "hall": hall.hall(*HALL, HALL_TALL, (-6.0, 2.0, 2.6), [("west", 2.6), ("west", 6.3), ("west", 10.0), ("back", 3.2), ("back", 9.4), ("front", 2.4), ("front", 10.2)]),
        "column": hall.column(HALL_TALL), "chandelier": hall.chandelier(), "banner": hall.banner(), "carpet": hall.carpet(1.4, 10.5), "font": hall.font(),
        "horn": hall.horn(), "timber room": hall.timber_room(*ROOM, ROOM_TALL, WINDOW), "radio": hall.radio(), "generator": hall.generator(),
        "door": farm.sliding_door(), "long table": v.table(4.6, 0.95), "long bench": v.bench(4.2), "table": v.table(1.4, 0.8), "bench": v.bench(1.5),
        "stove": farm.stove(), "dresser": farm.dresser(1.6), "barrel": v.barrel(1), "crate": v.crate(0.8, 0.62, 0.6, seed=3), "brazier": v.brazier(),
        "firewood": v.firewood(), "lantern": v.lantern(), "woodpile": v.woodpile(1.8, 0.95), "candles": hall.chandelier(0.13, 0.0, 3),
        "gable house": v.house(7.0, 7.0, 2, 3.0, seed=1, dark=1.0), "balcony house": v.house(8.2, 7.0, 2, 3.1, seed=4, braces=False, balcony=True, dark=1.0),
        "boulder": nature.rock((1.5, 1.1, 1.2), 9, "dark stone"), "slab": nature.rock((2.4, 0.8, 1.6), 14, "dark stone"),
    }.items()}

    def thing(name, mesh, at, yaw=0.0, size=1.0, *more):
        s.mesh(name, f"meshes/{mesh}.glb", v.painted(parts[mesh], "ochre", "green"), at, yaw, size, *more)

    # --- Light and land ---
    s.add("camera", place((-6.0, 1.7, 8.0)), "camera3d: Some((active: true, fov_y_radians: 1.05, z_near: 0.05, z_far: 1000.0, clear_color: (0.4, 0.6, 0.8, 1.0)))",
          "audio_listener: Some((enabled: true))")
    s.add("sun", "directional_light: Some((direction: (-0.45, -1.0, -0.6), color: (1.0, 0.95, 0.86), intensity: 3.0, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 16.6, day_length_minutes: 0.0, latitude_deg: 44.0, north_deg: 215.0, clouds: (coverage: 0.35)))")
    s.mesh("land", "meshes/land.glb", save("land", nature.land(ground, nature.lines(230, (-24, 24), 1.0, 44), nature.lines(230, (-24, 24), 1.0, 44), surface)), (0, 0, 0))
    s.solid("ground", (0, -0.5, 0), (90, 1, 90))
    solids(s)
    sound(s)

    # --- The hall ---
    thing("hall", "hall", (0, 0, 0))
    for i, (x, z) in enumerate(PILLARS):
        thing(f"pillar {i + 1}", "column", (x, 0.03, z))
        thing(f"brazier {i + 1}", "brazier", (x + (0.85 if x < -6 else -0.85), 0.04, z), 40 * i, 0.9)
        thing(f"brazier wood {i + 1}", "firewood", (x + (0.85 if x < -6 else -0.85), 0.62, z), 40 * i, 0.5)
        s.add(f"brazier fire {i + 1}", place((x + (0.85 if x < -6 else -0.85), 0.72, z), scale=(0.6,) * 3), 'fx_emitter: Some((fx_path: "effects/brazier.soxfx"))')
        s.lamp(f"brazier light {i + 1}", (x + (0.85 if x < -6 else -0.85), 1.35, z), WARM, 9.0, 11.0)
    for i, z in enumerate((-5.6, -10.4)):
        thing(f"chandelier {i + 1}", "chandelier", (-6.0, 4.25, z))
    s.lamp("hall lamp", (-6.0, 4.0, -8.0), WARM, 10.0, 16.0)
    thing("carpet", "carpet", (-6.0, 0.04, -7.6))
    thing("long table", "long table", (-6.0, 0.045, -9.2), 90)
    for i, x in enumerate((-7.0, -5.0)):
        thing(f"long bench {i + 1}", "long bench", (x, 0.04, -9.2), 90)
    for i, z in enumerate((-7.9, -10.4)):
        thing(f"candles {i + 1}", "candles", (-6.0, 0.86, z), 30 * i)
    for i, x in enumerate((-10.6, -6.0, -1.4)):
        thing(f"banner {i + 1}", "banner", (x, 4.9 if i == 1 else 4.4, -13.99))
    for i, (x, z) in enumerate(((-0.01, -10.8), (-0.01, -2.9))):
        thing(f"side banner {i + 1}", "banner", (x, 4.4, z), -90)
    thing("font", "font", (-9.0, 0.04, -12.3))
    s.add("font water", place((-9.0, 0.93, -12.3)), "water_surface: Some((size: (0.56, 0.56), height: 0.0, depth: 0.15, wave_height: 0.003, wave_length: 0.3, "
          "ripples: 0.6, clarity: 1.0, color: (0.02, 0.05, 0.05), foam: 0.0))")
    for i, (kind, x, z, yaw) in enumerate((("barrel", -0.7, -13.2, 0), ("barrel", -1.5, -13.4, 50), ("crate", -0.75, -12.2, 80), ("barrel", -11.4, -2.7, 20), ("crate", -11.4, -3.7, 85))):
        thing(f"hall {kind} {i + 1}", kind, (x, 0.04, z), yaw)
    for i, x in enumerate((-8.1, -3.9)):
        thing(f"loudspeaker {i + 1}", "horn", (x, 3.7, -1.52), -12 if i else 12)

    # --- The room ---
    thing("timber room", "timber room", (0, 0, 0))
    s.add("door", place((0.37, 1.1, -5.0)), *s_mesh(parts, "door"), "rigid_body: Some((kind: Kinematic, mass: 0.0))",
          "collider: Some((shape: Cuboid(half_extents: (0.05, 1.1, 0.6)), restitution: 0.0, friction: 0.6))")
    thing("table", "table", (5.3, 0.05, -7.2), 0, 1.0)
    thing("radio", "radio", (5.3, 1.005, -7.25), -8)
    thing("dresser", "dresser", (2.3, 0.05, -7.94))
    thing("stove", "stove", (5.6, 0.05, -2.8), 200)
    thing("room bench", "bench", (3.1, 0.05, -2.45), 0)
    thing("rug", "carpet", (3.3, 0.052, -5.0), 90, 0.33)
    thing("room barrel", "barrel", (0.75, 0.05, -7.5))
    thing("room crate", "crate", (5.8, 0.05, -5.2), 88)
    thing("room lantern", "lantern", (3.3, 2.82, -5.1), 20)
    s.lamp("room lamp", (3.3, 2.35, -5.1), WARM, 8.0, 9.0, True)

    # --- Outside ---
    thing("generator", "generator", (9.2, 0.5, -5.7), -25)
    thing("woodpile", "woodpile", (5.2, 0.0, -1.0), 0)
    for i, (kind, x, z, yaw) in enumerate((("barrel", -0.6, -0.9, 0), ("barrel", 0.2, -0.95, 60), ("crate", -11.2, -0.9, 8))):
        thing(f"yard {kind} {i + 1}", kind, (x, 0, z), yaw)
    for i, (kind, x, z, yaw, plaster, shutter) in enumerate([("gable house", -30.0, -20.0, 50, "ochre", "red"), ("balcony house", 24.0, -22.0, -35, "cream", "green"),
                                                             ("balcony house", -26.0, 12.0, 95, "rose", "blue"), ("gable house", 22.0, 14.0, -100, "white", "green")]):
        s.mesh(f"house {i + 1}", f"meshes/{kind}.glb", v.painted(parts[kind], plaster, shutter), (x, ground(x, z) - 0.15, z), yaw)
    for i, (x, z, yaw, size) in enumerate([(-15.5, 1.5, 10, 1.1), (12.5, -9.0, 200, 1.3), (-15.0, -9.0, 90, 0.9), (13.0, 4.0, 40, 1.0)]):
        thing(f"rock {i + 1}", ("boulder", "slab")[i % 2], (x, ground(x, z) + 0.12, z), yaw, size)
    plants(s)
    s.write(CONTENTS / "scenes" / "house.soxscene")


def s_mesh(parts, name):
    names = ", ".join(f'Some("materials/{m}.soxmaterial")' for m in parts[name])
    return (f'mesh3d: Some((mesh_path: Some("meshes/{name}.glb"), materials: [{names}]))',)


def plants(s):
    for kind in ("pine", "broadleaf", "grass"):
        shutil.copy(TREES / f"{kind}.glb", CONTENTS / "meshes")
    sway = "wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, flutter: 0.02, gusts: 0.6))"
    for i, (x, z, half_x, half_z, count) in enumerate([(-120, -10, 60, 110, 700), (120, -10, 60, 110, 700), (0, -125, 60, 56, 460), (0, 110, 60, 50, 380)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {count}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.6, max_slope: 60.0, "
              "ground_offset: 0.2, translucency: 0.3, inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, "
              f"impostor: Some((distance: 45.0, resolution: 128)), {sway}))")
    for i, (kind, x, z) in enumerate([("broadleaf", 12.5, -14.0), ("broadleaf", -17.5, -5.0), ("pine", -20.0, -18.0), ("broadleaf", 17.0, 2.0), ("pine", 18.5, -28.0),
                                      ("broadleaf", -17.0, 14.0), ("pine", 6.0, -24.0)]):
        s.add(f"tree {i + 1}", place((x, ground(x, z), z)), f'foliage: Some((mesh_path: "meshes/{kind}.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: 0.9, max_scale: 1.1, translucency: 0.45, inner_shade: 0.5, two_sided: true, {sway}))")
    # Four fields of grass around the house, which stands clear.
    for i, (x, z, half_x, half_z) in enumerate([(-6, 16, 40, 16.5), (-6, -34, 40, 18), (-30, -8, 16, 8), (26, -8, 18, 8)]):
        s.add(f"grass {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/grass.glb", count: {int(half_x * half_z * 26)}, seed: {i + 1}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.5, max_scale: 1.1, cull_distance: 50.0, shadow_distance: 15.0, translucency: 0.6, "
              "inner_shade: 0.65, two_sided: true, wind: Some((strength: 0.16, frequency: 0.7, direction: (1.0, 0.0), bend_by_height: 0.0, gusts: 0.7))))")


if __name__ == "__main__":
    build()
    palette.write(CONTENTS, palette.used_by([CONTENTS / "scenes" / "house.soxscene"]), redraw="--scene" not in sys.argv)
