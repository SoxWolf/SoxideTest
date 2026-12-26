#!/usr/bin/env python3
"""Writes the demo's materials, ball, screen pattern and three scenes.

    python3 tools/make_scenes.py

Needs numpy and Pillow. Undoes what was changed in the scenes with the editor.
`contents/meshes/broadleaf.glb` is the tree of the foliage demo.
"""
import colorsys
import json
import math
import random
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

CONTENTS = Path(__file__).resolve().parent.parent / "contents"
STILL = (0.0, 0.0, 0.0, 1.0)


# --- Scene files --------------------------------------------------------------

def ron(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (tuple, list)):
        return "(" + ", ".join(ron(v) for v in value) + ")"
    if isinstance(value, float):
        return repr(round(value, 5) + 0.0)
    return str(value)


def turn(x=0.0, y=0.0, z=0.0):
    """Quaternion of the turns about X, then Y, then Z, in degrees."""
    q = STILL
    for axis, angle in ((0, x), (1, y), (2, z)):
        s, c = math.sin(math.radians(angle) / 2), math.cos(math.radians(angle) / 2)
        a = [s if i == axis else 0.0 for i in range(3)] + [c]
        q = product(a, q)
    return tuple(q)


def product(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw,
            aw * bw - ax * bx - ay * by - az * bz)


def facing(direction):
    """Turn that points local -Z along `direction`."""
    x, y, z = direction
    flat = math.hypot(x, z)
    yaw = math.degrees(math.atan2(-x, -z)) if flat > 1e-9 else 0.0
    return turn(x=math.degrees(math.atan2(y, flat)), y=yaw)


def placed(at, rotation=STILL, scale=(1.0, 1.0, 1.0)):
    at, scale = tuple(map(float, at)), tuple(map(float, scale))
    return f"Some((transform: (translation: {ron(at)}, rotation: {ron(rotation)}, scale: {ron(scale)})))"


def mesh(material=None, path=None):
    parts = [f'mesh_path: Some("meshes/{path}.glb")'] if path else []
    if material:
        parts.append(f'materials: [Some("materials/{material}.soxmaterial")]')
    return f"Some(({', '.join(parts)}))"


def entity(name, children=(), **slots):
    fields = [f'name: "{name}"'] + [f"{k}: {v}" for k, v in slots.items()]
    if children:
        fields.append(f"children: [{', '.join(children)}]")
    return f"({', '.join(fields)})"


class Scene:
    def __init__(self, eye, toward, sky=None):
        self.entities = []
        self.add("camera",
                 scene_entity=placed(eye, facing(np.subtract(toward, eye))),
                 camera3d="Some((active: true, fov_y_radians: 1.0, z_near: 0.05, z_far: 1500.0,"
                          " clear_color: (0.0, 0.0, 0.0, 1.0)))")
        self.add("ambient", ambient_light="Some((color: (1.0, 1.0, 1.0), intensity: 0.0))")
        if sky:
            self.add("sun", directional_light="Some((direction: (0.6, -0.6, -0.2), color: (1.0, 0.95, 0.85),"
                                              " intensity: 3.0, cast_shadows: true))")
            self.add("sky", scene_entity=placed((0, 0, 0)), dynamic_sky=f"Some(({sky}))")
        else:
            # A scene without any sun is given one, to be seen at all.
            self.add("no sun", directional_light="Some((direction: (0.0, -1.0, 0.0), color: (0.0, 0.0, 0.0),"
                                                 " intensity: 0.0, cast_shadows: false))")

    def add(self, name, children=(), **slots):
        self.entities.append(entity(name, children, **slots))

    def block(self, name, low, high, material):
        low, high = np.minimum(low, high), np.maximum(low, high)
        self.add(name, scene_entity=placed((low + high) / 2, scale=high - low), mesh3d=mesh(material))

    def ball(self, name, at, size, material):
        self.add(name, scene_entity=placed(at, scale=(size,) * 3), mesh3d=mesh(material, "ball"))

    def write(self, name):
        lines = [f"        (\n            overrides: {e},\n        ),\n" for e in self.entities]
        text = "(\n    instances: [\n" + "".join(lines) + "    ],\n)\n"
        (CONTENTS / "scenes" / f"{name}.soxscene").write_text(text, newline="\n")
        print(name, len(self.entities), "entities")


