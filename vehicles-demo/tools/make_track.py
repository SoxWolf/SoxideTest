#!/usr/bin/env python3
"""Writes the demo's vehicles, track and scene.

    python3 tools/make_track.py

Needs numpy and Pillow. Cars and hills are made of numbers: change them and
run it again. The `.soxentity` files of the vehicles are written once and then
left alone, so that what is tuned in the editor stays: delete one to get the
original back.
"""
import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CONTENTS = Path(__file__).resolve().parent.parent / "contents"
SIZE = 320.0  # of the land, in metres
ROAD = 6.0  # half its width

# Middle of the road; the paddock lies around the origin.
CORNERS = [(0, 22), (45, 24), (84, 14), (104, -18), (92, -54), (58, -66), (40, -44), (14, -40),
           (-8, -64), (-34, -92), (-72, -88), (-92, -56), (-72, -28), (-84, 6), (-66, 34), (-34, 26)]


def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def loop(points, steps):
    """A smooth closed line through `points` (Catmull-Rom)."""
    p, out = np.array(points, float), []
    for i in range(len(p)):
        a, b, c, d = (p[(i + k) % len(p)] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, steps, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.array(out)


LINE = loop(CORNERS, 16)


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def from_road(x, z):
    far = np.full(np.shape(x), 1e9)
    for px, pz in LINE:
        far = np.minimum(far, np.hypot(x - px, z - pz))
    return far


def paddock(x, z):
    """0 inside the paddock, 1 well outside."""
    return smooth((np.maximum(np.abs(x) - 34.0, np.abs(z + 2.0) - 30.0)) / 22.0)


def height(x, z, road=None):
    road = from_road(x, z) if road is None else road
    slow = 2.6 * np.sin(x * 0.031 + 0.6) * np.cos(z * 0.027 - 0.4)
    hills = 3.0 * np.sin(x * 0.083 + z * 0.02) * np.sin(z * 0.071 + 1.3) + 1.5
    bumps = 0.28 * np.sin(x * 1.05) * np.sin(z * 0.9 + 0.5 * x)
    rough = smooth((road - ROAD - 2.0) / 16.0)
    here = smooth((np.minimum(x + 70.0, -20.0 - x)) / 8.0) * smooth(np.minimum(z + 72.0, -34.0 - z) / 8.0)
    return paddock(x, z) * (slow + rough * (hills + here * bumps))


class Mesh:
    """Triangles by material: (color, metallic, roughness, picture, glow)."""

    def __init__(self, materials):
        self.materials = materials
        self.parts = [([], [], [], []) for _ in materials]

    def polygon(self, slot, points, normals=None, uvs=None):
        """A flat, convex one, its corners counter-clockwise from outside."""
        points = [np.asarray(p, float) for p in points]
        P, N, T, I = self.parts[slot]
        first = len(P)
        n = sum((np.cross(points[i] - points[0], points[i + 1] - points[0]) for i in range(1, len(points) - 1)),
                np.zeros(3))
        for i, p in enumerate(points):
            P.append(p)
            N.append(unit(normals[i] if normals else n))
            T.append(uvs[i] if uvs else (p[0], p[2]))
        for i in range(1, len(points) - 1):
            I.extend((first, first + i, first + i + 1))

    def box(self, slot, low, high):
        self.loft(slot, [(low[2], [(low[0], low[1]), (high[0], low[1]), (high[0], high[1]), (low[0], high[1])]),
                         (high[2], [(low[0], low[1]), (high[0], low[1]), (high[0], high[1]), (low[0], high[1])])])

    def loft(self, slot, rings, caps=True):
        """Skin over rings `(z, [(x, y)..])`, from front (-Z) to back; the
        points of a ring go counter-clockwise seen from behind."""
        at = lambda ring, i: (ring[1][i % len(ring[1])][0], ring[1][i % len(ring[1])][1], ring[0])
        for a, b in zip(rings, rings[1:]):
            for i in range(len(a[1])):
                self.polygon(slot, [at(a, i), at(b, i), at(b, i + 1), at(a, i + 1)][::-1])
        if caps:
            n = len(rings[0][1])
            self.polygon(slot, [at(rings[0], i) for i in reversed(range(n))])
            self.polygon(slot, [at(rings[-1], i) for i in range(n)])

    def lathe(self, slot, profile, sides=28):
        """`(x, radius)` turned around the X axis, from left to right."""
        for (xa, ra), (xb, rb) in zip(profile, profile[1:]):
            out = unit((ra - rb, xb - xa))
            for s in range(sides):
                a, b = (2 * np.pi * (s + k) / sides for k in (0, 1))
                rim = lambda x, r, t: (x, r * np.cos(t), r * np.sin(t))
                normal = lambda t: (out[0], out[1] * np.cos(t), out[1] * np.sin(t))
                self.polygon(slot, [rim(xa, ra, a), rim(xb, rb, a), rim(xb, rb, b), rim(xa, ra, b)][::-1],
                             [normal(a), normal(a), normal(b), normal(b)][::-1])

    def tube(self, slot, a, b, radius, sides=8):
        a, b = np.asarray(a, float), np.asarray(b, float)
        along = unit(b - a)
        u = unit(np.cross(along, (0, 0, 1) if abs(along[2]) < 0.9 else (1, 0, 0)))
        v = np.cross(along, u)
        for s in range(sides):
            p, q = (u * np.cos(t) + v * np.sin(t) for t in (2 * np.pi * s / sides, 2 * np.pi * (s + 1) / sides))
            self.polygon(slot, [a + p * radius, a + q * radius, b + q * radius, b + p * radius], [p, q, q, p])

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
        for (color, metal, rough, picture, glow), (P, N, T, I) in zip(self.materials, self.parts):
            if not I:
                continue
            surface = {"baseColorFactor": [*color, 1.0], "metallicFactor": metal, "roughnessFactor": rough}
            if picture is not None:
                data = io.BytesIO()
                picture.save(data, "JPEG", quality=88)
                images.append({"bufferView": view(data.getvalue()), "mimeType": "image/jpeg"})
                surface["baseColorTexture"] = {"index": len(images) - 1}
            materials.append({"pbrMetallicRoughness": surface, "emissiveFactor": glow})
            primitives.append({"material": len(materials) - 1, "attributes": {
                "POSITION": put(P, "VEC3", 5126, "<f4", 34962, True),
                "NORMAL": put(N, "VEC3", 5126, "<f4", 34962),
                "TEXCOORD_0": put(T, "VEC2", 5126, "<f4", 34962),
            }, "indices": put(I, "SCALAR", 5125, "<u4", 34963)})
        gltf = {
            "asset": {"version": "2.0", "generator": "make_track.py"},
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
            f.write(struct.pack("<II", len(blob), 0x004E4942) + blob)


NONE = (0.0, 0.0, 0.0)
GLASS = ((0.02, 0.03, 0.04), 0.2, 0.08, None, NONE)
BLACK = ((0.02, 0.02, 0.022), 0.0, 0.6, None, NONE)
CHROME = ((0.7, 0.7, 0.72), 1.0, 0.25, None, NONE)
LAMP = ((1.0, 0.97, 0.88), 0.0, 0.3, None, (1.0, 0.95, 0.8))
TAIL = ((0.6, 0.01, 0.01), 0.0, 0.3, None, (0.8, 0.02, 0.01))


def paint(color):
    return (color, 0.35, 0.28, None, NONE)


def slab(half, low, high, tuck=0.06):
    """A ring with softened upper and lower edges."""
    return [(-half + tuck, low), (half - tuck, low), (half, low + tuck * 1.5), (half, high - tuck),
            (half - tuck, high), (-half + tuck, high), (-half, high - tuck), (-half, low + tuck * 1.5)]


def arches(mesh, slot, wheels, radius, half):
    """Dark discs behind the wheels, so that they do not float."""
    for z in wheels:
        for side in (-1, 1):
            ring = [(side * half, radius * np.cos(a), z + radius * np.sin(a))
                    for a in np.linspace(0, 2 * np.pi, 20, endpoint=False)]
            mesh.polygon(slot, ring if side > 0 else ring[::-1])


def car(name, color):
    m = Mesh([paint(color), GLASS, BLACK, LAMP, TAIL])
    m.loft(0, [(-2.12, slab(0.70, -0.16, 0.10)), (-2.0, slab(0.80, -0.24, 0.17)), (-1.0, slab(0.86, -0.26, 0.29)),
               (0.9, slab(0.88, -0.26, 0.33)), (1.85, slab(0.84, -0.22, 0.36)), (2.08, slab(0.76, -0.12, 0.30))])
    glass = lambda half, top, high: [(-half, 0.28), (half, 0.28), (top, high), (-top, high)]
    m.loft(1, [(-0.95, glass(0.76, 0.74, 0.30)), (-0.25, glass(0.78, 0.60, 0.76)), (0.75, glass(0.78, 0.60, 0.77)),
               (1.62, glass(0.72, 0.68, 0.36))])
    m.loft(0, [(-0.27, slab(0.61, 0.74, 0.80, 0.02)), (0.8, slab(0.61, 0.74, 0.81, 0.02))])
    for side in (-1, 1):
        m.tube(0, (side * 0.76, 0.29, -0.93), (side * 0.61, 0.77, -0.25), 0.035)
        m.tube(0, (side * 0.61, 0.78, 0.78), (side * 0.71, 0.36, 1.6), 0.04)
        m.tube(0, (side * 0.61, 0.77, 0.25), (side * 0.80, 0.30, 0.25), 0.03)
        low, high = sorted((side * 0.42, side * 0.70))
        m.box(3, (low, 0.0, -2.115), (high, 0.09, -2.0))
        m.box(4, (low, 0.12, 2.0), (high, 0.22, 2.085))
        low, high = sorted((side * 0.86, side * 1.0))
        m.box(0, (low, 0.32, -0.72), (high, 0.44, -0.58))
    m.box(2, (-0.72, -0.27, -2.1), (0.72, -0.18, -1.9))
    m.box(2, (-0.72, -0.24, 1.95), (0.72, -0.08, 2.1))
    arches(m, 2, (-1.3, 1.32), 0.40, 0.885)
    m.write(name)


def wheel(name, radius, width, rim, spokes=5, knobs=0):
    m = Mesh([BLACK, CHROME])
    w, r = width / 2, radius
    m.lathe(0, [(-w, r * 0.62), (-w, r * 0.9), (-w * 0.8, r), (w * 0.8, r), (w, r * 0.9), (w, r * 0.62)])
    m.lathe(1, [(w * 0.9, rim), (-w * 0.9, rim)])
    m.lathe(1, [(-w * 1.02, rim * 0.9), (-w * 1.02, r * 0.66)])
    m.lathe(1, [(w * 1.02, r * 0.66), (w * 1.02, rim * 0.9)])
    m.lathe(1, [(-w * 0.95, 0.001), (-w * 0.95, rim * 0.28), (w * 0.95, rim * 0.28), (w * 0.95, 0.001)], 14)
    for s in range(spokes):
        a = 2 * np.pi * s / spokes
        for side in (-0.8, 0.8):
            m.tube(1, (w * side, 0.0, 0.0), (w * side, rim * np.cos(a), rim * np.sin(a)), rim * 0.13, 6)
    for s in range(knobs):
        a = 2 * np.pi * s / knobs
        out, along = np.array((0, np.cos(a), np.sin(a))), np.array((0, -np.sin(a), np.cos(a)))
        for x in (-0.55, 0.55):
            c = out * r + np.array((w * x, 0, 0))
            q = [c + np.array((dx * w * 0.35, 0, 0)) + along * dz * r * 0.07 + out * r * 0.02
                 for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            m.polygon(0, q[::-1])
    m.write(name)


def truck():
    m = Mesh([paint((0.03, 0.12, 0.42)), GLASS, BLACK, LAMP, TAIL, ((0.55, 0.57, 0.6), 0.3, 0.5, None, NONE)])
    m.box(2, (-0.45, -0.35, -2.9), (0.45, -0.05, 3.3))
    m.loft(0, [(-3.3, slab(1.12, -0.35, 0.95)), (-3.1, slab(1.2, -0.45, 1.25)), (-2.7, slab(1.2, -0.45, 2.0)),
               (-1.5, slab(1.2, -0.45, 2.1))])
    m.polygon(1, [(-1.02, 1.2, -3.13), (-0.98, 1.88, -2.77), (0.98, 1.88, -2.77), (1.02, 1.2, -3.13)])
    for side in (-1, 1):
        x = side * 1.205
        pane = [(x, 1.05, -2.85), (x, 1.05, -1.8), (x, 1.75, -1.8), (x, 1.75, -2.7)]
        m.polygon(1, pane if side < 0 else pane[::-1])
        low, high = sorted((side * 0.7, side * 1.05))
        m.box(3, (low, -0.1, -3.34), (high, 0.12, -3.2))
        m.box(4, (low, -0.05, 3.3), (high, 0.12, 3.4))
    m.box(2, (-1.15, -0.45, -3.36), (1.15, -0.2, -3.2))
    m.box(5, (-1.2, 0.0, -1.3), (1.2, 0.1, 3.35))
    for low, high in (((-1.2, 0.1, -1.3), (1.2, 0.75, -1.22)), ((-1.2, 0.1, -1.3), (-1.13, 0.6, 3.35)),
                      ((1.13, 0.1, -1.3), (1.2, 0.6, 3.35)), ((-1.2, 0.1, 3.28), (1.2, 0.6, 3.35))):
        m.box(5, low, high)
    m.write("truck")


def trailer():
    m = Mesh([((0.5, 0.33, 0.18), 0.0, 0.8, None, NONE), BLACK, TAIL, CHROME])
    m.box(0, (-1.1, 0.0, -1.9), (1.1, 0.1, 1.9))
    for low, high in (((-1.1, 0.1, -1.9), (1.1, 0.55, -1.82)), ((-1.1, 0.1, -1.9), (-1.03, 0.45, 1.9)),
                      ((1.03, 0.1, -1.9), (1.1, 0.45, 1.9)), ((-1.1, 0.1, 1.83), (1.1, 0.45, 1.9))):
        m.box(0, low, high)
    m.box(1, (-0.4, -0.12, -1.9), (0.4, 0.0, 1.9))
    for side in (-1, 1):
        m.tube(3, (side * 0.4, -0.06, -1.9), (0.0, -0.06, -2.9), 0.05)
        low, high = sorted((side * 0.75, side * 1.0))
        m.box(2, (low, 0.0, 1.88), (high, 0.1, 1.93))
    m.write("trailer")


def kart():
    m = Mesh([paint((0.85, 0.5, 0.02)), BLACK, CHROME])
    m.loft(0, [(-1.0, slab(0.32, -0.06, 0.04, 0.02)), (-0.75, slab(0.42, -0.07, 0.10, 0.03)),
               (-0.3, slab(0.36, -0.07, 0.02, 0.02)), (0.8, slab(0.34, -0.07, 0.02, 0.02))])
    for side in (-1, 1):
        low, high = sorted((side * 0.42, side * 0.60))
        m.box(0, (low, -0.06, -0.35), (high, 0.09, 0.4))
        m.tube(2, (0.0, 0.02, -0.72), (side * 0.60, 0.02, -0.62), 0.02)
        m.tube(2, (0.0, 0.02, 0.6), (side * 0.60, 0.02, 0.62), 0.03)
    m.loft(1, [(0.1, slab(0.22, 0.0, 0.10, 0.03)), (0.35, slab(0.24, 0.0, 0.18, 0.03)), (0.5, slab(0.23, 0.0, 0.62, 0.04))])
    m.box(1, (0.2, 0.0, 0.52), (0.45, 0.26, 0.85))
    m.tube(2, (0.0, 0.05, -0.6), (0.0, 0.38, -0.28), 0.018)
    ring = [(0.15 * np.cos(a), 0.40 + 0.11 * np.sin(a), -0.26 + 0.10 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)]
    for a, b in zip(ring, ring[1:]):
        m.tube(1, a, b, 0.016, 6)
    m.write("kart")


def buggy():
    m = Mesh([paint((0.06, 0.32, 0.10)), BLACK, CHROME, LAMP])
    m.loft(0, [(-1.7, slab(0.32, 0.0, 0.18)), (-1.2, slab(0.45, -0.12, 0.34)), (-0.5, slab(0.62, -0.16, 0.30)),
               (0.7, slab(0.62, -0.16, 0.26)), (1.2, slab(0.45, -0.08, 0.34))])
    m.box(1, (-0.4, 0.1, 1.0), (0.4, 0.55, 1.7))
    frame = {}
    for side in (-1, 1):
        a, b, c, d = (side * 0.58, 0.3, -0.75), (side * 0.52, 1.12, -0.15), (side * 0.52, 1.14, 0.65), (side * 0.45, 0.4, 1.6)
        for p, q in ((a, b), (b, c), (c, d), (c, (side * 0.6, 0.26, 0.55))):
            m.tube(1, p, q, 0.035)
        frame[side] = (b, c)
        m.loft(1, [(0.1, [(x + side * 0.29, y) for x, y in slab(0.22, 0.28, 0.4, 0.03)]),
                   (0.5, [(x + side * 0.29, y) for x, y in slab(0.22, 0.28, 0.95, 0.03)])])
        m.box(3, (side * 0.38 - 0.09, 1.16, -0.2), (side * 0.38 + 0.09, 1.3, -0.12))
        for z in (-1.15, 1.2):
            m.tube(2, (side * 0.4, 0.05, z), (side * 0.78, -0.12, z), 0.035)
    for i in (0, 1):
        m.tube(1, frame[-1][i], frame[1][i], 0.035)
    m.write("buggy")


def person():
    m = Mesh([((0.75, 0.16, 0.05), 0.0, 0.8, None, NONE), ((0.06, 0.07, 0.1), 0.0, 0.9, None, NONE),
              ((0.75, 0.5, 0.36), 0.0, 0.7, None, NONE)])
    for side in (-1, 1):
        m.tube(1, (side * 0.10, -0.1, 0.0), (side * 0.11, -0.88, 0.0), 0.085, 10)
        m.box(1, (side * 0.11 - 0.06, -0.9, -0.2), (side * 0.11 + 0.06, -0.82, 0.08))
        m.tube(0, (side * 0.24, 0.42, 0.0), (side * 0.30, -0.05, -0.05), 0.06, 10)
        m.tube(2, (side * 0.30, -0.05, -0.05), (side * 0.30, -0.16, -0.07), 0.045, 8)
    m.loft(0, [(-0.13, slab(0.18, -0.12, 0.46, 0.07)), (-0.04, slab(0.24, -0.14, 0.52, 0.09)),
               (0.08, slab(0.24, -0.14, 0.52, 0.09)), (0.14, slab(0.18, -0.12, 0.46, 0.07))])
    m.loft(2, [(-0.13, slab(0.08, 0.6, 0.78, 0.04)), (-0.05, slab(0.12, 0.54, 0.86, 0.06)),
               (0.06, slab(0.12, 0.55, 0.88, 0.06)), (0.12, slab(0.08, 0.62, 0.84, 0.04))])
    m.write("person")


def cone():
    m = Mesh([((0.9, 0.2, 0.02), 0.0, 0.6, None, NONE), ((0.9, 0.9, 0.9), 0.0, 0.6, None, NONE)])
    m.box(0, (-0.19, -0.30, -0.19), (0.19, -0.27, 0.19))
    ring = lambda y, r: [(r * np.cos(a), y, -r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)]
    for slot, a, b in ((0, (-0.27, 0.14), (-0.08, 0.10)), (1, (-0.08, 0.10), (0.08, 0.068)), (0, (0.08, 0.068), (0.30, 0.02))):
        low, high = ring(*a), ring(*b)
        for i in range(12):
            m.polygon(slot, [low[i], low[i + 1], high[i + 1], high[i]])
    m.write("cone")


def ramp():
    """1 m long, wide and high, rising towards -Z."""
    m = Mesh([((0.75, 0.55, 0.08), 0.0, 0.7, None, NONE)])
    a, b, c, d = (-0.5, 0, 0.5), (0.5, 0, 0.5), (0.5, 0, -0.5), (-0.5, 0, -0.5)
    e, f = (0.5, 1, -0.5), (-0.5, 1, -0.5)
    for q in ((a, b, e, f), (c, d, f, e), (b, c, e), (d, a, f), (d, c, b, a)):
        m.polygon(0, q)
    m.write("ramp")


def picture():
    """The land from above, 2560 pixels wide."""
    n = 2560
    rng = np.random.default_rng(4)

    def clouds(cells):
        small = Image.fromarray((rng.random((cells, cells)) * 255).astype(np.uint8))
        return np.asarray(small.resize((n, n), Image.BICUBIC), float)[..., None] / 255

    grain = clouds(n) - 0.5
    patchy, fine = clouds(26), clouds(420)
    grass = np.array([74, 94, 38.0]) + patchy * [34, 18, 6] + (fine - 0.5) * 34 + grain * 26
    dirt = np.array([112, 88, 58.0]) + (fine - 0.5) * 40 + grain * 34
    tar = np.array([62, 63, 66.0]) + (patchy - 0.5) * 10 + (fine - 0.5) * 7 + grain * 14

    def mask(draw, blur):
        image = Image.new("L", (n, n), 0)
        draw(ImageDraw.Draw(image))
        return np.asarray(image.filter(ImageFilter.GaussianBlur(blur)), float)[..., None] / 255

    px = lambda x, z: ((x / SIZE + 0.5) * n, (z / SIZE + 0.5) * n)
    line = [px(x, z) for x, z in LINE] + [px(*LINE[0]), px(*LINE[1])]
    metres = n / SIZE

    def road(half):
        def draw(d):
            d.line(line, fill=255, width=int(2 * half * metres), joint="curve")
            for x, y in line:
                r = half * metres
                d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        return draw

    def square(grow):
        return lambda d: d.rectangle((*px(-32 - grow, -30 - grow), *px(32 + grow, 18 + grow)), fill=255)

    land = grass
    track = mask(lambda d: d.rectangle((*px(-66, -68), *px(-24, -38)), fill=255), 22)
    land = land + (dirt - land) * track * (0.5 + 0.5 * patchy)
    for draw, stuff, blur in ((road(ROAD + 1.1), dirt, 5), (square(1.0), dirt, 5)):
        land = land + (stuff - land) * mask(draw, blur)
    edge = np.clip(mask(road(ROAD - 0.15), 0.6) - mask(road(ROAD - 0.4), 0.6), 0, 1)
    tarred = np.maximum(mask(road(ROAD), 0.8), mask(square(0.0), 0.8))
    inside = mask(square(-0.3), 0.6)
    land = land + (tar - land) * tarred
    land = land + (np.array([225, 225, 220.0]) - land) * edge * (1 - inside)

    def dashes(d):
        step = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([LINE, LINE[:1]]), axis=0).T))]
        for s in np.arange(0, step[-1], 9.0):
            ends = [px(*(np.interp(t, step, np.r_[LINE[:, k], LINE[0, k]]) for k in (0, 1))) for t in (s, s + 3.5)]
            d.line(ends, fill=255, width=2)
    land = land + (np.array([225, 225, 220.0]) - land) * mask(dashes, 0.5) * (1 - inside)

    def bays(d):
        for i in range(7):
            x = -17.5 + i * 5.0
            d.line((px(x, -4), px(x, 5)), fill=255, width=2)
    land = land + (np.array([225, 225, 220.0]) - land) * mask(bays, 0.5)
    return Image.fromarray(np.clip(land, 0, 255).astype(np.uint8))


