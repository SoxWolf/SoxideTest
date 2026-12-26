#!/usr/bin/env python3
"""Writes the square of the demo: what the people use, stalls, houses, scene.

    python3 tools/make_square.py            # everything
    python3 tools/make_square.py --scene    # all but the textures

Needs numpy and Pillow, and the people of `make_people.py`. Run it again after
changing a number here or in `../../tools/demo_kit`; what was changed in the
editor is then written over.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import market, palette, village as v, village_square as square  # noqa: E402
from demo_kit.market import SHELF  # noqa: E402
from demo_kit.scene import Scene, looking, place  # noqa: E402
from demo_kit.shapes import materials_of, turn  # noqa: E402
from demo_kit.village_square import WARM  # noqa: E402

CONTENTS = HERE.parent / "contents"
PLANTS = HERE.parent.parent / "weather-demo" / "contents" / "meshes"
# What the people use. `contents/errands.rhai` knows these places too.
BENCH, FIRE, CRATE, LANTERN = (-1.6, 0, -4.6), (3.2, 0, -3.4), (2.5, 0, -0.1), (-4.6, 0, -1.6)


class Square:
    def __init__(self):
        self.s, self.parts = Scene(), {}

    def save(self, name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        self.parts[name] = mesh.materials()
        return self.parts[name]

    def thing(self, name, mesh, at, yaw=0.0, swap=None):
        swap = swap or {}
        self.s.mesh(name, f"meshes/{mesh}.glb", [swap.get(m, m) for m in self.parts[mesh]], at, yaw)

    def things(self):
        for name, mesh in {"bench": v.bench(), "brazier": v.brazier(), "firewood": v.firewood(), "red apples": v.crate(seed=1, apples="apples red"),
                           "green apples": v.crate(seed=2, apples="apples green"), "crate": v.crate(0.8, 0.62, 0.6, seed=3), "barrel": v.barrel(1), "stall": market.stall(),
                           "jug": market.jug(), "bowls": market.bowls(), "flower pot": market.flower_pot(), "sack": market.sack(), "pumpkin": market.pumpkin(),
                           "cabbage": market.cabbage(), "basket": market.basket(0.27, 0.16), "bread": market.bread(), "cheese": market.cheese()}.items():
            self.save(name, mesh)

    def used(self):
        s = self.s
        self.thing("bench", "bench", BENCH)
        self.thing("crate to look through", "red apples", CRATE, 45)
        post, bulb = v.lamp_post(2.4)
        self.save("low lamp post", post)
        at = np.array(LANTERN) - [bulb[0], 0, 0]
        self.thing("low lamp post", "low lamp post", at)
        s.lamp("low lamp", at + bulb + [0, 0.02, 0], WARM, 9.0, 8.0, True)
        self.thing("brazier", "brazier", FIRE)
        self.thing("firewood", "firewood", np.add(FIRE, (0, 0.66, 0)))
        s.add("fire", place(np.add(FIRE, (0, 0.80, 0)), scale=(0.5, 0.26, 0.5)), square.FIXED,
              "collider: Some((shape: Cuboid(half_extents: (0.5, 0.5, 0.5)), restitution: 0.05, friction: 0.7))",
              "flammable: Some((cell: 0.13, resistance: 2.0, burn_seconds: 0.0, lit: true))")

    def stall(self, name, at, yaw, color, goods):
        at, r = np.array(at, float), turn(yaw)
        self.thing(f"{name} stall", "stall", at, yaw, {"awning": color})
        for i, (mesh, x, turned, swap) in enumerate(goods):
            self.thing(f"{name} {i + 1}", mesh, at + r @ [x, SHELF, 0.14], yaw + turned, swap)
        self.s.lamp(f"{name} light", at + r @ [0, 2.1, -0.1], WARM, 7.0, 5.0)

    def around(self):
        self.stall("bakery", (6.9, 0, -5.4), -34, "cloth red", [("bread", -1.4, 0, {}), ("bread", -0.6, 0, {}), ("cheese", 0.3, 0, {}), ("jug", 1.0, 40, {"glazed blue": "clay"}), ("bowls", 1.5, 0, {})])
        self.stall("greengrocer", (-7.6, 0, -5.4), 32, "cloth green", [("green apples", -1.5, 0, {}), ("basket", -0.7, 0, {}), ("pumpkin", -0.1, 0, {}), ("pumpkin", 0.35, 80, {}), ("red apples", 1.1, 3, {}), ("cabbage", 1.7, 0, {})])
        spots = [("green apples", 3.35, -0.15, 20, {}), ("crate", 3.6, 0.75, -30, {}), ("barrel", 4.1, -0.9, 0, {}), ("sack", 4.15, 0.0, 60, {}), ("barrel", -5.9, -2.4, 40, {}), ("flower pot", -5.3, -2.3, 0, {}),
                 ("flower pot", -2.75, -4.7, 0, {}), ("flower pot", -0.45, -4.7, 120, {"petals": "petals yellow"}), ("pumpkin", 2.95, 0.65, 40, {}), ("sack", 5.0, -4.3, 0, {}), ("sack", -5.6, -5.0, 30, {"grain": "crumb"})]
        for i, (mesh, x, z, yaw, swap) in enumerate(spots):
            self.thing(f"{mesh} {i + 1}", mesh, (x, 0, z), yaw, swap)

    def person(self, name, at, yaw, shirt):
        dress = [shirt if m == f"{name} clothes" else m for m in materials_of(CONTENTS / "meshes" / f"{name}.glb")]
        self.s.mesh(name, f"meshes/{name}.glb", dress, at, yaw, 1.0, 'animation_player: Some((clip: "idle"))',
                    'motion_maker: Some((network: "motionbricks.onnx", idle: "idle", gaits: [(clip: "walk", speed: 1.17)]))')

    def build(self):
        s, eye, aim = self.s, (0.6, 1.75, 6.4), (-0.3, 1.05, -2.0)
        for kind in ("grass", "pine", "broadleaf"):
            shutil.copy(PLANTS / f"{kind}.glb", CONTENTS / "meshes")
        s.add("camera", place(eye, looking(eye, aim)), "camera3d: Some((active: true, fov_y_radians: 0.8, z_near: 0.05, z_far: 1500.0, clear_color: (0.5, 0.6, 0.7, 1.0)))")
        s.add("sun", "directional_light: Some((direction: (-0.5, -0.8, -0.4), color: (1.0, 0.9, 0.76), intensity: 3.0, cast_shadows: true))")
        s.add("sky", place(), "dynamic_sky: Some((time_of_day: 17.6, day_length_minutes: 0.0, latitude_deg: 46.0, north_deg: 215.0, clouds: (coverage: 0.45)))")
        square.ground(s, self.save)
        square.houses(s, self.save)
        square.fountain(s, self.save, (2.4, 0.0, -7.8), -8)
        square.lamps(s, self.save)
        square.plants(s)
        self.things()
        self.used()
        self.around()
        self.person("man", (-0.6, 0, -0.6), 20, "man green")
        self.person("woman", (1.0, 0, -2.6), -30, "woman blue")
        s.write(CONTENTS / "scenes" / "errands.soxscene")


if __name__ == "__main__":
    Square().build()
    palette.write(CONTENTS, palette.used_by([CONTENTS / "scenes" / "errands.soxscene"]), redraw="--scene" not in sys.argv)
