"""Smooth skins of shapes given as a distance, and clean cuts through them.

A field is a function of points `(..., 3)` that says how far each is from the
shape, negative inside. `surface` puts a mesh around it; `split` cuts that mesh
where a second function is zero, so that glass, stripes and gaps get sharp
edges on it without a picture.
"""
import numpy as np

from .shapes import unit


def join(a, b, melt):
    """Both shapes, with a fillet about `melt` wide between them."""
    h = np.clip(melt - np.abs(a - b), 0, None) / melt
    return np.minimum(a, b) - h * h * melt / 4


def meet(a, b, melt):
    """What two shapes share, its edge rounded by about `melt`."""
    return -join(-a, -b, melt)


def without(a, b, melt):
    return meet(a, -b, melt)


def steepness(field, p, h=1e-3):
    return np.stack([field(p + h * e) - field(p - h * e) for e in np.eye(3)], -1) / (2 * h)


def slope(field, p):
    return unit(steepness(field, p))


def surface(field, low, high, cell):
    """Points, normals and triangles around `field` within a box (surface nets)."""
    low, high = np.asarray(low, float), np.asarray(high, float)
    n = np.ceil((high - low) / cell).astype(int) + 1
    axes = [low[i] + np.arange(n[i]) * cell for i in range(3)]
    values = np.concatenate([field(np.stack(np.meshgrid(axes[0][i:i + 24], axes[1], axes[2], indexing="ij"), -1)) for i in range(0, n[0], 24)])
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
    for _ in range(2):
        # Fields need not be exact distances: a step is never long.
        g = steepness(field, points)
        step = g * (field(points) / np.maximum((g * g).sum(-1), 1e-6))[:, None]
        points = points - step * np.minimum(1, 0.5 * cell / np.maximum(np.linalg.norm(step, axis=-1), 1e-9))[:, None]
    return points, slope(field, points), np.concatenate(faces)


def split(points, normals, faces, values):
    """The same surface with new edges where `values`, one a point, are zero.
    Also gives, for each triangle, whether it lies on the negative side, and
    the triangle it comes from."""
    # Points that all but touch the line are on it: no slivers.
    values = np.where(np.abs(values) < 1e-5, 1e-5, values)
    under = values < 0
    kind = under[faces].sum(1)
    whole = (kind == 0) | (kind == 3)
    cut = faces[~whole]
    if not len(cut):
        return points, normals, faces, kind == 3, np.arange(len(faces))
    # Turned so that the first corner is alone on its side.
    alone = under[cut] == (kind[~whole] == 1)[:, None]
    first = alone.argmax(1)
    row = np.arange(len(cut))
    a, b, c = (cut[row, (first + k) % 3] for k in range(3))
    ends = np.sort(np.concatenate([np.stack([a, b], 1), np.stack([a, c], 1)]), 1)
    edges, back = np.unique(ends, axis=0, return_inverse=True)
    va, vb = values[edges[:, 0]], values[edges[:, 1]]
    t = (va / (va - vb))[:, None]
    fresh = lambda what: what[edges[:, 0]] * (1 - t) + what[edges[:, 1]] * t
    ab, ac = (back.reshape(-1) + len(points)).reshape(2, -1)
    side, own = under[a], np.arange(len(faces))
    return (np.concatenate([points, fresh(points)]), np.concatenate([normals, unit(fresh(normals))]),
            np.concatenate([faces[whole], np.stack([a, ab, ac], 1), np.stack([ab, b, c], 1), np.stack([ab, c, ac], 1)]),
            np.concatenate([kind[whole] == 3, side, ~side, ~side]), np.concatenate([own[whole], *[own[~whole]] * 3]))
