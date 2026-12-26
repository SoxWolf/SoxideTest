#!/usr/bin/env python3
"""Writes the cyberpunk district: meshes, pictures, materials, scene.

    python3 tools/make_district.py            # everything
    python3 tools/make_district.py --scene    # all but the pictures

`make_people.py` comes first: this one asks its meshes what they wear. Needs numpy, Pillow and the Noto CJK fonts. Run it again after changing a
number here or in `../../tools/demo_kit`; what was changed in the editor is then
written over.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
import district  # noqa: E402
import furniture  # noqa: E402
import life  # noqa: E402
import looks  # noqa: E402
import wonders  # noqa: E402
from demo_kit.scene import Scene, looking, place  # noqa: E402
from ground import Store  # noqa: E402

CONTENTS = HERE.parent / "contents"


def sky(s):
    eye, target = (3.6, 2.1, 47.0), (-2.4, 7.5, -40.0)
    s.add("camera", place(eye, looking(eye, target)),
          "camera3d: Some((active: true, fov_y_radians: 0.96, z_near: 0.1, z_far: 1400.0, clear_color: (0.04, 0.03, 0.015, 1.0)))",
          'camera_rig: Some((look_action: "Look", look_sensitivity: 0.2, arm_length: 3.4, pivot_offset: (0.0, 0.75, 0.0), shoulder_offset: (0.35, 0.0, 0.0)))', 'scripts: Some([(path: "logic/eyes.rhai")])')
    s.add("switches", place(), 'scripts: Some([(path: "logic/switches.rhai"), (path: "logic/trouble.rhai")])')
    s.add("moon", "directional_light: Some((direction: (-0.4, -0.8, -0.4), color: (1.0, 0.78, 0.52), intensity: 0.05, cast_shadows: false))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 22.5, day_length_minutes: 0.0, latitude_deg: 36.0, moon_intensity: 0.10, sky_intensity: 1.0, stars: 0.0))")
    s.add("weather", """weather: Some((
                    now: (rain: 0.3, clouds: 0.95, cloud_density: 1.6, wind: 3.0, mist: 0.12, lightning: 0.4),
                    wind_heading_deg: 200.0,
                    follow_forecast: false,
                    thunder_sound: "sounds/thunder.soxsound",
                    ground: (wetness: 1.0, puddles: 0.42),
                ))""")


if __name__ == "__main__":
    s, store = Scene(), Store(CONTENTS)
    sky(s)
    district.build(s, store)
    furniture.build(s, store)
    life.build(s, store, CONTENTS)
    wonders.build(s, store, CONTENTS)
    s.write(CONTENTS / "scenes" / "district.soxscene")
    looks.materials(CONTENTS)
    if "--scene" not in sys.argv:
        looks.pictures(CONTENTS)
    print(len(s.things), "things,", sum(t[2] for t in store.known.values()), "triangles in", len(store.known), "meshes")
