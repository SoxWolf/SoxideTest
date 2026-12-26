"""Animals with a skeleton: one smooth skin over bones, and a .glb that moves.

`Rig` holds the bones, how they sway while nothing happens, and writes the
file. `Flesh` grows a skin around them from tapered limbs and balls that melt
into each other. Lengths in metres, feet at y = 0, looking along +Z.
"""
import json
import struct

import numpy as np

from .shapes import UP, unit
from .skin import surface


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
        self.parts, self.sway, self.clips = {}, [], []

    def bone(self, name, parent, at, to):
        at, to = np.array(at, float), np.array(to, float)
        self.index[name] = len(self.bones)
        self.ends[name] = at, to
        self.bones.append((name, self.index.get(parent), at, up_along(to - at)))

    def idle(self, name, axis, degrees, speed=1, phase=0.0):
        """Sway a bone about a world axis, `speed` times per loop."""
        self.sway.append((name, axis, degrees, speed, phase))

    def clip(self, name, seconds, pose, keys=33):
        """A movement of its own: `pose` gives a `poses.Pose` for every share
        of its time, 0 to 1."""
        self.clips.append((name, seconds, keys, pose))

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
            follows = np.zeros((len(points), max(4, len(self.bones))))
            follows[:, self.index[bone]] = 1
            self.add(material, points, np.concatenate(part.normals), np.concatenate(part.uvs), np.concatenate(part.faces), follows)

    def split(self, material, new, test):
        """Gives the faces of `material` whose middle passes `test(points)` to
        the material `new`."""
        kept, taken = [], []
        for points, normals, uvs, corners, most, share in self.parts.pop(material):
            faces = corners.reshape(-1, 3)
            mine = test(points[faces].mean(1))
            for some, to in ((faces[~mine], kept), (faces[mine], taken)):
                if len(some):
                    used, back = np.unique(some, return_inverse=True)
                    to.append((points[used], normals[used], uvs[used], back.reshape(-1), most[used], share[used]))
        self.parts[material], self.parts[new] = kept, taken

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
        animations = [self.motion(put, *clip) for clip in self.clips]
        if self.sway:
            samplers, channels = self.idle_motion(put, np.linspace(0, seconds, keys, dtype="<f4"), seconds)
            animations.insert(0, {"name": "idle", "samplers": samplers, "channels": channels})
        gltf = {"asset": {"version": "2.0", "generator": "demo_kit"}, "scene": 0, "scenes": [{"nodes": [0, len(nodes) - 1]}], "nodes": nodes,
                "meshes": [{"name": self.name, "primitives": primitives}], "materials": [{"name": m} for m in self.parts],
                "skins": [{"joints": list(range(len(self.bones))), "skeleton": 0,
                           "inverseBindMatrices": put(np.array(binds, "<f4").reshape(-1, 16), "MAT4", 5126)}],
                "animations": animations,
                "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(blob) + -len(blob) % 4}]}
        blob.extend(b"\0" * (-len(blob) % 4))
        text = json.dumps(gltf, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A) + text
                         + struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))
        print(f"{path.stem}: {len(self.bones)} joints, {sum(len(p[0]) for ps in self.parts.values() for p in ps)} points")

    def motion(self, put, name, seconds, keys, pose):
        """Clip as glTF: turns of the bones it moves, and where the root goes."""
        shares = np.linspace(0, 1, keys)
        poses = [pose(t) for t in shares]
        clock = put((shares * seconds).astype("<f4"), "SCALAR", 5126, None, True)
        samplers, channels = [], []

        def channel(node, path, rows, kind):
            samplers.append({"input": clock, "output": put(np.array(rows, "<f4"), kind, 5126)})
            channels.append({"sampler": len(samplers) - 1, "target": {"node": node, "path": path}})

        still = np.array([0, 0, 0, 1.0])
        for i, (bone, up, at, q) in enumerate(self.bones):
            above = self.bones[up][3] if up is not None else still
            rows = [mul(inverse(above), mul(p.turns.get(bone, still), q)) for p in poses]
            # The short way from key to key.
            for k in range(1, keys):
                rows[k] = rows[k] if rows[k] @ rows[k - 1] >= 0 else -rows[k]
            channel(i, "rotation", rows, "VEC4")
        # Bone 0 is the root, and nothing turns it.
        channel(0, "translation", [self.bones[0][2] + p.moved for p in poses], "VEC3")
        return {"name": name, "samplers": samplers, "channels": channels}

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
        """Points, normals and triangles of the surface."""
        low = np.min([np.minimum(l[1], l[2]) - max(l[3], l[4]) * max(l[5], 1) for l in self.lumps], 0) - 3 * cell
        high = np.max([np.maximum(l[1], l[2]) + max(l[3], l[4]) * max(l[5], 1) for l in self.lumps], 0) + 3 * cell
        return surface(self.field, low, high, cell)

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
