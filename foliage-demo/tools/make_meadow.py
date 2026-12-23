#!/usr/bin/env python3
"""Writes the demo's plants, ground, textures and scene.

    python3 tools/make_meadow.py            # meshes and textures
    python3 tools/make_meadow.py --scene    # the scene too: undoes what was painted

Needs numpy and Pillow. The plants are made of numbers: change them and run it
again to get other plants.
"""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CONTENTS = Path(__file__).resolve().parent.parent / "contents"
UP = np.array([0.0, 1.0, 0.0])


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def height(x, z):
    """Level where things are built, hills around."""
    far = np.clip((np.hypot(x, z) - 14.0) / 26.0, 0.0, 1.0)
    far = far * far * (3 - 2 * far)
    hills = 1.6 * np.sin(x * 0.07 + 1.0) * np.cos(z * 0.06) + 0.7 * np.sin(x * 0.15 - z * 0.11)
    return far * (hills + 1.2)


class Mesh:
    """Triangles by material. A material is (color, roughness, picture, cutout)."""

    def __init__(self, materials):
        self.materials = materials
        self.parts = [([], [], [], []) for _ in materials]

    def vertex(self, slot, at, normal, uv):
        P, N, T, _ = self.parts[slot]
        P.append(at)
        N.append(unit(normal))
        T.append(uv)
        return len(P) - 1

    def faces(self, slot, *corners):
        self.parts[slot][3].extend(corners)

    def tube(self, slot, path, sides, wraps=1.0):
        """A tapered tube along `path`, points with radii."""
        first, long = len(self.parts[slot][0]), 0.0
        for i, (at, radius) in enumerate(path):
            before, after = path[max(i - 1, 0)][0], path[min(i + 1, len(path) - 1)][0]
            along = unit(np.subtract(after, before))
            u = unit(np.cross(along, [0.0, 0.0, 1.0] if abs(along[2]) < 0.9 else [1.0, 0.0, 0.0]))
            v = np.cross(along, u)
            if i:
                long += np.linalg.norm(np.subtract(at, path[i - 1][0]))
            for s in range(sides + 1):
                a = 2 * np.pi * s / sides
                out = u * np.cos(a) + v * np.sin(a)
                self.vertex(slot, at + out * radius, out, (wraps * s / sides, long * 0.8))
        for i in range(len(path) - 1):
            for s in range(sides):
                a = first + i * (sides + 1) + s
                b = a + sides + 1
                self.faces(slot, a, a + 1, b, a + 1, b + 1, b)

    def card(self, slot, at, out, spin, size, normal, bend=0.15):
        """A leaf card with its stem at `at`, growing along `out`."""
        out = unit(out)
        side = unit(np.cross(out, [0.3, 0.9, 0.2] if abs(out[1]) < 0.8 else [1.0, 0.1, 0.2]))
        face = np.cross(side, out)
        side = side * np.cos(spin) + face * np.sin(spin)
        face = np.cross(side, out)
        tip = at + out * size + face * size * bend
        v = [self.vertex(slot, at - side * size / 2, normal, (0, 1)),
             self.vertex(slot, at + side * size / 2, normal, (1, 1)),
             self.vertex(slot, tip + side * size / 2, normal, (1, 0)),
             self.vertex(slot, tip - side * size / 2, normal, (0, 0))]
        self.faces(slot, v[0], v[1], v[2], v[0], v[2], v[3])

    def write(self, name):
        blob, views, accessors, images = bytearray(), [], [], []

        def view(data, target=None):
            while len(blob) % 4:
                blob.append(0)
            views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)})
            if target:
                views[-1]["target"] = target
            blob.extend(data)
            return len(views) - 1

        def put(rows, kind, component, dtype, target, bounds=False):
            array = np.array(rows, dtype)
            item = {"bufferView": view(array.tobytes(), target), "componentType": component,
                    "count": len(array), "type": kind}
            if bounds:
                item["min"], item["max"] = array.min(0).tolist(), array.max(0).tolist()
            accessors.append(item)
            return len(accessors) - 1

        materials, primitives = [], []
        for (color, rough, picture, cutout), (P, N, T, I) in zip(self.materials, self.parts):
            surface = {"baseColorFactor": [*color, 1.0], "metallicFactor": 0.0, "roughnessFactor": rough}
            if picture is not None:
                png = io.BytesIO()
                picture.save(png, "PNG")
                images.append({"bufferView": view(png.getvalue()), "mimeType": "image/png"})
                surface["baseColorTexture"] = {"index": len(images) - 1}
            material = {"pbrMetallicRoughness": surface}
            if cutout:
                material |= {"alphaMode": "MASK", "alphaCutoff": 0.4, "doubleSided": True}
            materials.append(material)
            primitives.append({"material": len(materials) - 1, "attributes": {
                "POSITION": put(P, "VEC3", 5126, "<f4", 34962, True),
                "NORMAL": put(N, "VEC3", 5126, "<f4", 34962),
                "TEXCOORD_0": put(T, "VEC2", 5126, "<f4", 34962),
            }, "indices": put(I, "SCALAR", 5125, "<u4", 34963)})
        gltf = {
            "asset": {"version": "2.0", "generator": "make_meadow.py"},
            "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": name, "mesh": 0}],
            "meshes": [{"name": name, "primitives": primitives}],
            "materials": materials, "accessors": accessors, "bufferViews": views,
            "buffers": [{"byteLength": len(blob)}],
        }
        if images:
            gltf |= {"images": images, "textures": [{"source": i} for i in range(len(images))]}
        while len(blob) % 4:
            blob.append(0)
        text = json.dumps(gltf, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        with open(CONTENTS / "meshes" / f"{name}.glb", "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)))
            f.write(struct.pack("<II", len(text), 0x4E4F534A) + text)
            f.write(struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))
        print(name, sum(len(p[3]) for p in self.parts) // 3, "triangles")


# --- Pictures ---------------------------------------------------------------

def bleed(picture, color):
    """Colour under the clear parts too, or the edges of leaves turn dark."""
    a = np.asarray(picture).copy()
    clear = a[..., 3] == 0
    a[clear, :3] = color
    return Image.fromarray(a)


def leaf_shape(draw, foot, angle, long, wide, color, vein):
    t = np.linspace(0, 1, 14)
    half = wide * np.sin(np.pi * t ** 0.8)
    d = np.array([np.sin(angle), -np.cos(angle)])
    n = np.array([-d[1], d[0]])
    mid = np.array(foot) + np.outer(t * long, d)
    outline = [*map(tuple, mid + np.outer(half, n)), *map(tuple, (mid - np.outer(half, n))[::-1])]
    draw.polygon(outline, fill=color)
    draw.line([*map(tuple, mid)], fill=vein, width=3)


def twig(seed, base, pairs, wide):
    rng, n = np.random.default_rng(seed), 512
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.line([(n / 2, n), (n / 2, n * 0.25)], fill=(84, 66, 40, 255), width=6)
    for i in range(pairs):
        up = i / pairs
        for side in (-1, 1):
            tone = rng.uniform(0.75, 1.15)
            color = tuple(int(min(255, c * tone)) for c in base) + (255,)
            vein = tuple(int(min(255, c * tone * 1.25)) for c in base) + (255,)
            leaf_shape(draw, (n / 2, n * (0.97 - 0.7 * up)), side * rng.uniform(0.85, 1.25),
                       n * (0.45 - 0.17 * up), n * wide, color, vein)
    leaf_shape(draw, (n / 2, n * 0.33), 0.0, n * 0.32, n * wide, (*base, 255), (*base, 255))
    return bleed(im.resize((256, 256), Image.LANCZOS), base)


def needles():
    rng, n = np.random.default_rng(5), 512
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.line([(n / 2, n), (n / 2, n * 0.05)], fill=(80, 60, 38, 255), width=7)
    for i in range(150):
        up = i / 150
        for side in (-1, 1):
            tone = rng.uniform(0.7, 1.2)
            color = tuple(int(c * tone) for c in (42, 78, 44)) + (255,)
            foot = np.array([n / 2, n * (0.98 - 0.9 * up)])
            a = side * rng.uniform(0.7, 1.1)
            end = foot + np.array([np.sin(a), -np.cos(a)]) * n * 0.44 * (1 - 0.75 * up) * rng.uniform(0.8, 1.05)
            draw.line([tuple(foot), tuple(end)], fill=color, width=6)
    return bleed(im.resize((256, 256), Image.LANCZOS), (42, 78, 44))


def noise(n, seed, cells):
    rng, out = np.random.default_rng(seed), np.zeros((n, n))
    for k, amount in cells:
        grid = Image.fromarray(np.uint8(rng.integers(0, 256, (k, k))))
        tiled = Image.new("L", (3 * k, 3 * k))
        for x in range(3):
            for y in range(3):
                tiled.paste(grid, (x * k, y * k))
        big = np.asarray(tiled.resize((3 * n, 3 * n), Image.BICUBIC), float)[n:2 * n, n:2 * n]
        out += amount * (big / 127.5 - 1)
    return out


def shaded(color, field):
    rgb = np.clip(np.array(color)[None, None] * (1 + field[..., None]), 0, 255)
    return Image.fromarray(np.uint8(rgb))


def bark(color, seed):
    n = 256
    field = noise(n, seed, [(6, 0.12), (24, 0.12)])
    x = np.arange(n)[None] / n
    ridges = np.abs(np.sin(np.pi * 9 * x + 3 * noise(n, seed + 1, [(5, 0.5), (12, 0.25)])))
    return shaded(color, field + 0.55 * (ridges ** 0.6 - 0.75))


def bricks(size, courses, per_course, seed):
    """Running bond: every course is moved by half a brick."""
    w, h = size
    n = max(size)
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w]
    row = y * courses // h
    along = x * per_course / w + 0.5 * (row % 2)
    col = along.astype(int) % per_course
    tone = rng.normal(0, 0.13, (courses, per_course))[row, col]
    grain = noise(n, seed, [(12, 0.1), (90, 0.16)])[:h, :w]
    from_edge_x = np.minimum(along % 1, 1 - along % 1) * w / per_course
    from_edge_y = np.minimum(y % (h / courses), h / courses - y % (h / courses))
    joint = np.clip(np.minimum(from_edge_x, from_edge_y) + 6 * grain - 1.5, 0, 1)[..., None]
    brick = np.array((158, 82, 58)) * (1 + tone + grain)[..., None]
    mortar = np.array((168, 160, 146)) * (0.9 + grain)[..., None]
    return Image.fromarray(np.uint8(np.clip(mortar + (brick - mortar) * joint, 0, 255)))


def boards(n, count, color, seed, frame):
    """Planks side by side, with a frame round them for the crates."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n]
    fibre = noise(n, seed, [(5, 0.5), (11, 0.3)])

    def planks(across, along, k):
        i = np.minimum(across * k // n, k - 1)
        tone = rng.normal(0, 0.09, k)[i]
        rings = np.sin(across * 0.35 + 9 * fibre + 5 * tone * along / n)
        gap = np.minimum(across % (n / k), n / k - across % (n / k))
        return (1 + tone + 0.09 * rings + 0.1 * fibre) * np.clip(0.35 + gap / 4, 0.35, 1)

    wood = planks(y, x, count)
    if frame:
        rim = n // 8
        upright = (x < rim) | (x >= n - rim)
        level = (y < rim) | (y >= n - rim)
        edge = np.minimum(np.minimum(x, n - 1 - x), np.minimum(y, n - 1 - y))
        bar = 1.12 * planks(x, y, 8) * upright + 1.12 * planks(y, x, 8) * (level & ~upright)
        wood = np.where(upright | level, bar, wood) * np.where((edge >= rim) & (edge < rim + 6), 0.55, 1.0)
    return shaded(color, wood - 1)


def textures():
    folder = CONTENTS / "textures"
    folder.mkdir(exist_ok=True)
    bricks((1024, 740), 32, 15, 81).save(folder / "brick.png")
    bricks((1024, 256), 11, 15, 83).save(folder / "brick_low.png")
    boards(512, 5, (150, 108, 66), 85, True).save(folder / "crate.png")
    boards(512, 9, (124, 84, 52), 87, False).save(folder / "boards.png")


def blade_picture(root, tip):
    t = np.linspace(1, 0, 64)[:, None, None]
    rgb = np.array(tip) * t ** 0.9 + np.array(root) * (1 - t ** 0.9)
    return Image.fromarray(np.uint8(np.broadcast_to(rgb, (64, 8, 3))))


# --- Plants -----------------------------------------------------------------

def blade(m, slot, foot, turn, tall, lean, wide, rings=4):
    side = np.array([np.cos(turn), 0.0, np.sin(turn)])
    front = np.array([-side[2], 0.0, side[0]])
    rows = []
    for i in range(rings):
        t = i / rings
        mid = foot + UP * tall * t + front * lean * t * t
        w = wide * (1 - t ** 2.2)
        n = front + UP * 0.6
        rows.append((m.vertex(slot, mid - side * w, n - side * 0.5, (0, 1 - t)),
                     m.vertex(slot, mid + side * w, n + side * 0.5, (1, 1 - t))))
    tip = m.vertex(slot, foot + UP * tall * 0.97 + front * lean, front + UP * 0.6, (0.5, 0.0))
    for (a, b), (c, d) in zip(rows, rows[1:]):
        m.faces(slot, a, b, d, a, d, c)
    m.faces(slot, *rows[-1], tip)


def grass(name, blades, tall, spread, root, tip, seed):
    rng = np.random.default_rng(seed)
    m = Mesh([((1, 1, 1), 0.85, blade_picture(root, tip), True)])
    for _ in range(blades):
        a, r = rng.uniform(0, 2 * np.pi), spread * np.sqrt(rng.random())
        h = rng.uniform(*tall)
        blade(m, 0, np.array([np.cos(a) * r, -0.02, np.sin(a) * r]), rng.uniform(0, 2 * np.pi),
              h, h * rng.uniform(0.1, 0.6), rng.uniform(0.006, 0.011))
    m.write(name)


def flowers():
    rng = np.random.default_rng(8)
    m = Mesh([((1, 1, 1), 0.85, blade_picture((40, 66, 22), (96, 134, 52)), True),
              ((0.93, 0.9, 0.82), 0.6, None, True), ((0.85, 0.6, 0.08), 0.8, None, False)])
    for _ in range(5):
        foot = np.array([rng.uniform(-0.16, 0.16), 0.0, rng.uniform(-0.16, 0.16)])
        tall, turn = rng.uniform(0.35, 0.55), rng.uniform(0, 2 * np.pi)
        for k in range(3):
            blade(m, 0, foot, turn + k * 2.1, tall * rng.uniform(0.3, 0.55), 0.1, 0.012, 3)
        top = foot + UP * tall
        for a in (turn, turn + np.pi / 2):
            s = np.array([np.cos(a), 0, np.sin(a)]) * 0.0035
            v = [m.vertex(0, p, np.cross(s, UP), uv) for p, uv in
                 ((foot - s, (0, 1)), (foot + s, (1, 1)), (top + s, (1, 0.3)), (top - s, (0, 0.3)))]
            m.faces(0, v[0], v[1], v[2], v[0], v[2], v[3])
        for k in range(9):
            a = turn + 2 * np.pi * k / 9
            out = np.array([np.cos(a), 0.25, np.sin(a)])
            side = np.array([-np.sin(a), 0.0, np.cos(a)]) * 0.011
            c = m.vertex(1, top, UP, (0, 0))
            l, r = (m.vertex(1, top + out * 0.035 + s, UP, (0, 0)) for s in (side, -side))
            t = m.vertex(1, top + out * 0.055, UP, (0, 0))
            m.faces(1, c, l, r, l, t, r)
        ring = [m.vertex(2, top + UP * 0.006 + 0.013 * np.array([np.cos(a), 0, np.sin(a)]),
                         UP + np.array([np.cos(a), 0, np.sin(a)]), (0, 0))
                for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
        hub = m.vertex(2, top + UP * 0.014, UP, (0, 0))
        for i in range(8):
            m.faces(2, hub, ring[(i + 1) % 8], ring[i])
    m.write("flowers")


def bush():
    rng = np.random.default_rng(21)
    m = Mesh([((1, 1, 1), 0.95, bark((92, 74, 54), 3), False),
              ((1, 1, 1), 0.7, twig(4, (74, 112, 42), 7, 0.07), True)])
    heart = UP * 0.6
    for i in range(11):
        a = i * 2.4
        out = unit([np.cos(a), rng.uniform(0.7, 1.8), np.sin(a)])
        long = rng.uniform(0.75, 1.15)
        stem = [(out * long * t + UP * 0.12 * t * t, 0.02 * (1 - 0.7 * t)) for t in np.linspace(0, 1, 5)]
        m.tube(0, stem, 5)
        for k in range(9):
            t = 0.35 + 0.65 * k / 8
            at = out * long * t + UP * 0.12 * t * t
            grow = unit(out * 0.7 + rng.uniform(-1, 1, 3))
            m.card(1, at, grow, rng.uniform(0, 6.3), rng.uniform(0.32, 0.5), at + grow * 0.3 - heart * 0.6)
    m.write("bush")


def broadleaf():
    rng = np.random.default_rng(11)
    m = Mesh([((1, 1, 1), 0.95, bark((104, 86, 66), 7), False),
              ((1, 1, 1), 0.65, twig(3, (82, 124, 44), 7, 0.075), True)])
    top, crown = 6.6, np.array([0.0, 5.4, 0.0])

    def trunk(t):
        return np.array([np.sin(t * 3) * 0.18, top * t, np.sin(t * 2.2) * 0.12])

    m.tube(0, [(trunk(t) - UP * 0.15 * (t == 0), 0.24 * (1 - 0.82 * t) + 0.12 * np.exp(-t * 16))
               for t in np.linspace(0, 1, 12)], 12, 2.0)
    twigs = [(trunk(1.0), UP)]

    def limb(at, out, long, thick, depth):
        path = [(at + out * long * s + UP * (0.14 * long * s * s), thick * (1 - 0.78 * s))
                for s in np.linspace(0, 1, 6)]
        m.tube(0, path, 7 if depth == 0 else 5)

        def on(s):
            i = min(int(s * 5), 4)
            return path[i][0] + (path[i + 1][0] - path[i][0]) * (s * 5 - i)

        if depth == 0:
            for k in range(5):
                s = 0.35 + 0.6 * k / 4
                way = unit(out + unit(rng.uniform(-1, 1, 3)) * 0.9)
                limb(on(s), way, long * rng.uniform(0.35, 0.5), thick * 0.45, 1)
        else:
            twigs.extend((on(s), out) for s in np.linspace(0.3, 1.0, 4))
        twigs.append((on(1.0), out))

    for i in range(15):
        t = 0.38 + 0.56 * i / 14
        a = i * 2.4 + rng.uniform(-0.3, 0.3)
        out = unit([np.cos(a), rng.uniform(0.3, 0.75) + t * 0.4, np.sin(a)])
        limb(trunk(t), out, 2.9 * (1.05 - 0.62 * t) * rng.uniform(0.85, 1.15), 0.085 * (1.1 - 0.6 * t), 0)
    for at, out in twigs:
        for _ in range(4):
            grow = unit(out * 0.5 + rng.uniform(-1, 1, 3) + UP * 0.1)
            m.card(1, at, grow, rng.uniform(0, 6.3), rng.uniform(0.5, 0.8), at + grow * 0.5 - crown)
    m.write("broadleaf")


def pine():
    rng = np.random.default_rng(31)
    m = Mesh([((1, 1, 1), 0.95, bark((112, 78, 56), 13), False), ((1, 1, 1), 0.75, needles(), True)])
    top = 9.5
    m.tube(0, [(UP * (top * t - 0.15 * (t == 0)), 0.21 * (1 - 0.9 * t) + 0.08 * np.exp(-t * 18))
               for t in np.linspace(0, 1, 12)], 10, 2.0)
    for ring in range(17):
        t = 0.2 + 0.77 * ring / 16
        long = 2.5 * (1 - t) ** 0.85 + 0.25
        count = 7 if t < 0.75 else 5
        for i in range(count):
            a = ring * 1.1 + 2 * np.pi * i / count + rng.uniform(-0.2, 0.2)
            out = unit([np.cos(a), 0.12 + 0.5 * (t - 0.5), np.sin(a)])
            reach = long * rng.uniform(0.85, 1.1)
            path = [(UP * top * t + out * reach * s - UP * 0.22 * reach * s * s, 0.03 * (1 - 0.8 * s) * (1.3 - t))
                    for s in np.linspace(0, 1, 4)]
            m.tube(0, path, 4)
            for s in np.linspace(0.25, 1.0, max(2, int(reach * 3))):
                at = UP * top * t + out * reach * s - UP * 0.22 * reach * s * s
                for side in (-1, 0, 1):
                    turn = side * 0.85
                    way = np.array([out[0] * np.cos(turn) - out[2] * np.sin(turn), -0.12,
                                    out[0] * np.sin(turn) + out[2] * np.cos(turn)])
                    size = rng.uniform(0.55, 0.8) * (1.15 - 0.5 * t)
                    m.card(1, at, way, np.pi / 2 * (side == 0) + rng.uniform(-0.35, 0.35), size,
                           UP * 0.8 + out + way * 0.5, -0.12)
    for i in range(4):
        m.card(1, UP * (top - 0.25), UP + 0.25 * np.array([np.cos(i * 1.6), 0, np.sin(i * 1.6)]), i, 0.6, UP)
    m.write("pine")


def stone():
    rng = np.random.default_rng(2)
    m = Mesh([((1, 1, 1), 0.95, shaded((128, 126, 118), noise(256, 9, [(4, 0.12), (16, 0.1), (64, 0.12)])), False)])
    around, rings, waves = 20, 12, rng.uniform(-1, 1, (6, 3))
    for r in range(rings + 1):
        for a in range(around + 1):
            up, turn = np.pi * r / rings, 2 * np.pi * a / around
            d = np.array([np.sin(up) * np.cos(turn), np.cos(up), np.sin(up) * np.sin(turn)])
            size = 1 + 0.1 * sum(np.sin(3 * (d @ w) + i) for i, w in enumerate(waves)) / 2
            m.vertex(0, d * size * [0.42, 0.26, 0.34] + UP * 0.1, d, (2 * a / around, r / rings))
    for r in range(rings):
        for a in range(around):
            v = r * (around + 1) + a
            m.faces(0, v, v + 1, v + around + 1, v + 1, v + around + 2, v + around + 1)
    m.write("stone")


def ball():
    m = Mesh([((0.08, 0.08, 0.09), 0.35, None, False)])
    around, rings = 28, 16
    for r in range(rings + 1):
        for a in range(around + 1):
            up, turn = np.pi * r / rings, 2 * np.pi * a / around
            d = np.array([np.sin(up) * np.cos(turn), np.cos(up), np.sin(up) * np.sin(turn)])
            m.vertex(0, d * 0.5, d, (a / around, r / rings))
    for r in range(rings):
        for a in range(around):
            v = r * (around + 1) + a
            m.faces(0, v, v + 1, v + around + 1, v + 1, v + around + 2, v + around + 1)
    m.write("ball")


def box():
    """A 1 m cube with every picture the right way up."""
    m = Mesh([((1, 1, 1), 0.9, None, False)])
    for out, side, up in [((1, 0, 0), (0, 0, -1), UP), ((-1, 0, 0), (0, 0, 1), UP), ((0, 0, 1), (1, 0, 0), UP),
                          ((0, 0, -1), (-1, 0, 0), UP), (UP, (1, 0, 0), (0, 0, -1)), (-UP, (1, 0, 0), (0, 0, 1))]:
        out, side, up = (np.array(v, float) for v in (out, side, up))
        a, b, c, d = (m.vertex(0, (out + side * x + up * y) / 2, out, ((x + 1) / 2, (1 - y) / 2))
                      for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
        m.faces(0, a, b, c, a, c, d)
    m.write("box")


def ground():
    field = noise(512, 17, [(5, 0.13), (23, 0.12), (90, 0.16), (256, 0.12)])
    earth, moss = np.array([92, 78, 54]), np.array([66, 80, 36])
    mix = np.clip(0.55 + 0.9 * noise(512, 19, [(7, 0.5), (31, 0.4)]), 0, 1)[..., None]
    rgb = np.clip((earth * (1 - mix) + moss * mix) * (1 + field[..., None]), 0, 255)
    m = Mesh([((1, 1, 1), 1.0, Image.fromarray(np.uint8(rgb)), False)])
    n, side = 120, 160.0
    line = np.linspace(-side / 2, side / 2, n + 1)
    for z in line:
        for x in line:
            e = 0.05
            slope = [(height(x - e, z) - height(x + e, z)) / (2 * e), 1.0,
                     (height(x, z - e) - height(x, z + e)) / (2 * e)]
            m.vertex(0, (x, height(x, z), z), slope, (x / 5, z / 5))
    for z in range(n):
        for x in range(n):
            v = z * (n + 1) + x
            m.faces(0, v, v + n + 1, v + 1, v + 1, v + n + 1, v + n + 2)
    m.write("ground")


# --- Scene ------------------------------------------------------------------

def paint(density, level):
    """Tiles of 16 m, half a metre a digit, as the engine writes them."""
    tiles = []
    for tx in range(-4, 4):
        for tz in range(-4, 4):
            rows = []
            for z in range(32):
                row = ""
                for x in range(32):
                    at = (tx * 16 + (x + 0.5) / 2, tz * 16 + (z + 0.5) / 2)
                    row += str(int(round(9 * float(np.clip(level(*at), 0, 1)))))
                rows.append(row)
            if len(set("".join(rows))) == 1:
                if rows[0][0] == "0":
                    continue
                rows = [rows[0][0]]
            tiles.append(f"({tx}, {tz}): [{', '.join(json.dumps(r) for r in rows)}]")
    return f"Some((density: {density}, tiles: {{{', '.join(tiles)}}}))"


def patches(seed, size, share):
    """Smooth islands, 0 to 1, that cover about `share` of the land."""
    field = noise(256, seed, [(int(256 / size), 1.0)])
    edge = np.quantile(field, 1 - share)

    def level(x, z):
        v = field[int(z * 2) % 256, int(x * 2) % 256]
        return (v - edge) * 4 + 0.5
    return level


BUILT = [(-1.0, -7.0, 6.2, 1.6), (8.0, -2.0, 2.6, 2.6), (-9.0, -1.0, 2.4, 1.6), (0.0, 6.0, 1.2, 1.2)]


def open_ground(x, z, margin=0.0):
    """0 where something is built, 1 a little further."""
    out = 1.0
    for cx, cz, hx, hz in BUILT:
        d = np.hypot(max(abs(x - cx) - hx - margin, 0), max(abs(z - cz) - hz - margin, 0))
        out = min(out, d / 1.0)
    return out


def pose(at, scale=(1, 1, 1), yaw=0.0):
    a = np.radians(yaw) / 2
    at, scale = (tuple(round(float(v), 4) for v in p) for p in (at, scale))
    turn = (0.0, round(float(np.sin(a)), 5), 0.0, round(float(np.cos(a)), 5))
    return f"scene_entity: Some((transform: (translation: {at}, rotation: {turn}, scale: {scale})))"


CUBE = "collider: Some((shape: Cuboid(half_extents: (0.5, 0.5, 0.5)), restitution: 0.05, friction: 0.7))"


def surface(name):
    return f'mesh3d: Some((mesh_path: Some("meshes/box.glb"), materials: [Some("materials/{name}.soxmaterial")]))'


def scene():
    things = []

    def add(name, *parts):
        things.append((name, parts))

    def layer(name, mesh, density, level, *rest):
        add(name, pose((0, 0, 0)), "foliage: Some((" + ", ".join([
            f'mesh_path: "meshes/{mesh}.glb"', "count: 1", f"seed: {len(things)}", "half_extents: (8.0, 8.0)",
            f"paint: {paint(density, level)}", *rest]) + "))")

    def block(name, at, size, look, breaks, body=None, yaw=0.0):
        parts = [pose(at, size, yaw), surface(look), CUBE, f"breakable: Some(({breaks}))"]
        if body:
            parts.append(f"rigid_body: Some((kind: Dynamic, mass: {body}))")
        add(name, *parts)

    add("camera", pose((0, 3, 14)),
        "camera3d: Some((active: true, fov_y_radians: 0.95, z_near: 0.1, z_far: 1500.0, clear_color: (0.5, 0.66, 0.82, 1.0)))")
    add("sun", "directional_light: Some((direction: (-0.55, -0.75, -0.42), color: (1.0, 0.93, 0.82), intensity: 3.0, cast_shadows: true))")
    add("sky", pose((0, 0, 0)), "dynamic_sky: Some((time_of_day: 16.2, clouds: (coverage: 0.35)))")
    add("breeze", pose((0, 4, 0)), "wind_source: Some((kind: Directional((1.0, 0.35)), speed: 5.0, radius: 12.0, active: true))")
    add("downwash", pose((0, -200, 0)), "wind_source: Some((kind: Radial, speed: 26.0, radius: 11.0, active: true))")
    add("ground", pose((0, 0, 0)), 'mesh3d: Some((mesh_path: Some("meshes/ground.glb")))',
        "rigid_body: Some((kind: Fixed, mass: 0.0))",
        "collider: Some((shape: Mesh(convex: false), restitution: 0.05, friction: 0.8))")
    add("player", pose((0, 1.2, 11)), "character_mover: Some(())",
        'children: [(name: "player body", ' + pose((0, 0, 0), (0.5, 1.7, 0.35)) + ", " + surface("player") + ")]")

    def meadow(x, z):
        return min(1.0, (62 - np.hypot(x, z)) / 8) * open_ground(x, z)

    lawn = patches(41, 12, 0.72)
    layer("grass", "grass", 9.0, lambda x, z: min(1.0, 0.35 + lawn(x, z)) * meadow(x, z),
          "min_scale: 0.75", "max_scale: 1.25", "align_to_normal: true", "max_slope: 50.0",
          "cull_distance: 75.0", "shadow_distance: 22.0", "translucency: 0.6", "inner_shade: 0.65",
          "two_sided: true", "interaction: Some((bend: 1.0, crush: 0.7))",
          "wind: Some((strength: 0.16, frequency: 0.7, direction: (1.0, 0.0), bend_by_height: 0.0, gusts: 0.7))")
    tall = patches(43, 16, 0.22)
    layer("tall grass", "tall_grass", 5.0, lambda x, z: tall(x, z) * meadow(x, z) * open_ground(x, z, 1.5),
          "min_scale: 0.8", "max_scale: 1.3", "align_to_normal: false", "max_slope: 50.0",
          "cull_distance: 110.0", "shadow_distance: 35.0", "translucency: 0.6", "inner_shade: 0.6",
          "two_sided: true", "interaction: Some((bend: 1.0, crush: 0.6))",
          "wind: Some((strength: 0.32, frequency: 0.55, direction: (1.0, 0.0), bend_by_height: 0.0, gusts: 0.7))")
    bloom = patches(47, 10, 0.18)
    layer("flowers", "flowers", 2.0, lambda x, z: bloom(x, z) * meadow(x, z),
          "min_scale: 0.8", "max_scale: 1.2", "align_to_normal: true", "max_slope: 40.0",
          "cull_distance: 55.0", "shadow_distance: 15.0", "translucency: 0.4", "two_sided: true",
          "interaction: Some((bend: 1.0, crush: 0.6))",
          "wind: Some((strength: 0.12, frequency: 0.8, direction: (1.0, 0.0), bend_by_height: 0.0, gusts: 0.6))")
    leafy = patches(53, 14, 0.3)
    layer("bushes", "bush", 0.09,
          lambda x, z: leafy(x, z) * meadow(x, z) * open_ground(x, z, 3.0) * (np.hypot(x, z) > 9) * (np.hypot(x, z - 13) > 5),
          "min_scale: 0.8", "max_scale: 1.5", "max_slope: 40.0", "cull_distance: 160.0",
          "shadow_distance: 60.0", "translucency: 0.5", "inner_shade: 0.5", "two_sided: true",
          "interaction: Some((bend: 0.4, crush: 0.1))",
          "wind: Some((strength: 0.08, frequency: 0.6, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.1, flutter: 0.02, gusts: 0.6))")

    def wood(near, seed):
        where = patches(seed, 20, 0.6)
        return lambda x, z: (where(x, z) * min(1.0, (62 - np.hypot(x, z)) / 6)
                             * (np.hypot(x - 1, z - 2) > near) * open_ground(x, z, 4.0))

    solid = "trunk: Some((strength: Some(0.25), density: 550.0, debris_seconds: 60.0))"
    layer("broadleaf trees", "broadleaf", 0.022, wood(13, 61), "min_scale: 0.85", "max_scale: 1.35",
          "ground_offset: 0.05", "max_slope: 35.0", "translucency: 0.55", "inner_shade: 0.45", "two_sided: true", solid,
          "impostor: Some((distance: 70.0, resolution: 128))",
          "wind: Some((strength: 0.22, frequency: 0.28, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.07, flutter: 0.03, gusts: 0.6))")
    layer("pines", "pine", 0.02, wood(20, 67), "min_scale: 0.8", "max_scale: 1.4",
          "ground_offset: 0.05", "max_slope: 35.0", "translucency: 0.3", "inner_shade: 0.5", "two_sided: true", solid,
          "impostor: Some((distance: 70.0, resolution: 128))",
          "wind: Some((strength: 0.3, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.05, flutter: 0.015, gusts: 0.6))")
    rocks = patches(71, 9, 0.25)
    layer("stones", "stone", 0.12, lambda x, z: rocks(x, z) * meadow(x, z), "min_scale: 0.3", "max_scale: 1.4",
          "align_to_normal: true", "max_slope: 60.0", "cull_distance: 120.0")

    brick = 'pieces: 60, inside: "materials/plaster.soxmaterial", strength: 45.0, density: 1500.0, held_by: Bottom, debris_seconds: 40.0'
    block("wall left", (-4.6, 1.3, -7), (3.6, 2.6, 0.35), "brick", "seed: 1, " + brick)
    block("wall right", (2.6, 1.3, -7), (3.6, 2.6, 0.35), "brick", "seed: 2, " + brick)
    block("wall low", (-1.0, 0.45, -7), (3.6, 0.9, 0.35), "brick_low", "seed: 3, " + brick.replace("60", "24"))
    glass = "pieces: 70, strength: 6.0, density: 900.0, held_by: Edges, debris_seconds: 15.0"
    block("window", (-1.0, 1.7, -7), (3.6, 1.6, 0.05), "glass", glass)
    for i, (x, z) in enumerate([(7, -3), (9, -3), (7, -1), (9, -1)]):
        block(f"pillar {i + 1}", (x, 1.1, z), (0.45, 2.2, 0.45), "plaster",
              f"pieces: 22, seed: {i + 5}, strength: 60.0, density: 1500.0, held_by: Bottom, debris_seconds: 40.0")
    timber = 'pieces: 18, inside: "materials/split_wood.soxmaterial", density: 500.0, held_by: Nothing, debris_seconds: 30.0'
    block("roof", (8, 2.33, -2), (3.4, 0.22, 3.4), "wood", "stretch: (4.0, 1.0, 1.0), strength: 80.0, " + timber, 220)
    for i, at in enumerate([(-9.9, 0.4, -1), (-9.0, 0.4, -1.1), (-8.1, 0.4, -0.9), (-9.45, 1.21, -1), (-8.55, 1.21, -1), (-9, 2.02, -1)]):
        block(f"crate {i + 1}", at, (0.8, 0.8, 0.8), "crate", f"seed: {i + 1}, stretch: (1.0, 4.0, 1.0), strength: 25.0, " + timber,
              60, float(i * 7 % 11 - 5))

    out = "(\n    instances: [\n"
    for name, parts in things:
        body = "".join(f"                {p},\n" for p in parts)
        out += f'        (\n            overrides: (\n                name: "{name}",\n{body}            ),\n        ),\n'
    out += "    ],\n)\n"
    (CONTENTS / "scenes" / "meadow.soxscene").write_text(out)
    print("scene", len(out) // 1024, "KB")


if __name__ == "__main__":
    grass("grass", 34, (0.2, 0.42), 0.26, (30, 50, 14), (118, 146, 56), 1)
    grass("tall_grass", 30, (0.7, 1.15), 0.22, (52, 66, 24), (176, 164, 92), 2)
    flowers()
    bush()
    broadleaf()
    pine()
    stone()
    ball()
    box()
    ground()
    textures()
    if "--scene" in sys.argv:
        scene()