def land():
    m = Mesh([((1.0, 1.0, 1.0), 0.0, 0.92, picture(), NONE)])
    n = 200
    axis = np.linspace(-SIZE / 2, SIZE / 2, n + 1)
    x, z = np.meshgrid(axis, axis)
    y = height(x, z)
    e = 0.2
    slope = np.stack([-(height(x + e, z) - height(x - e, z)) / (2 * e), np.ones_like(x),
                      -(height(x, z + e) - height(x, z - e)) / (2 * e)], -1)
    P, N, T, I = m.parts[0]
    P.extend(np.stack([x, y, z], -1).reshape(-1, 3))
    N.extend((slope / np.linalg.norm(slope, axis=-1, keepdims=True)).reshape(-1, 3))
    T.extend(np.stack([x / SIZE + 0.5, z / SIZE + 0.5], -1).reshape(-1, 2))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            I.extend((a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2))
    m.write("land")


def place(at, yaw=0.0, scale=(1, 1, 1), pitch=0.0):
    y, p = np.radians(yaw) / 2, np.radians(pitch) / 2
    q = (np.cos(y) * np.sin(p), np.sin(y) * np.cos(p), -np.sin(y) * np.sin(p), np.cos(y) * np.cos(p))
    nums = lambda v: ", ".join(f"{float(c):.5g}" if "." in f"{float(c):.5g}" or "e" in f"{float(c):.5g}" else f"{float(c):.1f}" for c in v)
    return (f"scene_entity: Some((transform: (translation: ({nums(at)}), rotation: ({nums(q)}), "
            f"scale: ({nums(scale)}))))")