# --- Materials, ball, pattern ---------------------------------------------------

def material(name, color, roughness=0.9, metallic=0.0, glow=None, **more):
    fields = [f"base_color: {ron((*map(float, color), 1.0))}", f"metallic: {metallic}", f"roughness: {roughness}"]
    if glow:
        fields.append(f"emissive: {ron(tuple(map(float, glow)))}")
    fields += [f"{k}: {v}" for k, v in more.items()]
    text = "(\n" + "".join(f"    {f},\n" for f in fields) + ")\n"
    (CONTENTS / "materials" / f"{name}.soxmaterial").write_text(text, newline="\n")


def lattice(size=512, cells=4):
    """Eight-pointed stars cut out of a board, tileable."""
    big = size * 2
    picture = Image.new("RGBA", (big, big), (206, 172, 128, 255))
    draw = ImageDraw.Draw(picture)
    step = big / cells
    for row in range(cells):
        for column in range(cells):
            x, y = (column + 0.5) * step, (row + 0.5) * step
            star = []
            for i in range(16):
                reach = step * (0.44 if i % 2 == 0 else 0.31)
                angle = math.pi * i / 8
                star.append((x + reach * math.cos(angle), y + reach * math.sin(angle)))
            draw.polygon(star, fill=(206, 172, 128, 0))
    for row in range(cells + 1):
        for column in range(cells + 1):
            x, y, r = column * step, row * step, step * 0.13
            draw.ellipse((x - r, y - r, x + r, y + r), fill=(206, 172, 128, 0))
    picture.resize((size, size), Image.LANCZOS).save(CONTENTS / "textures" / "lattice.png")


