#!/usr/bin/env python3
"""Writes the village of the weather demo: meshes, textures, materials, scene.

    python3 tools/make_village.py            # everything
    python3 tools/make_village.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
`CREDITS.md` says where the photographed surfaces come from.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import palette, village as v, village_square as square  # noqa: E402
from demo_kit.scene import Scene, looking, place  # noqa: E402
from demo_kit.village_square import FIXED, WARM  # noqa: E402

CONTENTS = HERE.parent / "contents"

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

    square.ground(s, save)
    square.houses(s, save)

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
        s.add(name, place(spot + [0, 0.80, 0], scale=(0.5, 0.26, 0.5)), FIXED,
              "collider: Some((shape: Cuboid(half_extents: (0.5, 0.5, 0.5)), restitution: 0.05, friction: 0.7))",
              "flammable: Some((cell: 0.13, resistance: 2.0, burn_seconds: 0.0, lit: true))")

    square.fountain(s, save)
    square.lamps(s, save)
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

    square.plants(s)
    s.write(CONTENTS / "scenes" / "square.soxscene")


if __name__ == "__main__":
    build()
    needed = palette.used_by([CONTENTS / "scenes" / "square.soxscene"])
    palette.write(CONTENTS, needed, redraw="--scene" not in sys.argv)