def mesh(name, material=None):
    own = f', materials: [Some("materials/{material}.soxmaterial")]' if material else ""
    return f'mesh3d: Some((mesh_path: Some("meshes/{name}.glb"){own}))'


def entity(name, *parts, children=(), indent=0):
    pad = "    " * (indent + 1)
    lines = [f'name: "{name}"', *parts]
    if children:
        inner = "".join(f"{pad}    {c},\n" for c in children)
        lines.append(f"children: [\n{inner}{pad}]")
    return "(\n" + "".join(f"{pad}{line},\n" for line in lines) + "    " * indent + ")"


def solid(half, at=(0, 0, 0), friction=0.5):
    nums = lambda v: ", ".join(f"{c:.4g}" if "." in f"{c:.4g}" else f"{c:.1f}" for c in map(float, v))
    shape = f"Cuboid(half_extents: ({nums(half)}))"
    if any(at):
        shape = f"Compound([(translation: ({nums(at)}), rotation: (0.0, 0.0, 0.0, 1.0), shape: {shape})])"
    return f"collider: Some((shape: {shape}, restitution: 0.0, friction: {friction}))"


def wheels(name, spots):
    """`spots`: (label, x, y, z, what the wheel does)."""
    return [entity(f"Wheel {label}", place((x, y, z)), mesh(name), f"wheel: Some(({does}))", indent=2)
            for label, x, y, z, does in spots]


