#!/usr/bin/env python3
"""Writes the demo's meshes, hair texture and scene.

    python3 tools/make_scene.py

Needs numpy and Pillow. Undoes what was changed in the scene with the editor.
The materials are written by hand: `contents/materials/`.
"""
import json
import math
import struct
from pathlib import Path

import numpy as np
from PIL import Image

CONTENTS = Path(__file__).resolve().parent.parent / "contents"
STILL = (0.0, 0.0, 0.0, 1.0)


# --- Shapes: arrays of points, normals, texture coordinates, triangles --------

def surface(points, normals, uvs, faces):
    return (np.asarray(points, "<f4"), np.asarray(normals, "<f4"), np.asarray(uvs, "<f4"),
            np.asarray(faces, "<u4").ravel())


def joined(*parts):
    first, faces = 0, []
    for p in parts:
        faces.append(p[3] + first)
        first += len(p[0])
    return (*(np.concatenate([p[i] for p in parts]) for i in range(3)), np.concatenate(faces))


def moved(shape, by=(0, 0, 0), size=1.0):
    return shape[0] * np.float32(size) + np.asarray(by, "<f4"), *shape[1:]


def lathe(profile, sides=96, closed=False):
    """Turns (radius, height) points, listed from the outside's top down, about Y."""
    p = np.array(profile, float)
    if closed:
        p = np.vstack([p, p[:1]])
    along = np.gradient(p, axis=0)
    if closed:
        along[0] = along[-1] = p[1] - p[-2]
    n = np.stack([-along[:, 1], along[:, 0]], 1)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    a = np.linspace(0, 2 * np.pi, sides + 1)
    c, s = np.cos(a), np.sin(a)
    points = np.stack([p[:, :1] * c, np.repeat(p[:, 1:], sides + 1, 1), p[:, :1] * s], 2)
    normals = np.stack([n[:, :1] * c, np.repeat(n[:, 1:], sides + 1, 1), n[:, :1] * s], 2)
    v = np.linspace(0, 1, len(p))
    uvs = np.stack(np.meshgrid(a / (2 * np.pi), v), 2)
    return surface(points.reshape(-1, 3), normals.reshape(-1, 3), uvs.reshape(-1, 2),
                   quads(len(p) - 1, sides))


def quads(rows, columns):
    r, c = np.mgrid[0:rows, 0:columns]
    a = (r * (columns + 1) + c).ravel()
    b = a + columns + 1
    return np.stack([a, a + 1, b, a + 1, b + 1, b], 1)


def ball(rings=48, sides=96):
    a = np.linspace(0, np.pi, rings + 1)
    points, _, uvs, faces = lathe(np.stack([0.5 * np.sin(a), 0.5 * np.cos(a)], 1), sides)
    return points, points * 2, uvs, faces


def faceted(corners, polygons):
    """Flat faces, wound so that they look away from the middle."""
    corners, points, normals, faces = np.asarray(corners, float), [], [], []
    for polygon in polygons:
        q = corners[list(polygon)]
        n = np.cross(q[1] - q[0], q[2] - q[0])
        if n @ q.mean(0) < 0:
            q, n = q[::-1], -n
        first = len(points)
        points += list(q)
        normals += [n / np.linalg.norm(n)] * len(q)
        faces += [(first, first + i, first + i + 1) for i in range(1, len(q) - 1)]
    return surface(points, normals, np.zeros((len(points), 2)), faces)


def diamond():
    """A round brilliant, one meter across, the point down."""
    def ring(count, radius, height, shift=0.0):
        a = (np.arange(count) + shift) * 2 * np.pi / count
        return [(radius * math.cos(x), height, radius * math.sin(x)) for x in a]
    table, star, girdle = ring(8, 0.28, 0.16), ring(8, 0.4, 0.09, 0.5), ring(16, 0.5, 0.0)
    corners = [*table, *star, *girdle, (0.0, -0.43, 0.0)]
    faces = [tuple(range(8))]
    for i in range(8):
        j = (i + 1) % 8
        g = [16 + (2 * i + k) % 16 for k in range(3)]
        faces += [(i, j, 8 + i), (8 + i, g[0], g[1]), (8 + i, g[1], g[2]), (i, 8 + i, g[0]),
                  (j, 8 + i, g[2]), (32, g[0], g[1]), (32, g[1], g[2])]
    return faceted(corners, faces)


