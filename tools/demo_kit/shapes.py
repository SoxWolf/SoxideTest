"""Meshes put together from boxes, turned profiles, tubes and tiles.

Everything is in metres, +Y is up. A mesh holds one part per material, in the
order the materials are first used; texture coordinates are in metres too and
are divided by the size of the material's picture, so one picture has the same
scale on every object.
"""
import json
import struct
from pathlib import Path

import numpy as np

UP = np.array([0.0, 1.0, 0.0])


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def turn(degrees, axis="y"):
    """Rotation matrix about a main axis."""
    a = np.radians(degrees)
    c, s = np.cos(a), np.sin(a)
    return np.array({
        "x": [[1, 0, 0], [0, c, -s], [0, s, c]],
        "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
        "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]],
    }[axis], float)


def along(direction, roll=0.0):
    """Rotation that lays the X axis along `direction`."""
    x = unit(direction)
    z = np.cross(x, UP)
    z = unit(z) if np.linalg.norm(z) > 1e-6 else np.array([0.0, 0.0, 1.0])
    return np.column_stack([x, np.cross(z, x), z]) @ turn(roll, "x")


class Part:
    def __init__(self):
        self.points, self.normals, self.uvs, self.faces, self.count = [], [], [], [], 0

    def add(self, points, normals, uvs, faces):
        self.points.append(np.asarray(points, float))
        self.normals.append(np.asarray(normals, float))
        self.uvs.append(np.asarray(uvs, float))
        self.faces.append(np.asarray(faces, int).reshape(-1, 3) + self.count)
        self.count += len(points)