def four(x, y, front, rear, steer="steers: 1.0", drive="drives: true, handbrake: true"):
    return [("front left", -x, y, front, steer), ("front right", x, y, front, steer),
            ("rear left", -x, y, rear, drive), ("rear right", x, y, rear, drive)]


def vehicle_files():
    files = {
        "car": entity(
            "Car", 'tags: ["Vehicle"]', place((0, 0, 0)), mesh("car"),
            "rigid_body: Some((kind: Dynamic, mass: 1250.0))", solid((0.86, 0.32, 2.05), (0, 0.06, 0)),
            "vehicle: Some((engine: (torque: 420.0, max_rpm: 7000.0, peak_rpm: 4500.0), drag: 0.42, downforce: 0.4))",
            children=wheels("wheel_car", four(0.78, -0.24, -1.3, 1.32))),
        "rival": entity(
            "Rival", 'tags: ["Vehicle"]', place((0, 0, 0)), mesh("rival"),
            "rigid_body: Some((kind: Dynamic, mass: 1250.0))", solid((0.86, 0.32, 2.05), (0, 0.06, 0)),
            "vehicle: Some((engine: (torque: 420.0, max_rpm: 7000.0, peak_rpm: 4500.0), drag: 0.42, downforce: 0.4))",
            'scripts: Some([(path: "logic/laps.rhai")])',
            children=wheels("wheel_car", four(0.78, -0.24, -1.3, 1.32))),
        "truck": entity(
            "Truck", 'tags: ["Vehicle", "Vehicle.Truck"]', place((0, 0, 0)), mesh("truck"),
            "rigid_body: Some((kind: Dynamic, mass: 7500.0))",
            "collider: Some((shape: Compound([(translation: (0.0, 0.7, -2.4), rotation: (0.0, 0.0, 0.0, 1.0), "
            "shape: Cuboid(half_extents: (1.2, 1.15, 0.9))), (translation: (0.0, 0.0, 1.0), rotation: (0.0, 0.0, 0.0, 1.0), "
            "shape: Cuboid(half_extents: (1.2, 0.35, 2.4)))]), restitution: 0.0, friction: 0.5))",
            "vehicle: Some((engine: (torque: 1600.0, idle_rpm: 600.0, peak_rpm: 1400.0, max_rpm: 2600.0), "
            "gearbox: (gears: [7.5, 4.6, 3.0, 2.0, 1.35, 1.0], reverse: 7.0, final_drive: 4.6, shift_secs: 0.35), "
            "suspension: (frequency: 1.6, damping: 0.5, up: 0.15, down: 0.15, anti_roll: 0.5), "
            "tires: (grip: 0.95), steering: (angle: 38.0, secs: 0.5), drag: 4.0, body_roll: 0.35, "
            "seat: (at: (-0.6, 0.9, -2.3), exit: (-2.1, 0.4, -2.3)), camera: (distance: 13.0, height: 2.4)))",
            children=wheels("wheel_truck", four(1.0, -0.5, -2.35, 1.9))),
        "trailer": entity(
            "Trailer", place((0, 0, 0)), mesh("trailer"),
            "rigid_body: Some((kind: Dynamic, mass: 900.0))", solid((1.1, 0.25, 1.9), (0, 0.2, 0)),
            "// No engine: it only rolls and brakes.",
            "vehicle: Some((engine: (torque: 0.0), suspension: (up: 0.1, down: 0.1), drag: 0.6))",
            'joint: Some((kind: Ball, target: Tag("Vehicle.Truck"), local_anchor: (0.0, -0.06, -2.9), target_anchor: (0.0, -0.2, 3.7)))',
            children=wheels("wheel_car", [("left", -1.0, -0.24, 0.35, "handbrake: true"),
                                          ("right", 1.0, -0.24, 0.35, "handbrake: true")])),
        "kart": entity(
            "Kart", 'tags: ["Vehicle"]', place((0, 0, 0)), mesh("kart"),
            "rigid_body: Some((kind: Dynamic, mass: 170.0))", solid((0.55, 0.08, 0.95)),
            "vehicle: Some((engine: (torque: 42.0, idle_rpm: 2000.0, peak_rpm: 9000.0, max_rpm: 13000.0), "
            "gearbox: (gears: [1.0], reverse: 1.0, final_drive: 8.0, lock: 1.0), "
            "suspension: (frequency: 4.0, damping: 0.6, up: 0.04, down: 0.04), tires: (grip: 1.5, slip_angle: 6.0), "
            "steering: (angle: 28.0, secs: 0.15), drag: 0.35, body_roll: 0.2, "
            "seat: (at: (0.0, 0.5, 0.2), exit: (-1.4, 0.8, 0.0), visible: true), camera: (distance: 4.0, height: 0.7)))",
            children=wheels("wheel_kart", four(0.62, 0.0, -0.62, 0.62))),
        "buggy": entity(
            "Buggy", 'tags: ["Vehicle"]', place((0, 0, 0)), mesh("buggy"),
            "rigid_body: Some((kind: Dynamic, mass: 750.0))",
            "collider: Some((shape: Compound([(translation: (0.0, 0.08, -0.1), rotation: (0.0, 0.0, 0.0, 1.0), "
            "shape: Cuboid(half_extents: (0.6, 0.22, 1.55))), (translation: (0.0, 0.7, 0.25), rotation: (0.0, 0.0, 0.0, 1.0), "
            "shape: Cuboid(half_extents: (0.55, 0.45, 0.45)))]), restitution: 0.0, friction: 0.5))",
            "// Soft and long springs, all four wheels driven.",
            "vehicle: Some((engine: (torque: 230.0), suspension: (frequency: 1.3, damping: 0.35, up: 0.3, down: 0.25, anti_roll: 0.1), "
            "gearbox: (gears: [3.8, 2.4, 1.6, 1.15], lock: 0.7), tires: (grip: 1.2, slide_grip: 0.9, slip_angle: 12.0), drag: 0.7, "
            "seat: (at: (-0.29, 0.75, 0.2), exit: (-1.7, 0.5, 0.0), visible: true), camera: (distance: 6.0, height: 1.0)))",
            children=wheels("wheel_buggy", four(0.88, -0.14, -1.15, 1.2, "steers: 1.0, drives: true"))),
    }
    for name, text in files.items():
        path = CONTENTS / "entities" / f"{name}.soxentity"
        if not path.exists():
            path.write_text(text + "\n")


