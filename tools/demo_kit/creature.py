"""Animals with a skeleton: one smooth skin over bones, and a .glb that moves.

`Rig` holds the bones, how they sway while nothing happens, and writes the
file. `Flesh` grows a skin around them from tapered limbs and balls that melt
into each other. Lengths in metres, feet at y = 0, looking along +Z.
"""
import json
import struct

import numpy as np

from .shapes import UP, unit


# --- Turns as (x, y, z, w) ---------------------------------------------------

def turned(axis, degrees):
    a = np.radians(degrees) / 2
    return np.array([*(unit(np.asarray(axis, float)) * np.sin(a)), np.cos(a)])


def mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])


def inverse(q):
    return q * np.array([-1, -1, -1, 1])


def matrix(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def up_along(d):
    """The turn that points +Y along `d`, as modelling tools lay bones."""
    d = unit(np.asarray(d, float))
    return turned([1, 0, 0], 180) if d[1] < -0.9999 else unit(np.array([*np.cross(UP, d), 1 + d[1]]))


class Rig:
    def __init__(self, name):
        self.name, self.bones, self.index, self.ends = name, [], {}, {}
        self.parts, self.sway = {}, []

    def bone(self, name, parent, at, to):
        at, to = np.array(at, float), np.array(to, float)
        self.index[name] = len(self.bones)
        self.ends[name] = at, to
        self.bones.append((name, self.index.get(parent), at, up_along(to - at)))

    def idle(self, name, axis, degrees, speed=1, phase=0.0):
        """Sway a bone about a world axis, `speed` times per loop."""
        self.sway.append((name, axis, degrees, speed, phase))

    def add(self, material, points, normals, uvs, faces, follows):
        """Part of the skin; `follows`: one row a point, one column a bone."""
        most = np.argsort(-follows, 1)[:, :4]
        share = np.take_along_axis(follows, most, 1)
        share = share / share.sum(1, keepdims=True)
        most = np.where(share > 0, most, 0)
        self.parts.setdefault(material, []).append((points, unit(normals), uvs, np.reshape(faces, -1), most, share))

    def put(self, material, mesh, bone):
        """A stiff `shapes.Mesh` on one bone."""
        for part in mesh.parts.values():
            points = np.concatenate(part.points)
            follows = np.zeros((len(points), len(self.bones)))
            follows[:, self.index[bone]] = 1
            self.add(material, points, np.concatenate(part.normals), np.concatenate(part.uvs), np.concatenate(part.faces), follows)

    def materials(self):
        return list(self.parts)

    def write(self, path, seconds=4.0, keys=33):
        blob, views, accessors = bytearray(), [], []

        def put(array, kind, component, target=None, bounds=False):
            data = array.tobytes()
            blob.extend(b"\0" * (-len(blob) % 4))
            views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), **({"target": target} if target else {})})
            blob.extend(data)
            item = {"bufferView": len(views) - 1, "componentType": component, "count": len(array), "type": kind}
            if bounds:
                flat = array.reshape(len(array), -1)
                item["min"], item["max"] = flat.min(0).tolist(), flat.max(0).tolist()
            accessors.append(item)
            return len(accessors) - 1

        nodes, binds = [], []
        for name, up, at, q in self.bones:
            t, r = at, q
            if up is not None:
                _, _, above, aq = self.bones[up]
                t, r = matrix(aq).T @ (at - above), mul(inverse(aq), q)
            nodes.append({"name": name, "translation": t.tolist(), "rotation": r.tolist()})
            m = np.eye(4)
            m[:3, :3], m[:3, 3] = matrix(q).T, -matrix(q).T @ at
            binds.append(m.T)
        for i, (_, up, _, _) in enumerate(self.bones):
            if up is not None:
                nodes[up].setdefault("children", []).append(i)
        nodes.append({"name": self.name, "mesh": 0, "skin": 0})
        primitives = []
        for number, pieces in enumerate(self.parts.values()):
            first = np.cumsum([0, *(len(p[0]) for p in pieces)])
            column = lambda i, kind: np.concatenate([p[i] for p in pieces]).astype(kind)
            faces = np.concatenate([p[3] + f for p, f in zip(pieces, first)]).astype("<u4")
            primitives.append({"material": number, "attributes": {
                "POSITION": put(column(0, "<f4"), "VEC3", 5126, 34962, True), "NORMAL": put(column(1, "<f4"), "VEC3", 5126, 34962),
                "TEXCOORD_0": put(column(2, "<f4"), "VEC2", 5126, 34962), "JOINTS_0": put(column(4, "<u2"), "VEC4", 5123, 34962),
                "WEIGHTS_0": put(column(5, "<f4"), "VEC4", 5126, 34962)}, "indices": put(faces, "SCALAR", 5125, 34963)})
        samplers, channels = self.idle_motion(put, np.linspace(0, seconds, keys, dtype="<f4"), seconds)
        gltf = {"asset": {"version": "2.0", "generator": "demo_kit"}, "scene": 0, "scenes": [{"nodes": [0, len(nodes) - 1]}], "nodes": nodes,
                "meshes": [{"name": self.name, "primitives": primitives}], "materials": [{"name": m} for m in self.parts],
                "skins": [{"joints": list(range(len(self.bones))), "skeleton": 0,
                           "inverseBindMatrices": put(np.array(binds, "<f4").reshape(-1, 16), "MAT4", 5126)}],
                "animations": [{"name": "idle", "samplers": samplers, "channels": channels}],
                "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(blob) + -len(blob) % 4}]}
        blob.extend(b"\0" * (-len(blob) % 4))
        text = json.dumps(gltf, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A) + text
                         + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))
        print(f"{path.stem}: {len(self.bones)} joints, {sum(len(p[0]) for ps in self.parts.values() for p in ps)} points")

    def idle_motion(self, put, times, seconds):
        clock = put(times, "SCALAR", 5126, None, True)
        samplers, channels = [], []
        for name in dict.fromkeys(s[0] for s in self.sway):
            i = self.index[name]
            _, up, _, q = self.bones[i]
            above = self.bones[up][3] if up is not None else np.array([0, 0, 0, 1.0])
            frames = []
            for t in times:
                world = q
                for s, axis, degrees, speed, phase in self.sway:
                    if s == name:
                        world = mul(turned(axis, degrees * np.sin(2 * np.pi * (speed * t / seconds + phase))), world)
                frames.append(mul(inverse(above), world))
            samplers.append({"input": clock, "output": put(np.array(frames, "<f4"), "VEC4", 5126)})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": i, "path": "rotation"}})
        return samplers, channels


