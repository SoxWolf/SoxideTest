#!/usr/bin/env python3
"""Writes the court of a castle in which the match is played: meshes,
materials, the scene and the players.

    python3 tools/make_arena.py            # everything
    python3 tools/make_arena.py --scene    # all but the textures

Needs numpy and Pillow, and the people of `make_people.py`. Run it again after
changing a number here or in `../../tools/demo_kit`; what was changed in the
editor is then written over.

The court is 26 m by 20 m. `contents/host.rhai` knows where players start and
where coins lie: keep those places free.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import castle, farm, nature, palette, surfaces, village as v  # noqa: E402
from demo_kit.racing import flag  # noqa: E402
from demo_kit.scene import Scene, looking, number, place, spin, triple  # noqa: E402
from demo_kit.shapes import materials_of, turn  # noqa: E402

CONTENTS = HERE.parent / "contents"
TREES = HERE.parent.parent / "weather-demo" / "contents" / "meshes"
FIRE = (1.0, 0.55, 0.22)
WIDE, DEEP = 26.0, 20.0
STARTS = {"red": (-6, 5), "blue": (6, 5), "green": (-6, -5), "yellow": (6, -5)}
# Where `contents/player.rhai` leaves the camera until there is a player.
EYE, LOOKS_AT = (0.0, 4.2, 15.5), (0.0, 2.6, -8.0)


def ground(x, z):
    """The castle stands on a hill; more hills around."""
    far = np.hypot(x, z)
    return 1.6 * nature.bumps(x, z, 34, 6) * surfaces.smooth(far, 26, 50) - 7 * surfaces.smooth(far, 24, 62) + 58 * surfaces.smooth(far, 70, 230)


@nature.surfaces_by(["cobbles", "meadow", "hills"])
def surface(x, y, z):
    court = np.maximum(np.abs(x) - WIDE / 2, np.abs(z) - DEEP / 2)
    return (court > 0.4).astype(int) + (np.hypot(x, z) > 70)


def players():
    """One file for each color. Two share a body and differ in their shirt."""
    for color, body in (("red", "man"), ("blue", "woman"), ("green", "man"), ("yellow", "woman")):
        s = Scene()
        looks = [f"{body} {color}" if m == f"{body} clothes" else m for m in materials_of(CONTENTS / "meshes" / f"{body}.glb")]
        pawn = s.group(f"{color} player")
        s.things[-1][1].extend(["character_mover: Some((settings: (max_speed: 6.0, air_control: 0.5)))", 'scripts: Some([(path: "logic/player.rhai")])'])
        pawn.mesh("body", f"meshes/{body}.glb", looks, (0, -0.9, 0), 180, 1.0, 'animation_player: Some((clip: "idle"))')
        s.write_entity(s.things[0], CONTENTS / "players" / f"{color}.soxentity")


def build():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    torch, flame = castle.torch()
    parts = {name: save(name, mesh) for name, mesh in {
        "north wall": castle.curtain(7.5), "side wall": castle.curtain(DEEP), "low wall": low_wall(), "roofed tower": castle.tower(2.3, 6.4, True, (0, 45, -45)),
        "open tower": castle.tower(1.9, 3.0, False), "keep": castle.keep(), "great door": castle.great_door(), "dais": castle.dais(), "slabs": castle.slabs((-WIDE / 2, -DEEP / 2), (WIDE / 2, DEEP / 2), 1.0),
        "torch": torch, "spear rack": castle.spear_rack(), "standard": castle.standard("cloth"), "shield": castle.shield("cloth"), "crate": farm.packing_crate(1.4, 2),
        "barrel": v.barrel(1), "round": castle.disc(["stone", "dark stone", "stone"], 2.6, ((0.0, 0.30), (0.32, 0.72), (0.74, 1.0))),
        "place": castle.disc(["stone color", "dark stone", "stone color"], 0.85), "woodpile": v.woodpile(), "flag pole": flag(4.2, "cloth"),
    }.items()}

    def thing(name, mesh, at, yaw=0.0, size=1.0, color=None, *more):
        dyed = {"cloth": f"cloth {color}", "stone color": f"stone {color}"}
        s.mesh(name, f"meshes/{mesh}.glb", [dyed.get(m, m) for m in parts[mesh]], at, yaw, size, *more)

    # --- Light and ground ---
    s.add("camera", place(EYE, looking(EYE, LOOKS_AT)), "camera3d: Some((active: true, fov_y_radians: 0.9, z_near: 0.1, z_far: 1000.0, clear_color: (0.4, 0.6, 0.8, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (-0.5, -1.0, -0.45), color: (1.0, 0.94, 0.84), intensity: 3.0, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 16.3, day_length_minutes: 0.0, latitude_deg: 44.0, north_deg: 235.0, clouds: (coverage: 0.35)))")
    s.mesh("land", "meshes/land.glb", save("land", nature.land(ground, nature.lines(240, (-26, 26), 1.0, 44), nature.lines(240, (-26, 26), 1.0, 44), surface)), (0, 0, 0))
    s.solid("floor", (0, -0.5, 0), (WIDE + 6, 1.0, DEEP + 6))
    thing("slabs", "slabs", (0, 0, 0))
    thing("round", "round", (0, 0, 0))
    for color, (x, z) in STARTS.items():
        thing(f"{color} place", "place", (x, 0, z), 0, 1.0, color)

    # --- Walls ---
    for side, x in (("west", -1), ("east", 1)):
        thing(f"{side} wall", "side wall", (x * WIDE / 2, 0, 0), -90 * x)
        s.solid(f"{side} wall solid", (x * (WIDE / 2 + 0.75), 2.5, 0), (2.0, 5.0, DEEP + 4))
        thing(f"north {side} wall", "north wall", (x * 9.6, 0, -DEEP / 2))
        thing(f"north {side} tower", "roofed tower", (x * 14.4, 0, -11.4), -45 * x)
        thing(f"south {side} tower", "open tower", (x * 14.4, 0, 11.2))
    s.solid("north wall solid", (0, 3.0, -DEEP / 2 - 0.75), (WIDE + 4, 6.0, 2.0))
    thing("south wall", "low wall", (0, 0, DEEP / 2))
    s.solid("south wall solid", (0, 0.4, DEEP / 2 + 0.05), (WIDE + 4, 0.8, 0.6))
    thing("keep", "keep", (0, 0, -DEEP / 2 + 0.05))
    thing("great door", "great door", (0, 0.3, -DEEP / 2 + 0.08))
    thing("dais", "dais", (0, 0, -8.6))
    s.solid("dais solid", (0, 0.15, -8.6), (5.0, 0.3, 2.0))

    # --- The four colors ---
    for color, x in (("green", -9.9), ("red", -2.45), ("blue", 2.45), ("yellow", 9.9)):
        high = 4.35 if abs(x) < 5 else 3.25
        thing(f"{color} standard", "standard", (x, high, -DEEP / 2 + (0.09 if abs(x) < 5 else 0.12)), 0, 0.92 if abs(x) < 5 else 0.78, color)
    for color, x, z in (("red", -14.4, 11.2), ("blue", 14.4, 11.2)):
        thing(f"{color} flag", "flag pole", (x, 3.1, z), 200, 1.0, color)
    for color, x in (("green", -4.6), ("yellow", 4.6)):
        thing(f"{color} flag", "flag pole", (x, 10.4, -DEEP / 2 - 0.6), 200, 1.0, color)

    # --- What lies about ---
    for i, (x, z) in enumerate(((-2.5, 2.5), (2.5, -2.5), (-2.5, -3.5), (2.5, 3.5), (-9.5, -3.0), (9.5, 3.0))):
        thing(f"crate {i + 1}", "crate", (x, 0.7, z), 90 * (i % 4))
        s.solid(f"crate {i + 1} solid", (x, 0.7, z), (1.4, 1.4, 1.4))
    for i, (x, z, yaw) in enumerate(((-12.3, -9.3, 0), (-11.55, -9.4, 40), (-12.35, -8.5, 80), (12.3, 9.2, 0), (12.35, 8.4, 60), (12.35, -9.3, 20))):
        thing(f"barrel {i + 1}", "barrel", (x, 0, z), yaw)
        s.solid(f"barrel {i + 1} solid", (x, 0.45, z), (0.6, 0.9, 0.6))
    for i, (x, z, yaw) in enumerate(((-6.6, -9.95, 0), (6.6, -9.95, 0), (-12.95, 4.6, 90))):
        thing(f"spear rack {i + 1}", "spear rack", (x, 0, z), yaw)
        s.solid(f"spear rack {i + 1} solid", np.array([x, 0.6, z]) + turn(yaw) @ [0, 0, 0.25], (1.9, 1.2, 0.6), yaw)
    for i, (color, x, z, yaw) in enumerate((("red", -12.83, 1.6, 90), ("yellow", -12.83, 0.6, 90), ("blue", 12.83, -1.0, -90), ("green", 12.83, -2.0, -90))):
        thing(f"shield {i + 1}", "shield", (x, 1.75, z), yaw, 1.0, color)
    thing("woodpile", "woodpile", (12.7, 0, 5.2), -90)
    s.solid("woodpile solid", (12.7, 0.6, 5.2), (2.2, 1.2, 0.5), -90)
    for i, (x, y, z, yaw) in enumerate(((-1.75 - 2.1, 2.3, -9.9, 0), (1.75 + 2.1, 2.3, -9.9, 0), (-12.92, 2.2, -2.2, 90), (12.92, 2.2, 1.6, -90))):
        thing(f"torch {i + 1}", "torch", (x, y, z), yaw)
        s.lamp(f"torch {i + 1} light", np.array([x, y, z]) + turn(yaw) @ (flame + [0, 0, 0.12]), FIRE, 5.0, 7.0)

    # --- Plants ---
    for kind in ("pine", "broadleaf"):
        shutil.copy(TREES / f"{kind}.glb", CONTENTS / "meshes")
    sway = "wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, flutter: 0.02, gusts: 0.6))"
    for i, (x, z, half_x, half_z, count) in enumerate([(-122, 0, 60, 110, 620), (122, 0, 60, 110, 620), (0, -125, 62, 56, 460)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {count}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.6, max_slope: 60.0, "
              "ground_offset: 0.2, translucency: 0.3, inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, "
              f"impostor: Some((distance: 45.0, resolution: 128)), {sway}))")
    for i, (kind, x, z, size) in enumerate([("broadleaf", -19.0, -15.0, 1.3), ("broadleaf", 20.0, -14.0, 1.3), ("pine", -24.0, -3.0, 1.2), ("pine", 23.0, -4.0, 1.3), ("pine", 13.0, -24.0, 1.4), ("pine", -13.0, -25.0, 1.3)]):
        s.add(f"tree {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/{kind}.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: {size - 0.1:.1f}, max_scale: {size:.1f}, translucency: 0.35, inner_shade: 0.5, two_sided: true, {sway}))")
    s.write(CONTENTS / "scenes" / "arena.soxscene")

    # --- What the scripts bring ---
    for name, mesh in (("ball", castle.ball()), ("coin", castle.coin())):
        one = Scene()
        one.mesh(name, f"meshes/{name}.glb", save(name, mesh))
        one.write_entity(one.things[0], CONTENTS / "entities" / f"{name}.soxentity")
    players()


def low_wall(long=WIDE + 0.6, tall=0.72, thick=0.55):
    """To look over: the camera stands behind it."""
    m = v.mesh(107)
    castle.blocks(m, (0, tall / 2, thick / 2), (long, tall, thick))
    n = 22
    for i in range(n):
        castle.coping(m, (-long / 2 + (i + 0.5) * long / n, tall + 0.05, thick / 2), (long / n - 0.012, 0.13, thick + 0.16))
    return m


if __name__ == "__main__":
    build()
    files = [CONTENTS / "scenes" / "arena.soxscene", *(CONTENTS / "entities").glob("*.soxentity"), *(CONTENTS / "players").glob("*.soxentity")]
    palette.write(CONTENTS, palette.used_by(files), redraw="--scene" not in sys.argv)