# --- Shapes out of a distance field ------------------------------------------

def blend(a, b, soft):
    h = np.clip(0.5 + 0.5 * (b - a) / soft, 0, 1)
    return b + (a - b) * h - soft * h * (1 - h)


def without(a, b, soft):
    return -blend(-a, b, soft)


def egg(p, center, radii, power=2.0):
    """Distance, roughly, to a ball stretched to `radii`; boxier as `power` grows."""
    q = np.abs((p - np.asarray(center, float)) / radii)
    k = (q ** power).sum(-1) ** (1 / power)
    return (k - 1) * min(radii) * np.clip(k, 0.6, 1.0)


def capsule(p, a, b, radius):
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * (b - a), axis=-1) - radius


def meshed(field, low, high, cell):
    """The surface where `field` is zero."""
    low = np.asarray(low, float)
    shape = np.ceil((np.asarray(high) - low) / cell).astype(int) + 1
    grid = np.stack(np.meshgrid(*(np.arange(n) for n in shape), indexing="ij"), -1) * cell + low
    d = field(grid).astype(np.float32)
    inside = d < 0
    cells = tuple(n - 1 for n in shape)
    total, crossings = np.zeros((*cells, 3), np.float32), np.zeros(cells, np.int32)
    corner = lambda a, o: a[tuple(slice(o[i], o[i] + cells[i]) for i in range(3))]
    offsets = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    for a in offsets:
        for axis in range(3):
            if a[axis]:
                continue
            b = tuple(v + (i == axis) for i, v in enumerate(a))
            da, db = corner(d, a), corner(d, b)
            cut = corner(inside, a) != corner(inside, b)
            t = np.where(cut, da / np.where(cut, da - db, 1), 0)
            for i in range(3):
                total[..., i] += np.where(cut, a[i] + (t if i == axis else 0), 0)
            crossings += cut
    used = crossings > 0
    index = np.full(cells, -1)
    index[used] = np.arange(used.sum())
    points = (np.argwhere(used) + total[used] / crossings[used][:, None]) * cell + low
    e = cell * 0.5
    slope = lambda p: np.stack([field(p + e * u) - field(p - e * u) for u in np.eye(3)], -1)
    for _ in range(3):
        g = slope(points) / (2 * e)
        points -= g * (field(points) / np.maximum((g * g).sum(-1), 1e-6))[:, None]
    n = slope(points)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    faces = []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        cut = np.take(inside, range(shape[axis] - 1), axis) != np.take(inside, range(1, shape[axis]), axis)
        at = np.argwhere(cut)
        at = at[(at[:, u] > 0) & (at[:, v] > 0) & (at[:, u] < shape[u] - 1) & (at[:, v] < shape[v] - 1)]
        step = np.eye(3, dtype=int)
        q = np.stack([index[tuple((at - du * step[u] - dv * step[v]).T)]
                      for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0))], 1)
        flip = ~inside[tuple(at.T)]
        q[flip] = q[flip][:, ::-1]
        faces += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    uvs = np.stack([np.arctan2(points[:, 2], points[:, 0]) / (2 * np.pi) + 0.5, -points[:, 1]], 1)
    return surface(points, n, uvs, np.concatenate(faces))


WHEELS = (-1.32, 1.36)


