"""What a chisel, wind and a few thousand years do to stone: fine shape in the
mesh itself, not in a picture of it. For models with virtual geometry."""
import numpy as np

from .shapes import Mesh, unit
from .surfaces import smooth
from .village import SIZES


def grain(p, size, octaves=4, seed=0, keep=0.5):
    """Noise in space between about -1 and 1, its largest bumps `size` metres."""
    n = 64
    lattice = np.random.default_rng(seed).uniform(-1, 1, (n, n, n)).astype(np.float32)
    out, strength, total = 0.0, 1.0, 0.0
    for k in range(octaves):
        q = np.asarray(p, float) * (2 ** k / size) + 17.3 * k
        cell = np.floor(q).astype(int)
        t = q - cell
        t = t * t * t * (t * (t * 6 - 15) + 10)
        for corner in np.ndindex(2, 2, 2):
            i, j, l = ((cell[..., d] + corner[d]) % n for d in range(3))
            share = np.prod([t[..., d] if corner[d] else 1 - t[..., d] for d in range(3)], axis=0)
            out = out + strength * share * lattice[i, j, l]
        total += strength
        strength *= keep
    return out / total * 1.6


def worn(p, seed=0, deep=0.05, size=0.5):
    """How much is gone: chips here and there, pits, a rough skin. Metres."""
    chips = smooth(grain(p, size, 3, seed), 0.30, 0.75) * (0.7 + 0.5 * grain(p, size * 0.22, 3, seed + 1))
    pits = smooth(grain(p, size * 0.12, 2, seed + 2), 0.45, 0.8)
    return deep * chips + 0.10 * deep * pits + 0.05 * deep * grain(p, size * 0.06, 2, seed + 3)


def edged(p, size, wear, seed=0):
    """More is gone at the edges of a block of `size` around the origin."""
    off = np.sort(np.asarray(size, float) / 2 - np.abs(p), -1)
    edge = np.exp(-np.hypot(off[..., 0], off[..., 1]) / (1.2 * wear))
    return wear * edge * (0.45 + 0.75 * np.clip(grain(p, 5 * wear, 4, seed) + 0.25, 0, 1.4))


def carve(mesh, gone):
    """Moves the surface inwards by `gone(points, normals)` metres. Corners at
    the same place stay together, whatever part they belong to."""
    parts = [(name, np.concatenate(p.points), np.concatenate(p.uvs), np.concatenate(p.faces)) for name, p in mesh.parts.items()]
    points = np.concatenate([p for _, p, _, _ in parts])
    first = np.cumsum([0] + [len(p) for _, p, _, _ in parts])
    faces = np.concatenate([f + at for (_, _, _, f), at in zip(parts, first)])
    _, keep, back = np.unique(np.round(points * 2e4).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    points, back = points[keep], back.reshape(-1)
    welded = back[faces]
    points = points - normals_of(points, welded) * np.asarray(gone(points, normals_of(points, welded)))[:, None]
    normals = normals_of(points, welded)
    out = Mesh()
    for (name, _, uvs, f), at in zip(parts, first):
        mine = back[at:at + len(uvs)]
        a, b, c = (points[mine][f[:, k]] for k in range(3))
        f = f[np.linalg.norm(np.cross(b - a, c - a), axis=1) > 1e-12]
        out.add(name, points[mine], normals[mine], uvs, f)
    return out


def normals_of(points, faces):
    a, b, c = (points[faces[:, k]] for k in range(3))
    n = np.cross(b - a, c - a)
    return unit(np.stack([np.bincount(faces.reshape(-1), np.repeat(n[:, k], 3), len(points)) for k in range(3)], 1))


def wrapped(material, points, faces, mesh=None):
    """Points and triangles as a mesh whose picture comes from three sides, by
    where a face looks."""
    mesh = mesh or Mesh(SIZES)
    a, b, c = (points[faces[:, k]] for k in range(3))
    n = np.abs(np.cross(b - a, c - a))
    normals, side = normals_of(points, faces), n.argmax(1)
    for axis, across in enumerate(((2, 1), (0, 2), (0, 1))):
        mine = faces[side == axis]
        if len(mine):
            used, back = np.unique(mine, return_inverse=True)
            uvs = points[used][:, across] * (1, -1 if axis != 1 else 1)
            mesh.add(material, points[used], normals[used], uvs, back.reshape(-1, 3))
    return mesh


def block(material, size, step, mesh=None, at=(0, 0, 0)):
    """A box around `at` with a point every `step` metres of its skin."""
    size = np.asarray(size, float)
    points, faces, count = [], [], 0
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        nu, nv = (max(int(round(size[k] / step)), 1) + 1 for k in (u, v))
        for side in (-1, 1):
            p = np.zeros((nu, nv, 3))
            p[..., axis] = side * size[axis] / 2
            p[..., u] = np.linspace(-0.5, 0.5, nu)[:, None] * size[u]
            p[..., v] = np.linspace(-0.5, 0.5, nv)[None] * size[v]
            i = np.arange(nu * nv).reshape(nu, nv) + count
            a, b, c, d = i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]
            quad = np.stack([a, b, c, a, c, d], -1).reshape(-1, 3)
            points.append(p.reshape(-1, 3))
            faces.append(quad if side > 0 else quad[:, ::-1])
            count += nu * nv
    return wrapped(material, np.concatenate(points) + np.asarray(at, float), np.concatenate(faces), mesh)


def bump(d, wide):
    """A round bump: 1 where `d` is 0, gone at `wide`."""
    return np.sqrt(np.clip(1 - (d / wide) ** 2, 0, 1))


def curls(x, y, size):
    """Rows of tight round locks, as beards and manes were carved."""
    row = np.floor(y / size)
    dx, dy = (x / size + 0.5 * (row % 2)) % 1 - 0.5, y / size % 1 - 0.5
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    return bump(r, 0.52) * (0.72 + 0.28 * np.cos(a + r * 26))