class Flesh:
    """What lies around the bones, melted into one skin."""

    def __init__(self, rig, melt=0.03):
        self.rig, self.melt, self.lumps = rig, melt, []

    def limb(self, bone, a, b, ra, rb, wide=1.0, melt=None):
        """From ball to ball; `wide` stretches it along X about its middle."""
        self.lumps.append((self.rig.index[bone], np.array(a, float), np.array(b, float), ra, rb, wide, melt or self.melt))

    def around(self, bone, ra, rb, wide=1.0, melt=None):
        self.limb(bone, *self.rig.ends[bone], ra, rb, wide, melt)

    @staticmethod
    def distance(p, lump):
        _, a, b, ra, rb, wide, _ = lump
        centre = (a[0] + b[0]) / 2
        squeeze = lambda q: np.stack([(q[..., 0] - centre) / wide + centre, q[..., 1], q[..., 2]], -1)
        p, a, b = squeeze(p), squeeze(a), squeeze(b)
        way = b - a
        t = np.clip(((p - a) @ way) / max(way @ way, 1e-9), 0, 1)
        return (np.linalg.norm(p - a - t[..., None] * way, axis=-1) - (ra + (rb - ra) * t)) * min(wide, 1.0)

    def field(self, p):
        """Signed distance, melted, for points of any shape (..., 3)."""
        out = None
        for lump in self.lumps:
            d, k = self.distance(p, lump), lump[6]
            if out is None:
                out = d
                continue
            h = np.clip(k - np.abs(out - d), 0, None) / k
            out = np.minimum(out, d) - h * h * k / 4
        return out

    def skin(self, cell=0.008):
        """Points, normals and triangles of the surface (surface nets)."""
        low = np.min([np.minimum(l[1], l[2]) - max(l[3], l[4]) * max(l[5], 1) for l in self.lumps], 0) - 3 * cell
        high = np.max([np.maximum(l[1], l[2]) + max(l[3], l[4]) * max(l[5], 1) for l in self.lumps], 0) + 3 * cell
        n = np.ceil((high - low) / cell).astype(int) + 1
        axes = [low[i] + np.arange(n[i]) * cell for i in range(3)]
        values = np.concatenate([self.field(np.stack(np.meshgrid(axes[0][i:i + 24], axes[1], axes[2], indexing="ij"), -1)) for i in range(0, n[0], 24)])
        inside = values < 0
        corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
        cut = lambda a, o: a[tuple(slice(o[d], a.shape[d] - 1 + o[d]) for d in range(3))]
        count = sum(cut(inside, o).astype(int) for o in corners)
        cells = np.argwhere((count > 0) & (count < 8))
        number = np.full(count.shape, -1)
        number[tuple(cells.T)] = np.arange(len(cells))
        total, hits = np.zeros((len(cells), 3)), np.zeros(len(cells))
        for o in corners:
            for d in range(3):
                if o[d]:
                    continue
                e = list(o)
                e[d] = 1
                va, vb = values[tuple((cells + o).T)], values[tuple((cells + e).T)]
                crossing = (va < 0) != (vb < 0)
                t = np.where(crossing, va / np.where(crossing, va - vb, 1), 0)
                spot = np.tile(np.array(o, float), (len(cells), 1))
                spot[:, d] = t
                total += spot * crossing[:, None]
                hits += crossing
        points = low + (cells + total / hits[:, None]) * cell
        faces = []
        for d in range(3):
            u, v = (d + 1) % 3, (d + 2) % 3
            step = np.eye(3, dtype=int)
            a = inside[tuple(slice(0, -1) if i == d else slice(1, -1) for i in range(3))]
            b = inside[tuple(slice(1, None) if i == d else slice(1, -1) for i in range(3))]
            for way, mask in ((1, a & ~b), (-1, ~a & b)):
                at = np.argwhere(mask) + step[u] + step[v]
                ring = [number[tuple((at - o).T)] for o in (step[u] + step[v], step[v], 0 * step[0], step[u])][::way]
                faces += [np.stack([ring[0], ring[1], ring[2]], 1), np.stack([ring[0], ring[2], ring[3]], 1)]
        faces = np.concatenate(faces)
        for _ in range(2):
            g = self.slope(points)
            points = points - g * self.field(points)[:, None]
        return points, self.slope(points), faces

    def slope(self, p, h=1e-3):
        return unit(np.stack([self.field(p + h * e) - self.field(p - h * e) for e in np.eye(3)], -1))

    def follows(self, points, soft=0.022):
        """Each point goes with the bones it is close to, and their neighbors."""
        near = np.full((len(points), len(self.rig.bones)), 9.0)
        for lump in self.lumps:
            near[:, lump[0]] = np.minimum(near[:, lump[0]], self.distance(points, lump))
        best = near.argmin(1)
        kin = np.eye(len(self.rig.bones), dtype=bool)
        for i, (_, up, _, _) in enumerate(self.rig.bones):
            if up is not None:
                kin[i, up] = kin[up, i] = True
        share = np.exp(-(near - near.min(1, keepdims=True)) / soft) * kin[best]
        return np.where(share > 0.02, share, 0)


def three_views(points, normals, faces, low, high):
    """Texture coordinates for a picture that shows the animal from the side,
    from above and from the front, one under the other; both sides show the
    same. Corners where the view changes come twice."""
    size = high - low
    view = np.abs(normals[faces].sum(1)) * [1.0, 0.9, 0.8]
    axis = view.argmax(1)
    pairs, back = np.unique(np.stack([faces.reshape(-1), np.repeat(axis, 3)], 1), axis=0, return_inverse=True)
    p = (points[pairs[:, 0]] - low) / size
    across = np.where(pairs[:, 1] == 2, np.abs(p[:, 0] * 2 - 1), 1 - p[:, 2])
    height = np.where(pairs[:, 1] == 1, np.abs(p[:, 0] * 2 - 1), 1 - p[:, 1])
    # Leave a rim, so that small pictures do not mix the views.
    uv = np.stack([0.02 + 0.96 * across, (pairs[:, 1] + 0.02 + 0.96 * height) / 3], 1)
    return pairs[:, 0], uv, back.reshape(-1, 3)
