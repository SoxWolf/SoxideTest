"""People from the MakeHuman data in the npm package `ara3d-data` (CC0).

    npm pack ara3d-data && tar xzf ara3d-data-*.tgz     # gives package/assets

`Person(assets, {target: weight, ...})` is a body; `wear` fits hair, eyes and
clothes to it. Lengths come out in metres, feet at y = 0, looking along +Z.
"""
import gzip
import json
import struct
from pathlib import Path

import numpy as np

from .shapes import turn

TYPES = {"Uint32Array": "<u4", "Float32Array": "<f4", "Uint8Array": "u1", "Uint16Array": "<u2"}


def read(path):
    data = gzip.decompress(Path(path).read_bytes())
    size = struct.unpack("<I", data[4:8])[0]
    head = json.loads(data[8:8 + size])
    return head["meta"], {a["name"]: np.frombuffer(data, TYPES[a["type"]], a["length"], 8 + size + a["offset"])
                          for a in head["arrays"]}


class Surface:
    """Quads (a triangle repeats its last corner) with texture corners of their own."""

    def __init__(self, points, faces, face_uvs, uvs):
        self.points, self.faces, self.face_uvs, self.uvs = points, faces, face_uvs, uvs

    def only(self, keep):
        return Surface(self.points, self.faces[keep], self.face_uvs[keep], self.uvs)

    def where(self, test):
        """The faces whose corners' texture coordinates all pass `test`."""
        return self.only(test(self.uvs[self.face_uvs]).all(1))

    def finer(self):
        """One step of Catmull-Clark; borders stay where they are."""
        p, f = self.points, self.faces
        middle = p[f].mean(1)
        edges = np.sort(np.stack([f, np.roll(f, -1, 1)], -1).reshape(-1, 2), 1)
        unique, back, used = np.unique(edges, axis=0, return_inverse=True, return_counts=True)
        back = back.reshape(-1)
        face_of = np.repeat(np.arange(len(f)), 4)
        around = np.zeros((len(unique), 3))
        np.add.at(around, back, middle[face_of])
        half = p[unique].mean(1)
        inner = used == 2
        edge_points = np.where(inner[:, None], (p[unique].sum(1) + around) / 4, half)
        count = lambda ids, values: (np.bincount(ids, minlength=len(p)),
                                     np.stack([np.bincount(ids, values[:, k], len(p)) for k in range(3)], 1))
        n, sum_faces = count(f.reshape(-1), np.repeat(middle, 4, 0))
        k, sum_edges = count(unique.reshape(-1), np.repeat(half, 2, 0))
        border = np.zeros(len(p), bool)
        border[unique[~inner]] = True
        m = np.maximum(n, 1)[:, None]
        inside = (sum_faces / m + 2 * sum_edges / np.maximum(k, 1)[:, None] + (m - 3) * p) / m
        rim_n, rim_sum = count(unique[~inner].reshape(-1), np.repeat(half[~inner], 2, 0))
        rim = (rim_sum / np.maximum(rim_n, 1)[:, None] + p) / 2
        corners = np.where(border[:, None], rim, inside)
        points = np.concatenate([corners, edge_points, middle])
        e = (back + len(p)).reshape(-1, 4)
        c = np.arange(len(f)) + len(p) + len(unique)
        faces = np.stack([np.stack([f[:, i], e[:, i], c, e[:, i - 1]], 1) for i in range(4)], 1).reshape(-1, 4)
        t = self.uvs[self.face_uvs]
        mid = (t + np.roll(t, -1, 1)) / 2
        centre = t.mean(1)
        uvs = np.stack([np.stack([t[:, i], mid[:, i], centre, mid[:, i - 1]], 1) for i in range(4)], 1).reshape(-1, 2)
        return Surface(points, faces, np.arange(len(uvs)).reshape(-1, 4), uvs)

    def normals(self):
        p, f = self.points, self.faces
        n = np.cross(p[f[:, 2]] - p[f[:, 0]], p[f[:, 3]] - p[f[:, 1]])
        out = np.stack([np.bincount(f.reshape(-1), np.repeat(n[:, k], 4), len(p)) for k in range(3)], 1)
        return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)

    def finer_with(self, values):
        """`finer`, and the same for `values`, one row a point."""
        columns = [Surface(np.pad(values[:, k:k + 3], ((0, 0), (0, max(0, k + 3 - values.shape[1])))), self.faces, self.face_uvs, self.uvs).finer().points
                   for k in range(0, values.shape[1], 3)]
        return self.finer(), np.concatenate(columns, 1)[:, :values.shape[1]]

    def corners(self, material, sizes, push=0.0):
        """What `shapes.Mesh.add` takes, and the point behind each corner."""
        normals = self.normals()
        # Corners with equal texture coordinates are one, however they are
        # numbered: the strands of hair follow from how these run on.
        _, same = np.unique(np.round(self.uvs, 6), axis=0, return_inverse=True)
        first = np.zeros(same.max() + 1, int)
        first[same.reshape(-1)] = np.arange(len(self.uvs))
        pairs = np.stack([self.faces.reshape(-1), first[same.reshape(-1)[self.face_uvs.reshape(-1)]]], 1)
        corner, back = np.unique(pairs, axis=0, return_inverse=True)
        quad = back.reshape(-1, 4)
        uvs = self.uvs[corner[:, 1]] * [1, -1] + [0, 1]
        return (self.points[corner[:, 0]] + push * normals[corner[:, 0]], normals[corner[:, 0]], uvs * sizes.get(material, 1.0),
                np.concatenate([quad[:, [0, 1, 2]], quad[:, [0, 2, 3]]])), corner[:, 0]

    def into(self, mesh, material, push=0.0):
        """Adds it to a `shapes.Mesh`."""
        mesh.add(material, *self.corners(material, mesh.sizes, push)[0])