def ball(rings=32, sides=64):
    points, uvs, faces = [], [], []
    for r in range(rings + 1):
        polar = math.pi * r / rings
        for s in range(sides + 1):
            around = 2 * math.pi * s / sides
            points.append((math.sin(polar) * math.cos(around), math.cos(polar), math.sin(polar) * math.sin(around)))
            uvs.append((s / sides, r / rings))
    for r in range(rings):
        for s in range(sides):
            a = r * (sides + 1) + s
            b = a + sides + 1
            faces += [a, a + 1, b, a + 1, b + 1, b]
    arrays = [(np.array(points, "<f4") / 2, "VEC3", 5126, 34962), (np.array(points, "<f4"), "VEC3", 5126, 34962),
              (np.array(uvs, "<f4"), "VEC2", 5126, 34962), (np.array(faces, "<u4"), "SCALAR", 5125, 34963)]
    blob, views, accessors = b"", [], []
    for array, kind, component, target in arrays:
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": array.nbytes, "target": target})
        accessors.append({"bufferView": len(views) - 1, "componentType": component, "count": len(array), "type": kind})
        blob += array.tobytes()
    accessors[0] |= {"min": [-0.5] * 3, "max": [0.5] * 3}
    gltf = {"asset": {"version": "2.0", "generator": "make_scenes.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"name": "ball", "mesh": 0}], "accessors": accessors, "bufferViews": views,
            "meshes": [{"name": "ball", "primitives": [
                {"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3}]}],
            "buffers": [{"byteLength": len(blob)}]}
    text = json.dumps(gltf, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(CONTENTS / "meshes" / "ball.glb", "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)))
        f.write(struct.pack("<II", len(text), 0x4E4F534A) + text)
        f.write(struct.pack("<II", len(blob), 0x004E4942) + blob)


CLOTHS = {"red": (0.85, 0.05, 0.03), "yellow": (0.9, 0.55, 0.03), "green": (0.05, 0.55, 0.1), "blue": (0.04, 0.15, 0.8)}
LAMPS = 12


def materials():
    material("plaster", (0.86, 0.84, 0.8))
    material("stone", (0.62, 0.58, 0.52), 0.8)
    material("grass", (0.16, 0.26, 0.08), 0.95)
    material("marble", (0.5, 0.48, 0.46), 0.06)
    material("wet street", (0.045, 0.047, 0.055), 0.08)
    material("wall", (0.34, 0.27, 0.23), 0.85)
    material("wood", (0.3, 0.17, 0.09), 0.7)
    material("awning", (0.7, 0.66, 0.6), 0.9)
    material("studio floor", (0.07, 0.07, 0.08), 0.09)
    material("backdrop", (0.55, 0.55, 0.57), 0.9)
    material("mirror", (0.95, 0.95, 0.96), 0.02, 1.0)
    material("steel", (0.75, 0.76, 0.78), 0.2, 1.0)
    material("gold", (1.0, 0.72, 0.3), 0.28, 1.0)
    material("porcelain", (0.85, 0.85, 0.83), 0.08)
    material("clay", (0.75, 0.33, 0.2), 0.9)
    material("lattice", (1, 1, 1), 0.8, blend_mode="Mask", triplanar_scale=0.5,
             base_color_texture='Some("textures/lattice.png")')
    for name, color in CLOTHS.items():
        material(f"cloth {name}", color, 0.95)
    for i in range(LAMPS):
        material(f"lamp {i}", (0.02, 0.02, 0.02), 1.0, glow=[7 * c for c in lamp_color(i)])


def lamp_color(i):
    """From candle to lantern colours, never quite saturated."""
    if i < 5:
        return (1.0, 0.5 + 0.05 * i, 0.16 + 0.05 * i)
    return colorsys.hsv_to_rgb((i - 5) / (LAMPS - 5), 0.8, 1.0)


# --- 1: a hall that only the sun lights -------------------------------------------

BAY = 6.0
BAYS = 18
HALF = 5.0
HIGH = 7.0


def hall():
    s = Scene((3.2, 1.9, 4.5), (-0.8, 2.0, -12.0), "time_of_day: 9.4, day_length_minutes: 0.0, clouds: (coverage: 0.25)")
    far = -BAY * BAYS
    s.block("lawn", (-160, -1.0, -260), (160, -0.05, 140), "grass")
    s.block("floor", (-HALF - 0.8, -0.6, far), (HALF + 0.4, 0.0, 0.0), "marble")
    s.block("court", (-14, -0.6, 0.0), (14, -0.01, 24.0), "stone")
    s.block("roof", (-HALF - 0.8, HIGH, far), (HALF + 0.4, HIGH + 0.5, 0.0), "plaster")
    s.block("long wall", (-HALF - 0.8, 0.0, far), (-HALF - 0.4, HIGH, 0.0), "plaster")
    s.block("end wall", (-HALF - 0.8, 0.0, far - 0.4), (HALF + 0.4, HIGH, far), "plaster")
    s.block("beam", (HALF - 0.4, HIGH - 1.2, far), (HALF + 0.4, HIGH, 0.0), "plaster")
    for i in range(BAYS + 1):
        z = -BAY * i
        s.block(f"pillar {i}", (HALF - 0.4, 0.0, z - 0.45), (HALF + 0.4, HIGH - 1.2, z + 0.45), "plaster")
        s.block(f"pilaster {i}", (-HALF - 0.4, 0.0, z - 0.45), (-HALF - 0.1, HIGH, z + 0.45), "plaster")
    for i in range(BAYS):
        z = -BAY * (i + 0.5)
        if i % 3 == 1:
            s.block(f"screen {i}", (HALF - 0.03, 0.0, z - BAY / 2 + 0.45), (HALF + 0.03, HIGH - 1.2, z + BAY / 2 - 0.45),
                    "lattice")
        else:
            cloth = list(CLOTHS)[i % len(CLOTHS)]
            s.block(f"banner {i}", (-HALF - 0.36, 0.7, z - 1.6), (-HALF - 0.3, 5.6, z + 1.6), f"cloth {cloth}")
    s.ball("mirror ball", (-1.6, 1.2, -9.0), 2.4, "mirror")
    s.ball("gold ball", (1.9, 0.7, -14.0), 1.4, "gold")
    s.ball("clay ball", (-2.6, 0.6, -20.0), 1.2, "clay")
    # The trees let the sun through their leaves, onto the court and the hall.
    for i, (x, z, size, spin) in enumerate([(9.0, 9.5, 1.15, 20), (-9.5, 12.0, 1.0, 130), (12.0, -8.5, 1.25, 250),
                                            (12.5, -33.0, 1.2, 70), (12.0, -57.0, 1.3, 190)]):
        s.add(f"tree {i}", scene_entity=placed((x, -0.05, z), turn(y=spin), (size,) * 3),
              mesh3d=mesh(path="broadleaf"))
    s.write("hall")


# --- 2: a market that only lanterns light --------------------------------------------

STALLS = 15
STREET = 9.0


def market():
    rng = random.Random(4)
    s = Scene((0.0, 2.1, 7.0), (0.0, 2.6, -20.0), "time_of_day: 22.5, day_length_minutes: 0.0, clouds: (coverage: 0.2)")
    far = -STALLS * 6.0 - 6.0
    s.block("street", (-STREET, -0.5, far), (STREET, 0.0, 14.0), "wet street")
    for side in (-1, 1):
        name = "left" if side < 0 else "right"
        z = 14.0
        while z > far:
            long, high = rng.uniform(5, 9), rng.uniform(7, 12)
            s.block(f"house {name} {-z:.0f}", (side * STREET, 0.0, max(z - long, far)), (side * (STREET + 1), high, z), "wall")
            z -= long
    s.block("last house", (-STREET, 0.0, far - 1.0), (STREET, 11.0, far), "wall")
    s.block("first house", (-STREET, 0.0, 14.0), (STREET, 9.0, 15.0), "wall")
    lamps = 0

    def lamp(at, size, reach, light, sort):
        nonlocal lamps
        lamps += 1
        color = lamp_color(sort)
        return entity(f"lamp {lamps}", scene_entity=placed(at, scale=(size,) * 3), mesh3d=mesh(f"lamp {sort}", "ball"),
                      point_light=f"Some((color: {ron(color)}, intensity: {light}, range: {reach}, cast_shadows: true,"
                                  f" source_radius: {size / 2 * 1.05:.3f}))")

    for i in range(STALLS):
        for side in (-1, 1):
            z = -6.0 * i - 1.0
            x = side * 6.6
            name = f"{'left' if side < 0 else 'right'} {i}"
            cloth = rng.choice([*(f"cloth {c}" for c in CLOTHS), "awning"])
            s.block(f"counter {name}", (x - 1.0, 0.0, z - 1.8), (x + 1.0, 0.95, z + 1.8), "wood")
            s.add(f"roof {name}", scene_entity=placed((x, 2.75, z), turn(z=side * 14.0), (3.0, 0.05, 4.2)),
                  mesh3d=mesh(cloth))
            for dz in (-1.9, 1.9):
                s.block(f"post {name} {dz}", (x - side * 1.3 - 0.05, 0.0, z + dz - 0.05),
                        (x - side * 1.3 + 0.05, 2.45, z + dz + 0.05), "wood")
            for k in range(5):
                size = rng.uniform(0.22, 0.42)
                s.ball(f"ware {name} {k}", (x + rng.uniform(-0.6, 0.6), 0.95 + size / 2, z - 1.4 + 0.7 * k), size,
                       rng.choice(["clay", "porcelain", "gold", "steel"]))
            row = [lamp((-side * 1.32, -0.45, -1.8 + 0.36 * k), 0.08, 3.6, 0.9, rng.randrange(LAMPS)) for k in range(11)]
            s.add(f"row {name}", row, scene_entity=placed((x, 2.75, z)))
    # Strings across the street, each hanging from its middle so that it can sway.
    for i in range(STALLS * 4):
        z = -1.5 * i + 3.0
        width, sag = 2 * STREET - 0.4, 1.3
        sort = rng.randrange(LAMPS)
        string = []
        for k in range(27):
            u = (k + 0.5) / 27 * 2 - 1
            string.append(lamp((u * width / 2, -sag * (1 - u * u), 0.0), 0.09, 5.0, 1.3,
                               sort if k % 2 else rng.randrange(5)))
        s.add(f"string {i}", string, scene_entity=placed((0.0, 6.0 + 0.5 * math.sin(i * 1.7), z)))
    # Swarms that circle over the street.
    for i in range(6):
        swarm = []
        for k in range(24):
            angle = 2 * math.pi * k / 24
            r = 1.6 + 0.7 * math.sin(3 * angle)
            swarm.append(lamp((r * math.cos(angle), 0.35 * math.sin(5 * angle), r * math.sin(angle)), 0.06, 3.6, 1.0,
                              5 + (i * 2 + k // 6) % (LAMPS - 5)))
        s.add(f"swarm {i}", swarm, scene_entity=placed((2.2 * (-1) ** i, 1.5, -8.0 - 14.0 * i)))
    print(lamps, "lamps")
    s.write("market")


# --- 3: a studio that only rectangles light ----------------------------------------------

def panel(s, name, at, toward, width, height, color, light, reach, two_sided=False):
    """A light with the glowing board that is seen in its place, on one arm. The
    board is as bright as a surface of that size giving that light."""
    material(f"{name} glow", (0.02, 0.02, 0.02), 1.0, glow=[c * light / (width * height) for c in color])
    glow = entity(f"{name} panel", scene_entity=placed((0, 0, 0.0 if two_sided else 0.02), scale=(width, height, 0.02)),
                  mesh3d=mesh(f"{name} glow"))
    lamp = entity(f"{name} light", scene_entity=placed((0, 0, 0)),
                  rect_light=f"Some((color: {ron(color)}, intensity: {light}, range: {reach}, width: {width},"
                             f" height: {height}, two_sided: {str(two_sided).lower()}, cast_shadows: true))")
    s.add(name, [glow, lamp], scene_entity=placed(at, facing(np.subtract(toward, at))))


def studio():
    s = Scene((0.0, 1.9, 8.4), (0.0, 1.35, 0.0))
    s.block("floor", (-9, -0.4, -7), (9, 0.0, 10), "studio floor")
    s.block("backdrop", (-9, 0.0, -7.3), (9, 6.5, -7.0), "backdrop")
    s.block("left wall", (-9.3, 0.0, -7.3), (-9.0, 6.5, 10), "backdrop")
    s.block("right wall", (9.0, 0.0, -7.3), (9.3, 6.5, 10), "backdrop")
    s.block("rear wall", (-9.3, 0.0, 10.0), (9.3, 6.5, 10.3), "backdrop")
    s.block("ceiling", (-9.3, 6.5, -7.3), (9.3, 6.8, 10.3), "backdrop")
    for i, sort in enumerate(["clay", "steel", "porcelain", "gold", "mirror"]):
        x, z = -4.4 + 2.2 * i, -0.9 * math.cos((i - 2) * 0.8)
        s.block(f"stand {i}", (x - 0.55, 0.0, z - 0.55), (x + 0.55, 0.6, z + 0.55), "backdrop")
        s.ball(f"{sort} ball", (x, 1.25, z), 1.3, sort)
    for i in range(9):
        x = -5.6 + 1.4 * i
        s.block(f"slat {i}", (x - 0.06, 0.0, -4.06), (x + 0.06, 3.2, -3.94), "wood")
    panel(s, "softbox", (-3.6, 4.6, 4.2), (0.0, 0.8, -0.5), 2.6, 1.6, (1.0, 0.93, 0.84), 130.0, 26.0)
    panel(s, "neon left", (-7.6, 1.7, -2.0), (0.0, 1.2, 0.0), 0.16, 3.0, (0.1, 0.75, 1.0), 10.0, 14.0, two_sided=True)
    panel(s, "neon right", (7.6, 1.7, -2.0), (0.0, 1.2, 0.0), 0.16, 3.0, (1.0, 0.12, 0.55), 10.0, 14.0, two_sided=True)
    panel(s, "low strip", (0.0, 0.35, -6.4), (0.0, 0.75, 0.0), 6.0, 0.2, (1.0, 0.5, 0.12), 12.0, 12.0)
    s.write("studio")


if __name__ == "__main__":
    for folder in ("materials", "meshes", "scenes", "textures"):
        (CONTENTS / folder).mkdir(parents=True, exist_ok=True)
    materials()
    lattice()
    ball()
    hall()
    market()
    studio()