class Mesh:
    """Parts by material. `sizes`: metres one picture of a material covers."""

    def __init__(self, sizes=None, seed=1):
        self.parts, self.sizes, self.rng = {}, sizes or {}, np.random.default_rng(seed)

    def add(self, material, points, normals, uvs, faces):
        size = self.sizes.get(material, 1.0)
        self.parts.setdefault(material, Part()).add(points, unit(normals), np.asarray(uvs, float) / size, faces)

    def put(self, other, at=(0, 0, 0), rotation=None, scale=1.0):
        """A copy of `other` here."""
        r = np.eye(3) if rotation is None else rotation
        for material, part in other.parts.items():
            mine = self.parts.setdefault(material, Part())
            mine.add(np.concatenate(part.points) * scale @ r.T + np.asarray(at, float),
                     np.concatenate(part.normals) @ r.T, np.concatenate(part.uvs), np.concatenate(part.faces))

    # --- Solids ---------------------------------------------------------

    def box(self, material, at, size, rotation=None, bevel=0.008, grain=None):
        """A box with rounded edges around its centre `at`. The picture's V
        axis runs along `grain`, an axis number: the longest side without it.
        Without a `bevel` it has 12 triangles instead of 44.
        Every box shows another piece of the picture."""
        half = np.asarray(size, float) / 2
        b = min(bevel, 0.45 * 2 * half.min())
        r = np.eye(3) if rotation is None else rotation
        grain = int(np.argmax(half)) if grain is None else grain
        shift = self.rng.uniform(0, 7, 2)
        points, normals, uvs, faces, corner = [], [], [], [], {}
        for axis in range(3):
            u, v = (axis + 1) % 3, (axis + 2) % 3
            for side in (-1, 1):
                first = len(points)
                for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = np.zeros(3)
                    p[axis], p[u], p[v] = side * half[axis], su * (half[u] - b), sv * (half[v] - b)
                    signs = np.zeros(3, int)
                    signs[axis], signs[u], signs[v] = side, su, sv
                    corner[(axis, *signs)] = len(points)
                    points.append(p)
                    normals.append(np.eye(3)[axis] * side)
                    across = v if u == grain else u
                    lengthways = grain if grain in (u, v) else v
                    uvs.append((p[across] + shift[0], p[lengthways] + shift[1]))
                quad = [first, first + 1, first + 2, first, first + 2, first + 3]
                faces.extend(quad if side > 0 else quad[::-1])
        points, normals = np.array(points), np.array(normals)
        if b <= 0:
            self.add(material, points @ r.T + np.asarray(at, float), normals @ r.T, uvs, faces)
            return

        def outward(ids):
            a, c, d = points[list(ids)]
            faces.extend(ids if np.cross(c - a, d - a) @ (a + c + d) > 0 else ids[::-1])

        for axis in range(3):
            u, v = (axis + 1) % 3, (axis + 2) % 3
            for su in (-1, 1):
                for sv in (-1, 1):
                    ends = []
                    for s in (-1, 1):
                        signs = [0, 0, 0]
                        signs[axis], signs[u], signs[v] = s, su, sv
                        ends.append((corner[(u, *signs)], corner[(v, *signs)]))
                    (a, c), (d, e) = ends
                    outward((a, c, e))
                    outward((a, e, d))
        for signs in np.ndindex(2, 2, 2):
            signs = tuple(2 * s - 1 for s in signs)
            outward(tuple(corner[(axis, *signs)] for axis in range(3)))
        self.add(material, points @ r.T + np.asarray(at, float), normals @ r.T, uvs, faces)

    def beam(self, material, a, b, wide, tall, roll=0.0, bevel=0.012):
        """A squared timber from `a` to `b`."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        self.box(material, (a + b) / 2, (np.linalg.norm(b - a), tall, wide), along(b - a, roll), bevel, grain=0)

    def grid(self, material, points, uvs, flip=False, normals=None, closed=False):
        """A smooth skin over rows of points, `points[row, column]`."""
        points = np.asarray(points, float)
        rows, columns = points.shape[:2]
        if normals is None:
            down = np.gradient(points, axis=0)
            if closed:
                wide = np.concatenate([points[:, -2:-1], points, points[:, 1:2]], 1)
                over = (wide[:, 2:] - wide[:, :-2]) / 2
            else:
                over = np.gradient(points, axis=1)
            normals = np.cross(over, down) * (-1 if flip else 1)
        i = np.arange(rows * columns).reshape(rows, columns)
        a, b, c, d = i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]
        faces = np.stack([a, b, c, a, c, d], -1).reshape(-1, 3)
        self.add(material, points.reshape(-1, 3), np.asarray(normals).reshape(-1, 3),
                 np.asarray(uvs, float).reshape(-1, 2), faces[:, ::-1] if flip else faces)

    def lathe(self, material, profile, at=(0, 0, 0), sides=24, rotation=None, crease=35.0):
        """`(radius, height)` points turned around the Y axis, from bottom to
        top seen from outside. Corners sharper than `crease` stay sharp."""
        profile = np.asarray(profile, float)
        steps = np.diff(profile, axis=0)
        out = unit(np.column_stack([steps[:, 1], -steps[:, 0]]))
        rows, cut = [], np.cos(np.radians(crease))
        length = np.concatenate([[0], np.cumsum(np.linalg.norm(steps, axis=1))])
        for i in range(len(steps)):
            before = out[i] + out[i - 1] if i and out[i] @ out[i - 1] > cut else out[i]
            after = out[i] + out[i + 1] if i + 1 < len(out) and out[i] @ out[i + 1] > cut else out[i]
            rows.append(((i, before), (i + 1, after)))
        angle = np.linspace(0, 2 * np.pi, sides + 1)
        ring = np.column_stack([np.cos(angle), np.zeros(sides + 1), -np.sin(angle)])
        r = np.eye(3) if rotation is None else rotation
        round_ = 2 * np.pi * max(profile[:, 0].max(), 1e-3)
        for pair in rows:
            points = np.array([ring * profile[i][0] + UP * profile[i][1] for i, _ in pair])
            normals = np.array([ring * n[0] + UP * n[1] for _, n in pair])
            uvs = [[(a / (2 * np.pi) * round_, length[i]) for a in angle] for i, _ in pair]
            self.grid(material, points @ r.T + np.asarray(at, float), uvs, normals=normals @ r.T)

    def tube(self, material, path, radius, sides=8, closed_ends=True):
        """A round bar along `path`; `radius` may be a list, one per point."""
        path = np.asarray(path, float)
        radius = np.broadcast_to(radius, len(path))
        way = unit(np.gradient(path, axis=0))
        side = np.cross(way[0], [0.31, 0.2, 0.93] if abs(way[0][2]) < 0.8 else [0.9, 0.3, 0.1])
        angle, rows, uvs, long = np.linspace(0, 2 * np.pi, sides + 1), [], [], 0.0
        for i, p in enumerate(path):
            side = unit(side - way[i] * (side @ way[i]))
            other = np.cross(way[i], side)
            rows.append(p + radius[i] * (np.outer(np.cos(angle), side) + np.outer(np.sin(angle), other)))
            long += np.linalg.norm(p - path[i - 1]) if i else 0.0
            uvs.append([(a * radius[0], long) for a in angle])
        rows = np.array(rows)
        self.grid(material, rows, uvs, normals=rows - path[:, None])
        if closed_ends:
            for i, sign in ((0, -1), (-1, 1)):
                self.polygon(material, rows[i][:-1][::sign], way[i] * sign)

    def polygon(self, material, corners, normal=None, shift=(0.0, 0.0)):
        """Flat and convex, corners counter-clockwise from outside."""
        corners = np.asarray(corners, float)
        if normal is None:
            normal = sum(np.cross(corners[i] - corners[0], corners[i + 1] - corners[0])
                         for i in range(1, len(corners) - 1))
        n = unit(normal)
        u = np.cross(UP, n)
        u = unit(u) if np.linalg.norm(u) > 0.05 else np.array([1.0, 0.0, 0.0])
        v = np.cross(n, u)
        uvs = np.column_stack([corners @ u + shift[0], -(corners @ v) + shift[1]])
        faces = [(0, i, i + 1) for i in range(1, len(corners) - 1)]
        self.add(material, corners, np.tile(n, (len(corners), 1)), uvs, faces)

    def picture(self, material, corners):
        """A quad that shows the whole picture once: lower left, lower right,
        upper right, upper left."""
        corners = np.asarray(corners, float)
        n = np.cross(corners[1] - corners[0], corners[3] - corners[0])
        size = self.sizes.get(material, 1.0)
        self.add(material, corners, np.tile(n, (4, 1)), np.array([(0, 1), (1, 1), (1, 0), (0, 0)]) * size,
                 [(0, 1, 2), (0, 2, 3)])

    def wall(self, material, corner, right, wide, tall, holes=(), deep=0.22, reveal=None):
        """A wall with openings, seen from outside: `corner` is its lower left
        end, `right` the way it runs. Holes are `(left, bottom, wide, tall)`,
        their sides go `deep` metres inwards."""
        corner, right = np.asarray(corner, float), unit(right)
        n = np.cross(right, UP)
        xs = sorted({0.0, wide, *(h[0] for h in holes), *(h[0] + h[2] for h in holes)})
        ys = sorted({0.0, tall, *(h[1] for h in holes), *(h[1] + h[3] for h in holes)})
        spot = lambda x, y, d=0.0: corner + right * x + UP * y - n * d
        for x0, x1 in zip(xs, xs[1:]):
            for y0, y1 in zip(ys, ys[1:]):
                mx, my = (x0 + x1) / 2, (y0 + y1) / 2
                if not any(h[0] < mx < h[0] + h[2] and h[1] < my < h[1] + h[3] for h in holes):
                    self.polygon(material, [spot(x0, y0), spot(x1, y0), spot(x1, y1), spot(x0, y1)], n)
        for x, y, w, t in holes:
            a, b, c, d = (x, y), (x + w, y), (x + w, y + t), (x, y + t)
            for p, q in ((a, b), (b, c), (c, d), (d, a)):
                self.polygon(reveal or material, [spot(*p), spot(*q), spot(*q, deep), spot(*p, deep)])

    # --- File -----------------------------------------------------------

    def materials(self):
        return list(self.parts)

    def triangles(self):
        return sum(len(f) for p in self.parts.values() for f in p.faces)

    def write(self, path):
        blob, views, accessors, primitives = bytearray(), [], [], []

        def put(array, kind, component, target, bounds=False):
            data = array.tobytes()
            views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": target})
            blob.extend(data)
            item = {"bufferView": len(views) - 1, "componentType": component, "count": len(array), "type": kind}
            if bounds:
                item["min"], item["max"] = array.min(0).tolist(), array.max(0).tolist()
            accessors.append(item)
            return len(accessors) - 1

        for slot, part in enumerate(self.parts.values()):
            floats = lambda rows: np.concatenate(rows).astype("<f4")
            primitives.append({"material": slot, "attributes": {
                "POSITION": put(floats(part.points), "VEC3", 5126, 34962, True),
                "NORMAL": put(floats(part.normals), "VEC3", 5126, 34962),
                "TEXCOORD_0": put(floats(part.uvs), "VEC2", 5126, 34962),
            }, "indices": put(np.concatenate(part.faces).astype("<u4").reshape(-1), "SCALAR", 5125, 34963)})
        name = Path(path).stem
        gltf = {
            "asset": {"version": "2.0", "generator": "demo_kit"},
            "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": name, "mesh": 0}],
            "meshes": [{"name": name, "primitives": primitives}],
            "materials": [{"name": m} for m in self.parts],
            "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(blob)}],
        }
        text = json.dumps(gltf, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)))
            f.write(struct.pack("<II", len(text), 0x4E4F534A) + text)
            f.write(struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))
        print(f"{name}: {self.triangles()} triangles, {len(self.parts)} materials")


def described(path):
    """What the head of a mesh file says."""
    with open(path, "rb") as f:
        size = struct.unpack("<5I", f.read(20))[3]
        return json.loads(f.read(size))


def materials_of(path):
    """The names of the materials in a mesh file, in its order."""
    return [m["name"] for m in described(path).get("materials", [])]


def triangles_of(path):
    about = described(path)
    return sum(about["accessors"][p["indices"]]["count"] for m in about["meshes"] for p in m["primitives"]) // 3