def car_body(p):
    lower = egg(p, (0.0, 0.62, 0.0), (2.12, 0.36, 0.88), 4.0)
    nose = egg(p, (1.2, 0.72, 0.0), (0.95, 0.24, 0.74), 2.6)
    d = blend(lower, nose, 0.12)
    d = blend(d, egg(p, (-0.32, 0.93, 0.0), (1.28, 0.47, 0.71), 2.7), 0.1)
    d = without(d, p[..., 1] - 0.24, 0.03)
    for x in WHEELS:
        side = np.hypot(p[..., 0] - x, p[..., 1] - 0.34) - 0.41
        d = without(d, np.maximum(side, 0.55 - np.abs(p[..., 2])), 0.03)
        lip = np.hypot(np.hypot(p[..., 0] - x, p[..., 1] - 0.34) - 0.44, np.abs(p[..., 2]) - 0.84) - 0.03
        d = blend(d, np.maximum(lip, 0.4 - p[..., 1]), 0.05)
    return d


def car_windows(p):
    """Panes a few millimeters proud of the cabin."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    shell = egg(p, (-0.32, 0.93, 0.0), (1.285, 0.475, 0.715), 2.7)
    soft = lambda *sides: np.logaddexp.reduce([s * 60 for s in sides], axis=0) / 60
    low, high = 1.0 - y, y - 1.31
    doors = np.minimum(soft(low, high, 0.52 - np.abs(z), -0.24 - x, x - 0.55),
                       soft(low, high, 0.52 - np.abs(z), -1.05 - x, x + 0.34))
    front = soft(low, high, np.abs(z) - 0.5, 0.52 - x)
    back = soft(low, y - 1.28, np.abs(z) - 0.46, x + 1.2)
    return without(np.maximum(shell, np.minimum(np.minimum(doors, front), back)),
                   shell + 0.03, 0.005)


HEAD = (0.0, 1.62, 0.0)


def bust(p):
    """Life size, looking along +Z."""
    x, y, z = np.abs(p[..., 0]), p[..., 1] - HEAD[1], p[..., 2]
    q = np.stack([x, y, z], -1)
    d = blend(egg(q, (0, 0.035, -0.012), (0.076, 0.092, 0.095)), egg(q, (0, -0.045, 0.02), (0.056, 0.078, 0.068)), 0.04)
    d = blend(d, egg(q, (0.034, -0.022, 0.058), (0.024, 0.018, 0.02)), 0.03)  # cheeks
    d = blend(d, egg(q, (0.0, -0.105, 0.062), (0.022, 0.016, 0.017)), 0.03)  # chin
    d = blend(d, capsule(q, (0.012, 0.03, 0.077), (0.045, 0.026, 0.062), 0.007), 0.018)  # brow
    d = blend(d, capsule(q, (0.0, 0.018, 0.084), (0.0, -0.022, 0.102), 0.006), 0.014)  # nose
    d = blend(d, egg(q, (0.0, -0.025, 0.1), (0.0085, 0.008, 0.0095)), 0.008)
    d = blend(d, egg(q, (0.0105, -0.028, 0.09), (0.0065, 0.006, 0.0085)), 0.006)
    d = without(d, egg(q, (0.005, -0.034, 0.094), (0.003, 0.003, 0.005)), 0.004)
    d = without(d, egg(q, (0.031, 0.006, 0.092), (0.018, 0.0125, 0.014)), 0.014)  # sockets
    d = blend(d, egg(q, (0.031, 0.007, 0.0665), (0.0145, 0.0125, 0.0145)), 0.004)  # lids
    d = without(d, egg(q, (0.031, 0.005, 0.082), (0.0115, 0.0042, 0.012)), 0.002)
    d = blend(d, capsule(q, (0.0, -0.0535, 0.0905), (0.019, -0.0575, 0.079), 0.0042), 0.006)  # lips
    d = blend(d, capsule(q, (0.0, -0.066, 0.089), (0.015, -0.063, 0.08), 0.0052), 0.006)
    d = without(d, capsule(q, (0.0, -0.0595, 0.0975), (0.023, -0.0595, 0.082), 0.0012), 0.003)
    # Ears: thin leaves with a rim, leaning away from the head.
    out = np.stack([x - 0.0745, y + 0.002, z + 0.012], -1)
    lean = math.radians(56)
    thick = out[..., 0] * math.cos(lean) + out[..., 2] * math.sin(lean)
    back = -out[..., 0] * math.sin(lean) + out[..., 2] * math.cos(lean)
    oval = np.hypot((back + 0.02) / 0.62, out[..., 1]) - 0.03
    leaf = np.maximum(oval, np.abs(thick - 0.006) - 0.0017)
    rim = np.hypot(oval + 0.002, thick - 0.007) - 0.0031
    d = blend(d, blend(leaf, rim, 0.003), 0.004)
    d = blend(d, capsule(q, (0, -0.09, -0.02), (0, -0.2, -0.03), 0.051), 0.03)  # neck
    shoulders = capsule(q, (0.0, -0.265, -0.035), (0.15, -0.275, -0.035), 0.062)
    d = blend(d, shoulders, 0.06)
    d = blend(d, egg(q, (0.0, -0.33, -0.015), (0.17, 0.12, 0.092)), 0.05)
    return without(d, y + 0.36, 0.004)


def hair(cards=2600, joints=12):
    """Cards of strands that leave the scalp and fall along the head."""
    rng = np.random.default_rng(5)
    parts = []
    middle = np.array([0, 0.035, -0.012])
    scalp = lambda p: egg(p, middle, (0.079, 0.096, 0.099))
    while len(parts) < cards:
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        root = middle + d * (0.076, 0.093, 0.096)
        # The hairline: over the forehead, behind the ears, down to the neck.
        if root[1] < np.interp(root[2], [-0.1, -0.035, 0.0, 0.03, 0.06, 0.09], [-0.045, -0.02, 0.05, 0.062, 0.08, 0.1]):
            continue
        # Short at the back and round the ears.
        length = np.interp(root[1], [-0.05, 0.03, 0.1], [0.018, 0.045, 0.125]) * rng.uniform(0.75, 1.1)
        step, lift = length / (joints - 1), rng.uniform(0.0, 0.007)
        way = d * 0.6 + (0.7 * d[0] + 0.25, 0.15, -0.5 * abs(d[2]) - 0.1)
        points, p = [root], root
        for _ in range(joints - 1):
            way = way + (0.0, -0.22, 0.0) + rng.normal(size=3) * 0.05
            way /= np.linalg.norm(way)
            p = p + way * step
            for _ in range(2):
                e = 1e-3
                g = np.array([scalp(p + e * u) - scalp(p - e * u) for u in np.eye(3)])
                p = p + g / np.linalg.norm(g) * max(0.0, 0.002 + lift * len(points) / joints - scalp(p))
            points.append(p)
        points = np.array(points)
        along = np.gradient(points, axis=0)
        away = points - middle
        away -= (away * along).sum(1)[:, None] / (along ** 2).sum(1)[:, None] * along
        away /= np.linalg.norm(away, axis=1)[:, None]
        side = np.cross(along, away)
        side /= np.linalg.norm(side, axis=1)[:, None]
        width = rng.uniform(0.005, 0.009) * np.linspace(1, 0.6, joints)[:, None]
        strip = np.stack([points - side * width / 2, points + side * width / 2], 1).reshape(-1, 3)
        u = rng.integers(8) / 8
        uvs = np.stack([np.tile([u, u + 0.125], joints), np.repeat(np.linspace(0, 1, joints), 2)], 1)
        faces = quads(joints - 1, 1)
        parts.append(surface(strip + HEAD, np.repeat(away, 2, 0), uvs, faces))
    return joined(*parts)


def hair_texture(size=512):
    """Strands from top to bottom; toward the tips fewer and fewer are left."""
    rng = np.random.default_rng(3)
    picture = np.zeros((size, size, 4), np.float32)
    picture[..., :3] = 0.55
    v = np.linspace(0, 1, size)
    columns = np.arange(size)
    for _ in range(330):
        x, bend = rng.uniform(0, size), rng.uniform(-6, 6)
        end, bright, wide = rng.uniform(0.55, 1.0), rng.uniform(0.55, 1.0), rng.uniform(0.8, 1.5)
        start = rng.uniform(0.0, 0.1)
        # Eight tufts side by side: a strand stays within its own.
        tuft = math.floor(x / size * 8) * size / 8
        center = tuft + np.clip(x - tuft + bend * v * v, 2, size / 8 - 3)
        cover = np.clip(wide - np.abs(columns[None] - center[:, None]), 0, 1) * ((v > start) & (v < end))[:, None]
        picture[..., :3] += cover[..., None] * (bright - picture[..., :3])
        picture[..., 3] = np.maximum(picture[..., 3], cover)
    Image.fromarray((picture * 255).astype(np.uint8)).save(CONTENTS / "textures" / "hair.png")


def write_mesh(name, shape):
    points, normals, uvs, faces = shape
    arrays = [(points, "VEC3", 5126, 34962), (normals, "VEC3", 5126, 34962), (uvs, "VEC2", 5126, 34962),
              (faces, "SCALAR", 5125, 34963)]
    blob, views, accessors = b"", [], []
    for array, kind, component, target in arrays:
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": array.nbytes, "target": target})
        accessors.append({"bufferView": len(views) - 1, "componentType": component, "count": len(array), "type": kind})
        blob += array.tobytes()
    accessors[0] |= {"min": points.min(0).tolist(), "max": points.max(0).tolist()}
    gltf = {"asset": {"version": "2.0", "generator": "make_scene.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"name": name, "mesh": 0}], "accessors": accessors, "bufferViews": views,
            "meshes": [{"name": name, "primitives": [
                {"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3}]}],
            "buffers": [{"byteLength": len(blob)}]}
    text = json.dumps(gltf, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(CONTENTS / "meshes" / f"{name}.glb", "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)))
        f.write(struct.pack("<II", len(text), 0x4E4F534A) + text)
        f.write(struct.pack("<II", len(blob), 0x004E4942) + blob)
    print(name, len(faces) // 3, "triangles")


def meshes():
    write_mesh("ball", ball())
    write_mesh("diamond", diamond())
    write_mesh("car body", meshed(car_body, (-2.3, 0.1, -1.05), (2.3, 1.5, 1.05), 0.03))
    write_mesh("car windows", meshed(car_windows, (-1.75, 0.95, -0.8), (1.1, 1.45, 0.8), 0.02))
    a = np.linspace(0, 2 * np.pi, 33)[:-1]
    write_mesh("tyre", lathe(np.stack([0.265 + 0.075 * np.sin(-a), 0.105 * np.cos(a)], 1), closed=True))
    write_mesh("rim", lathe([(0.0, 0.03), (0.06, 0.035), (0.075, 0.01), (0.17, -0.005), (0.19, 0.07), (0.205, 0.075),
                             (0.205, -0.08), (0.0, -0.08)], 48))
    write_mesh("head", meshed(bust, (-0.24, 1.25, -0.16), (0.24, 1.76, 0.12), 0.0035))
    write_mesh("hair", hair())
    # Blown glass: the wall is a pair of surfaces two millimeters apart.
    outside = [(0.036, 0.215), (0.041, 0.185), (0.0445, 0.155), (0.043, 0.13), (0.034, 0.11), (0.018, 0.098),
               (0.006, 0.09), (0.004, 0.075), (0.004, 0.03), (0.0055, 0.012), (0.018, 0.005), (0.036, 0.002),
               (0.036, 0.0), (0.0, 0.0)]
    inside = [(0.0, 0.104), (0.016, 0.106), (0.032, 0.115), (0.041, 0.133), (0.0425, 0.156), (0.039, 0.185),
              (0.0345, 0.2145)]
    write_mesh("wine glass", lathe(smooth(inside + outside)))
    write_mesh("wine", lathe(smooth([(0.0, 0.153), (0.0415, 0.153), (0.0403, 0.134), (0.031, 0.1165), (0.0155, 0.1078),
                                     (0.0, 0.106)], 3)))
    bottle = [(0.0135, 0.30), (0.0135, 0.23), (0.018, 0.21), (0.034, 0.185), (0.0375, 0.165), (0.0375, 0.02),
              (0.035, 0.006), (0.0, 0.004)]
    write_mesh("bottle", lathe(smooth(bottle, 5)))


def smooth(profile, detail=6):
    """Catmull-Rom through the points."""
    p = np.array(profile, float)
    q = np.vstack([p[:1], p, p[-1:]])
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for t in np.arange(detail) / detail:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.array([*out, p[-1]])
    out[:, 0] = np.maximum(out[:, 0], 0.0)
    return out


# --- The scene -------------------------------------------------------------------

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
        q = product([s if i == axis else 0.0 for i in range(3)] + [c], q)
    return tuple(q)


def product(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def placed(at, rotation=STILL, scale=(1.0, 1.0, 1.0)):
    at, scale = tuple(map(float, at)), tuple(map(float, scale))
    return f"Some((transform: (translation: {ron(at)}, rotation: {ron(rotation)}, scale: {ron(scale)})))"


def mesh(material, path=None):
    parts = [f'mesh_path: Some("meshes/{path}.glb")'] if path else []
    parts.append(f'materials: [Some("materials/{material}.soxmaterial")]')
    return f"Some(({', '.join(parts)}))"


def entity(name, children=(), **slots):
    fields = [f'name: "{name}"'] + [f"{k}: {v}" for k, v in slots.items()]
    if children:
        fields.append(f"children: [{', '.join(children)}]")
    return f"({', '.join(fields)})"


def block(name, low, high, material):
    low, high = np.minimum(low, high).astype(float), np.maximum(low, high).astype(float)
    return entity(name, scene_entity=placed((low + high) / 2, scale=high - low), mesh3d=mesh(material))


def thing(name, path, material, at=(0, 0, 0), rotation=STILL, size=1.0):
    return entity(name, scene_entity=placed(at, rotation, (size,) * 3), mesh3d=mesh(material, path))


TABLE = 0.9


def stands(kind):
    """What the demo shows; `kind` picks the folder of the materials."""
    m = lambda name: f"{kind}/{name}"
    wheels = []
    for i, x in enumerate(WHEELS):
        for side in (-1, 1):
            at, flat = (x, 0.34, side * 0.76), turn(x=90.0 * side)
            wheels += [thing(f"tyre {i} {side}", "tyre", "rubber", at, flat),
                       thing(f"rim {i} {side}", "rim", "chrome", at, flat)]
    # On the skin of the nose.
    x = np.linspace(1.0, 2.3, 600)
    front = x[car_body(np.stack([x, 0 * x + 0.74, 0 * x + 0.5], -1)) < 0].max()
    lamps = [thing(f"headlight {side}", "ball", m("headlight"), (front - 0.02, 0.74, side * 0.5), size=0.22) for side in (-1, 1)]
    bulbs = [thing(f"bulb {side}", "ball", "bulb", (front + 0.035, 0.74, side * 0.5), size=0.06) for side in (-1, 1)]
    car = [thing("body", "car body", m("car paint")), thing("windows", "car windows", "dark window"),
           *wheels, *lamps, *bulbs]
    eyes = [thing(f"eye {side}", "ball", m("eye"), (side * 0.031, 1.6265, 0.0655), size=0.026) for side in (-1, 1)]
    irises = [thing(f"iris {side}", "ball", "iris", (side * 0.031, 1.626, 0.0735), size=0.0125) for side in (-1, 1)]
    portrait = [thing("skin", "head", m("skin")), thing("hair", "hair", m("hair")), *eyes, *irises]
    on = lambda x, y, z: (x, TABLE + y, z)
    glasses = [
        thing("solid ball", "ball", m("solid glass"), on(-0.42, 0.09, 0.02), size=0.18),
        thing("wine glass", "wine glass", m("thin glass"), on(-0.2, 0.0, 0.02)),
        thing("wine", "wine", m("wine"), on(-0.2, 0.0, 0.02)),
        thing("bottle", "bottle", m("bottle glass"), on(-0.06, 0.0, -0.12)),
        thing("diamond", "diamond", m("diamond"), on(0.08, 0.052, 0.09), turn(x=24, y=12), size=0.12),
        entity("frosted pane", scene_entity=placed(on(0.3, 0.13, 0.0), turn(y=-12), (0.24, 0.26, 0.008)),
               mesh3d=mesh(m("frosted glass"))),
        thing("amber ball", "ball", m("amber"), on(0.52, 0.06, 0.07), size=0.12),
    ]
    return [
        entity(f"car {kind}", car, scene_entity=placed((-6.0, 0.0, 0.0), turn(y=-35))),
        entity(f"portrait {kind}", portrait, scene_entity=placed((0.0, 0.0, 0.0))),
        entity(f"glass {kind}", glasses, scene_entity=placed((4.0, 0.0, 0.0))),
    ]


def scene():
    entities = [
        entity("camera", scene_entity=placed((-2.6, 1.35, 4.2), turn(x=-9, y=36)),
               camera3d="Some((active: true, fov_y_radians: 0.75, z_near: 0.02, z_far: 500.0,"
                        " clear_color: (0.0, 0.0, 0.0, 1.0)))"),
        entity("sun", directional_light="Some((direction: (-0.45, -0.75, -0.5), color: (1.0, 0.95, 0.88),"
                                        " intensity: 1.6, cast_shadows: true))"),
        entity("sky", scene_entity=placed((0, 0, 0)),
               dynamic_sky="Some((time_of_day: 8.0, day_length_minutes: 0.0, clouds: (coverage: 0.35)))"),
        block("ground", (-60, -0.4, -60), (60, -0.02, 60), "ground"),
        block("car floor", (-9.5, -0.3, -3.2), (-2.6, 0.0, 3.0), "floor"),
        block("portrait floor", (-1.6, -0.3, -2.0), (1.6, 0.0, 3.0), "floor"),
        block("table", (3.2, 0.0, -0.4), (4.8, TABLE, 0.35), "table"),
        # What the glass bends: an alphabet of colours.
        *[block(f"stripe {i}", (3.2 + 0.1 * i, TABLE, -0.62), (3.3 + 0.1 * i, TABLE + 0.75, -0.6), f"stripe {i % 4}")
          for i in range(16)],
        # A booth, open to the front, so that the lamp has something to do.
        block("portrait wall", (-1.6, 0.0, -2.1), (1.6, 3.0, -2.0), "dark wall"),
        block("left side", (-1.7, 0.0, -2.1), (-1.6, 3.0, 1.2), "dark wall"),
        block("right side", (1.6, 0.0, -2.1), (1.7, 3.0, 1.2), "dark wall"),
        block("booth roof", (-1.7, 3.0, -2.1), (1.7, 3.1, 1.2), "dark wall"),
        # The script turns it round the head.
        entity("lamp", [thing("lamp bulb", "ball", "bulb", size=0.05)], scene_entity=placed((0.5, 1.63, -0.55)),
               point_light="Some((color: (1.0, 0.86, 0.7), intensity: 3.5, range: 6.0, cast_shadows: true))"),
        entity("fill", scene_entity=placed((-0.9, 2.1, 1.5)),
               point_light="Some((color: (0.85, 0.92, 1.0), intensity: 0.5, range: 5.0))"),
        *stands("new"),
        *stands("plain"),
    ]
    lines = [f"        (\n            overrides: {e},\n        ),\n" for e in entities]
    (CONTENTS / "scenes" / "studio.soxscene").write_text("(\n    instances: [\n" + "".join(lines) + "    ],\n)\n",
                                                         newline="\n")
    print(len(entities), "entities")


if __name__ == "__main__":
    hair_texture()
    meshes()
    scene()