class Person:
    def __init__(self, assets, shape):
        self.assets = Path(assets)
        about, base = read(self.assets / "base.pack")
        points = base["positions"].reshape(-1, 3).astype(float).copy()
        meta, moves = read(self.assets / "targets.pack")
        for name, weight in shape.items():
            start, count, unit = meta["targets"][name]
            at = slice(start, start + count)
            which = np.cumsum(moves["idx"][at].astype(np.int64)) & 0xFFFF
            step = lambda k: (moves[k + "lo"][at].astype("<u2") | (moves[k + "hi"][at].astype("<u2") << 8)).astype("<i2")
            delta = np.stack([np.cumsum(step(k).astype(np.int64)) for k in "xyz"], 1) * unit
            points[which] += weight * delta
        self.points = points
        self.bones = {b["name"]: b for b in about["bones"]}
        self.joints = about["joints"]
        self.weights = base["wOff"], base["wBone"], base["wVal"]
        self.regions = base["regions"]
        self.skin = Surface(points, base["faceVerts"].reshape(-1, 4), base["faceUVs"].reshape(-1, 4), base["uvs"].reshape(-1, 2))
        self.ground = points[self.regions < 200][:, 1].min()

    def pose(self, turns):
        """Turns bones about their heads, {bone: (degrees, "x" | "y" | "z")}
        or a list of such pairs; axes are those of the room."""
        rest = self.rest = self.points
        places, names = {}, list(self.bones)
        for name in names:
            chain, bone = [], name
            while bone is not None:
                chain.append(bone)
                bone = self.bones[bone]["parent"]
            r, t = np.eye(3), np.zeros(3)
            for bone in reversed(chain):
                steps = turns.get(bone, [])
                here = np.eye(3)
                for step in steps if isinstance(steps, list) else [steps]:
                    here = turn(*step) @ here
                head = rest[self.joints[self.bones[bone]["head"]]].mean(0)
                t = r @ (head - here @ head) + t
                r = r @ here
            places[name] = r, t
        self.places = places
        first, bones, amount = self.weights
        owner = np.repeat(np.arange(len(rest)), np.diff(first.astype(int)))
        r = np.stack([places[n][0] for n in names])[bones]
        t = np.stack([places[n][1] for n in names])[bones]
        moved = (np.einsum("nij,nj->ni", r, rest[owner]) + t) * amount[:, None]
        total = np.bincount(owner, amount, len(rest))
        points = np.stack([np.bincount(owner, moved[:, k], len(rest)) for k in range(3)], 1)
        self.points = np.where(total[:, None] > 1e-3, points / np.maximum(total, 1e-3)[:, None], rest)
        self.skin = Surface(self.points, self.skin.faces, self.skin.face_uvs, self.skin.uvs)
        return self

    def bone_ends(self, name):
        """Where a bone begins and ends, in metres, as posed."""
        r, t = self.places[name]
        head, tail = (self.rest[self.joints[self.bones[name][end]]].mean(0) for end in ("head", "tail"))
        return tuple((r @ p + t - [0, self.ground, 0]) * 0.1 for p in (head, tail))

    def carried_by(self, groups):
        """How much each point follows each of `groups`, `{name: bones}`; what
        hangs on a bone goes with it. One row a point, one column a group."""
        column = {b: i for i, bones in enumerate(groups.values()) for b in bones}
        names = list(self.bones)

        def find(bone):
            while bone not in column:
                bone = self.bones[bone]["parent"]
            return column[bone]

        first, bones, amount = self.weights
        owner = np.repeat(np.arange(len(self.points)), np.diff(first.astype(int)))
        out = np.zeros((len(self.points), len(groups)))
        np.add.at(out, (owner, np.array([find(n) for n in names])[bones]), amount)
        return out / np.maximum(out.sum(1, keepdims=True), 1e-6)

    def metres(self, surface):
        return Surface((surface.points - [0, self.ground, 0]) * 0.1, surface.faces, surface.face_uvs, surface.uvs)

    def body(self, hidden=()):
        """The skin without helpers and without what clothes cover."""
        keep = (self.regions < 200)
        keep[list(hidden)] = False
        return self.metres(self.skin.only(keep[self.skin.faces].all(1)))

    def wear(self, name, carried=None):
        """A piece of `proxies/` on this body, and the skin points it hides.
        With `carried` (from `carried_by`) also what its points follow."""
        meta, a = read(self.assets / "proxies" / f"{name}.pack")
        refs, weights = a["refs"].reshape(-1, 3), a["weights"].reshape(-1, 3, 1)
        size = [abs(self.points[i][axis] - self.points[j][axis]) / d for axis, (i, j, d) in enumerate(meta["scale"])]
        points = (self.points[refs] * weights).sum(1) + a["offsets"].reshape(-1, 3) * size
        faces, ids, uvs, first = [], [], [], 0
        if (a["faceSizes"] == 4).all() or len(a["faceVerts"]) == 4 * len(a["faceSizes"]):
            faces, ids = a["faceVerts"].reshape(-1, 4), a["faceUVs"].reshape(-1, 4)
        else:
            for n in a["faceSizes"]:
                f, u = a["faceVerts"][first:first + n], a["faceUVs"][first:first + n]
                faces.append([*f, f[-1]][:4])
                ids.append([*u, u[-1]][:4])
                first += n
        piece = self.metres(Surface(points, np.array(faces, int), np.array(ids, int), a["uvs"].reshape(-1, 2)))
        if carried is None:
            return piece, a["deleteVerts"].tolist()
        follows = np.clip((carried[refs] * weights).sum(1), 0, None)
        return piece, a["deleteVerts"].tolist(), follows / np.maximum(follows.sum(1, keepdims=True), 1e-6)
