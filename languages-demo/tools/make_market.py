#!/usr/bin/env python3
"""Writes the market of the languages demo: meshes, textures, materials, scene.

    python3 tools/make_market.py            # everything
    python3 tools/make_market.py --scene    # all but the textures

Needs numpy and Pillow, and the people of `make_people.py`. Run it again after
changing a number here or in `../../tools/demo_kit`; what was changed in the
editor is then written over.

The square is the one of the weather demo. `contents/shop.rhai` knows the names
of the camera and of the 3D texts, and where coins rise from the counter.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import castle, market, palette, surfaces, village as v, village_square as square  # noqa: E402
from demo_kit.market import SHELF, STEP  # noqa: E402
from demo_kit.scene import Scene, looking, material, number, place, spin, triple  # noqa: E402
from demo_kit.shapes import materials_of, turn  # noqa: E402
from demo_kit.village_square import WARM  # noqa: E402

CONTENTS = HERE.parent / "contents"
DEMOS = HERE.parent.parent
PLANTS = DEMOS / "weather-demo" / "contents" / "meshes"
# People who are only passing by, with their materials and pictures.
PASSERS_BY = DEMOS / "multiplayer-demo" / "contents"
# Where the camera stands while the shop's window covers the left of the
# screen; `shop.rhai` moves it to the other side for languages that are
# written from right to left.
EYE, LOOKS = (-1.5, 1.72, 6.7), (-1.5, 1.86, 0.0)
GOODS = ["apple", "bread", "cheese", "honey", "rope", "lamp", "map", "potion", "shield", "sword", "boots", "cloak"]


def goods():
    """What the shop sells, by the names it has in `shop.rhai`."""
    lamp = v.mesh()
    lamp.put(v.lantern(), (0, 0.436, 0))
    return {"apple": v.crate(0.56, 0.20, 0.40, seed=1, apples="apples red"), "bread": market.bread(), "cheese": market.cheese(),
            "honey": market.honey(), "rope": market.rope_coil(), "lamp": lamp, "map": market.map_sheet(), "potion": market.potions(),
            "shield": castle.shield("cloth blue"), "sword": market.sword(), "boots": market.boots(), "cloak": market.cloak()}


def writing(s, name, text, at, size, color=(1, 1, 1, 1), outline=0.06, rotation=(0, 0, 0, 1), facing="Camera", font=None):
    more = f', font: "fonts/{font}"' if font else ""
    s.add(name, place(at, rotation), f'world_text: Some((text: "{text}", size: {number(size)}, color: {triple(color)}, '
          f"outline: {number(outline)}, facing: {facing}{more}))")


class Market:
    def __init__(self):
        self.s, self.parts = Scene(), {}

    def save(self, name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        self.parts[name] = mesh.materials()
        return self.parts[name]

    def thing(self, name, mesh, at, yaw=0.0, size=1.0, swap=None):
        """One of the meshes saved; `swap` gives it other materials."""
        swap = swap or {}
        self.s.mesh(name, f"meshes/{mesh}.glb", [swap.get(m, m) for m in self.parts[mesh]], at, yaw, size)

    def person(self, name, mesh, at, yaw=0.0, dress=None, clip="idle"):
        materials = [dress if dress and m == f"{mesh} clothes" else m for m in materials_of(CONTENTS / "meshes" / f"{mesh}.glb")]
        self.s.mesh(name, f"meshes/{mesh}.glb", materials, at, yaw, 1.0, f'animation_player: Some((clip: "{clip}"))')

    # --- The Golden Apple ---

    def shop(self):
        for name, mesh in goods().items():
            self.save(name, mesh)
        self.save("stall", market.stall())
        self.save("sign board", market.sign_board(3.8))
        self.thing("stall", "stall", (0, 0, 0), swap={"awning": "cloth red"})
        self.s.solid("stall solid", (0, 0.5, -0.15), (4.1, 1.0, 1.1))
        self.thing("sign board", "sign board", (0, 2.86, 1.02))
        for name, x, y, z, yaw in (("apple", -1.55, SHELF, 0.16, 4), ("bread", -0.88, SHELF, 0.17, 0), ("cheese", -0.22, SHELF, 0.17, 0), ("honey", 0.44, SHELF, 0.17, 0),
                                   ("map", 1.02, SHELF, 0.16, -4), ("lamp", 1.62, SHELF, 0.12, 20), ("potion", 1.05, STEP, -0.45, 0), ("boots", 1.62, STEP, -0.47, -18),
                                   ("rope", -1.72, 2.12, -1.80, 0), ("shield", -0.66, 1.66, -1.80, 0), ("sword", 0.94, 1.96, -1.76, 0), ("cloak", 1.50, 2.14, -1.80, 0)):
            self.thing(name, name, (x, y, z), yaw)
        self.save("lantern", v.lantern())
        for i, x in enumerate((-1.25, 1.35)):
            self.thing(f"stall lantern {i + 1}", "lantern", (x, 2.56, 0.30))
            self.s.lamp(f"stall light {i + 1}", (x, 2.10, -0.10), WARM, 5.0, 5.0, i == 0)
        self.person("merchant", "merchant", (0.12, 0, -1.16))
        self.person("guard", "guard", (2.5, 0, 0.85), -14)
        self.person("cat", "cat", (-1.28, STEP, -0.46), 12)

    # --- The other stalls ---

    def other_stalls(self):
        for name, mesh in {"jug": market.jug(), "bowls": market.bowls(), "flower pot": market.flower_pot(), "sack": market.sack(), "pumpkin": market.pumpkin(),
                           "cabbage": market.cabbage(), "basket": market.basket(0.27, 0.16), "cloth rolls": market.cloth_rolls(["cloth blue", "cloth red", "canvas", "cloth green", "cloth yellow", "blanket"]),
                           "crate of green apples": v.crate(seed=2, apples="apples green"), "crate of red apples": v.crate(seed=1, apples="apples red"), "barrel": v.barrel(1)}.items():
            self.save(name, mesh)
        self.stall_with("cloth and pots", (-7.0, 0, -4.4), 24, "cloth blue", [
            ("cloth rolls", -1.35, 0, 0.14, 0, {}), ("cloth rolls", -0.55, 1, -0.46, 0, {"cloth blue": "cloth yellow", "cloth yellow": "cloth green", "cloth red": "cloth blue"}),
            ("jug", 0.05, 0, 0.12, 20, {}), ("jug", 0.36, 0, 0.18, 200, {"glazed blue": "clay"}), ("jug", 0.75, 1, -0.45, 30, {"glazed blue": "glazed white"}), ("bowls", 0.78, 0, 0.14, 0, {}),
            ("bowls", 1.22, 0, 0.16, 0, {"glazed white": "glazed blue"}), ("jug", 1.25, 1, -0.42, 150, {}), ("bowls", 1.66, 0, 0.12, 0, {"glazed white": "floor tiles"}), ("jug", 1.65, 1, -0.46, 60, {"glazed blue": "copper"})])
        self.stall_with("greengrocer", (6.6, 0, -3.0), -24, "cloth green", [
            ("crate of green apples", -1.5, 0, 0.14, 0, {}), ("basket", -0.75, 0, 0.16, 0, {}), ("cabbage", -0.86, 0.09, 0.20, 0, {}), ("cabbage", -0.62, 0.09, 0.16, 90, {}), ("cabbage", -0.76, 0.24, 0.12, 200, {}),
            ("pumpkin", -0.12, 0, 0.16, 0, {}), ("pumpkin", 0.26, 0, 0.10, 80, {}), ("crate of red apples", 0.95, 0, 0.14, 3, {}), ("pumpkin", 1.6, 0, 0.16, 40, {}),
            ("cabbage", -1.4, 1, -0.45, 10, {}), ("cabbage", -1.1, 1, -0.42, 70, {}), ("pumpkin", 0.5, 1, -0.46, 130, {}), ("jug", 1.2, 1, -0.45, 20, {"glazed blue": "clay"})])
        self.person("customer", "woman", (-5.6, 0, -2.5), 190, "woman blue")
        self.person("greengrocer", "man", (6.25, 0, -4.1), -20, "man green")

    def stall_with(self, name, at, yaw, color, things):
        at, r = np.array(at, float), turn(yaw)
        self.thing(f"{name} stall", "stall", at, yaw, swap={"awning": color})
        self.s.solid(f"{name} stall solid", at + r @ [0, 0.5, -0.15], (4.1, 1.0, 1.1), yaw)
        for i, (mesh, x, up, z, turned, swap) in enumerate(things):
            y = STEP if up == 1 else SHELF + up
            self.thing(f"{name} {i + 1}", mesh, at + r @ [x, y, z], yaw + turned, swap=swap)
        self.s.lamp(f"{name} light", at + r @ [0, 2.1, -0.1], WARM, 6.0, 5.0)

    # --- What stands on the ground ---

    def around(self):
        spots = [("sack", -2.42, 0.35, 0, {}), ("sack", -2.55, 0.92, 70, {"grain": "crumb"}), ("barrel", -2.62, -0.45, 20, {}), ("flower pot", -1.72, 0.86, 0, {}),
                 ("flower pot", 1.85, 0.84, 120, {"petals": "petals yellow"}), ("crate of green apples", 2.45, -0.35, 80, {}), ("pumpkin", -2.05, 0.95, 40, {}),
                 ("barrel", 4.05, -2.6, 0, {}), ("sack", 4.0, -1.95, 30, {}), ("flower pot", 8.6, -1.1, 60, {"petals": "petals white"}), ("flower pot", 4.6, -1.5, 200, {}),
                 ("flower pot", -4.75, -4.3, 10, {"petals": "petals yellow"}), ("sack", -9.0, -2.3, 10, {}), ("barrel", -4.4, -5.2, 60, {})]
        for i, (mesh, x, z, yaw, swap) in enumerate(spots):
            self.thing(f"{mesh} {i + 1}", mesh, (x, 0, z), yaw, swap=swap)

    def build(self):
        s = self.s
        for folder, names in ((PLANTS, ("grass", "pine", "broadleaf")), (PASSERS_BY / "meshes", ("man", "woman"))):
            for name in names:
                shutil.copy(folder / f"{name}.glb", CONTENTS / "meshes")
        s.add("camera", place(EYE, looking(EYE, LOOKS)),
              "camera3d: Some((active: true, fov_y_radians: 0.9, z_near: 0.05, z_far: 1500.0, clear_color: (0.5, 0.6, 0.7, 1.0)))")
        s.add("sun", "directional_light: Some((direction: (-0.5, -0.8, -0.4), color: (1.0, 0.93, 0.82), intensity: 3.0, cast_shadows: true))")
        s.add("sky", place(), "dynamic_sky: Some((time_of_day: 16.6, day_length_minutes: 0.0, latitude_deg: 46.0, north_deg: 215.0, clouds: (coverage: 0.4)))")
        square.ground(s, self.save)
        square.houses(s, self.save)
        square.fountain(s, self.save, (-3.4, 0.0, -7.6), 8)
        square.lamps(s, self.save)
        square.plants(s)
        self.shop()
        self.other_stalls()
        self.around()
        writing(s, "sign", "@sign.shop", (0, 2.86, 1.075), 0.42, (1.0, 0.66, 0.2, 1.0), 0.0, facing="Fixed", font="title.ttf")
        writing(s, "merchant name", "@who.merchant", (0.12, 2.10, -1.10), 0.2)
        writing(s, "guard name", "@who.guard", (2.74, 2.12, 0.85), 0.2)
        writing(s, "cat name", "@who.cat", (-1.28, STEP + 0.54, -0.40), 0.17)
        writing(s, "floor writing", "@sign.floor", (0, 0.02, 2.3), 0.55, (0.95, 0.92, 0.84, 0.9), 0.0, spin(0, -90), "Fixed")
        s.write(CONTENTS / "scenes" / "market.soxscene")


def own_materials():
    """The map, and the people of another demo."""
    out = CONTENTS / "materials"
    out.mkdir(exist_ok=True)
    surfaces.treasure_map(CONTENTS / "textures" / "map.jpg")
    material(out, "map", rough=0.85, double_sided="true", base_color_texture='Some("textures/map.jpg")')
    for body, dress in (("man", "man green"), ("woman", "woman blue")):
        for name in {dress if m == f"{body} clothes" else m for m in materials_of(CONTENTS / "meshes" / f"{body}.glb")}:
            shutil.copy(PASSERS_BY / "materials" / f"{name}.soxmaterial", out)
            for picture in PASSERS_BY.glob(f"textures/{name}*.*"):
                shutil.copy(picture, CONTENTS / "textures")


if __name__ == "__main__":
    (CONTENTS / "meshes").mkdir(exist_ok=True)
    (CONTENTS / "textures").mkdir(exist_ok=True)
    Market().build()
    own_materials()
    palette.write(CONTENTS, palette.used_by([CONTENTS / "scenes" / "market.soxscene"]), redraw="--scene" not in sys.argv)