def scene():
    out = []

    def add(name, *parts, children=()):
        body = entity(name, *parts, children=children, indent=3)
        out.append(f"        (\n            overrides: {body},\n        ),\n")

    def ask(file, name, at, yaw=0.0):
        body = entity(name, place(at, yaw), indent=3)
        out.append(f'        (\n            asset_path: Some("entities/{file}.soxentity"),\n            overrides: {body},\n        ),\n')

    ground = lambda x, z: float(height(np.array(x, float), np.array(z, float)))
    add("camera", place((-6, 4, 16)), "camera3d: Some((active: true, fov_y_radians: 0.95, z_near: 0.1, z_far: 1200.0, clear_color: (0.5, 0.65, 0.8, 1.0)))",
        'camera_rig: Some((look_action: "Look", look_sensitivity: 0.2, arm_length: 5.0, pivot_offset: (0.0, 1.0, 0.0)))')
    add("sun", "directional_light: Some((direction: (-0.45, -0.8, -0.4), color: (1.0, 0.95, 0.86), intensity: 3.4, cast_shadows: true))")
    add("sky", place((0, 0, 0)), "dynamic_sky: Some((time_of_day: 10.0, clouds: (coverage: 0.35)))")
    add("land", place((0, 0, 0)), mesh("land"), "rigid_body: Some((kind: Fixed, mass: 0.0))",
        "collider: Some((shape: Mesh(convex: false), restitution: 0.0, friction: 0.5))")
    add("controls", "player_controller: Some(())",
        'mover_input: Some((move_action: "Move", jump_action: "Jump"))',
        'vehicle_input: Some((throttle_action: "Throttle", brake_action: "Brake"))')
    add("Player", 'tags: ["Player"]', place((-12.2, 1.0, 9.5)), "character_mover: Some(())",
        children=[entity("Player body", place((0, 0, 0)), mesh("person"), indent=5)])

    ask("car", "Red car", (-10, 0.66, 1))
    ask("kart", "Kart", (0, 0.2, 1))
    ask("buggy", "Buggy", (5, 0.7, 1))
    ask("truck", "Truck", (15, 1.05, -2))
    ask("trailer", "Trailer", (15, 0.75, 4.6))
    start = LINE[4]
    way = LINE[8] - LINE[4]
    ask("rival", "White car", (*(start[0], 0.7), start[1]), np.degrees(np.arctan2(-way[0], -way[1])))

    # The line the white car follows, a point every 12 m or so.
    step = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([LINE, LINE[:1]]), axis=0).T))]
    count = int(step[-1] // 12)
    for i in range(count):
        x, z = (np.interp(step[-1] * i / count + step[4], step, np.r_[LINE[:, k], LINE[0, k]], period=step[-1]) for k in (0, 1))
        add(f"way {i}", place((x, ground(x, z) + 0.2, z)))

    block = lambda name, at, size, material, yaw=0.0, friction=0.5: add(
        name, place(at, yaw, size), 'mesh3d: Some((materials: [Some("materials/%s.soxmaterial")]))' % material,
        "rigid_body: Some((kind: Fixed, mass: 0.0))", solid((0.5, 0.5, 0.5), friction=friction))
    for i in range(6):
        block(f"sleeper {i}", (-27, 0.0, -6 - 2.2 * i), (6.0, 0.16, 0.5), "stone")
    block("kerb", (-18, 0.0, -20), (6.0, 0.24, 6.0), "stone")
    block("ice", (13, 0.0, -20), (26.0, 0.04, 14.0), "ice", friction=0.05)
    for name, at, size in (("ramp up", (28, 0.0, -2), (5.0, 1.3, 7.0)),):
        add(name, place(at, 0.0, size), mesh("ramp"), "rigid_body: Some((kind: Fixed, mass: 0.0))",
            "collider: Some((shape: Mesh(convex: true), restitution: 0.0, friction: 0.5))")
    for i in range(18):
        level = 0 if i < 8 else 1 if i < 14 else 2
        n = [8, 6, 4][level]
        k = i - [0, 8, 14][level]
        add(f"crate {i}", place((-6 + (k - (n - 1) / 2) * 0.82, 0.4 + 0.8 * level, -26), 0.0, (0.8, 0.8, 0.8)),
            'mesh3d: Some((materials: [Some("materials/wood.soxmaterial")]))',
            "rigid_body: Some((kind: Dynamic, mass: 12.0))", solid((0.5, 0.5, 0.5)))
    for i in range(9):
        add(f"cone {i}", place((-26 + 5.0 * i, 0.31, 13.5)), mesh("cone"),
            "rigid_body: Some((kind: Dynamic, mass: 2.0))", solid((0.17, 0.29, 0.17)))
    (CONTENTS / "scenes" / "track.soxscene").write_text("(\n    instances: [\n" + "".join(out) + "    ],\n)\n")


if __name__ == "__main__":
    car("car", (0.55, 0.02, 0.02))
    car("rival", (0.8, 0.8, 0.82))
    truck()
    trailer()
    kart()
    buggy()
    person()
    cone()
    ramp()
    wheel("wheel_car", 0.34, 0.24, 0.21)
    wheel("wheel_truck", 0.5, 0.32, 0.27, spokes=8)
    wheel("wheel_kart", 0.14, 0.17, 0.075, spokes=3)
    wheel("wheel_buggy", 0.42, 0.3, 0.21, spokes=6, knobs=22)
    land()
    vehicle_files()
    scene()
