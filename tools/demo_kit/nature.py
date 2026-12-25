"""Land, rocks, and what stands by a lake or in a clearing."""
import numpy as np

from .shapes import UP, Mesh, along, turn, unit
from .village import SIZES, log, mesh, smooth_line


# --- Land -------------------------------------------------------------------

def land(height, xs, zs, surface):
    """The ground `height(x, z)` over the lines `xs`, `zs`. `surface(x, y, z)`
    gives a number per point: faces take the material their largest one names,
    from `surface.names`."""
    m = Mesh(SIZES)
    x, z = np.meshgrid(xs, zs[::-1])
    points = np.stack([x, height(x, z), z], -1)
    Mesh.grid(m, "all", points, points[..., [0, 2]])
    whole = m.parts.pop("all")
    kind = surface(x, points[..., 1], z).reshape(-1)
    faces, corners = whole.faces[0], points.reshape(-1, 3)
    of_face = kind[faces].max(1)
    for i, name in enumerate(surface.names):
        mine = faces[of_face == i]
        if len(mine):
            used, back = np.unique(mine, return_inverse=True)
            m.add(name, corners[used], whole.normals[0][used], corners[used][:, [0, 2]], back)
    return m


def lines(reach, near, step, count):
    """Lines of a grid: `step` metres apart between the two of `near`, then
    `count` more on either side, further and further apart."""
    low, high = near
    far = lambda gap: gap * (np.arange(1, count + 1) / count) ** 2.2
    return np.concatenate([(low - far(low + reach))[::-1], np.arange(low, high, step), high + far(reach - high)])


def surfaces_by(names):
    """Names the numbers a function for `land` returns."""
    def mark(function):
        function.names = names
        return function
    return mark


def bumps(x, z, size, seed=0):
    """Gentle waves of about `size` metres, between -1 and 1."""
    rng, out = np.random.default_rng(seed), 0
    for k in range(5):
        a, f, p = rng.uniform(0, np.pi), rng.uniform(0.7, 1.6), rng.uniform(0, 9)
        out = out + np.sin((x * np.cos(a) + z * np.sin(a)) * f * 2 * np.pi / size + p)
    return out / 5


# --- Rocks ------------------------------------------------------------------

def rock(size=(1.0, 0.7, 0.8), seed=1, material="stone", steps=3):
    """A boulder around the origin, `size` metres across."""
    t = (1 + 5 ** 0.5) / 2
    p = unit([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)])
    f = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2),
                  (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(steps):
        edges, back = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0, return_inverse=True)
        a, b, c = back.reshape(3, -1) + len(p)
        p = np.concatenate([p, unit(p[edges].mean(1))])
        f = np.concatenate([np.stack(x, 1) for x in ((f[:, 0], a, c), (f[:, 1], b, a), (f[:, 2], c, b), (a, b, c))])
    rng = np.random.default_rng(seed)
    # Cut flat by a few planes, then roughened.
    r = np.ones(len(p))
    for _ in range(11):
        n, d = unit(rng.normal(size=3)), rng.uniform(0.72, 0.95)
        r = np.minimum(r, np.where(p @ n > 0.05, d / np.maximum(p @ n, 0.05), 9))
    r += 0.035 * sum(np.sin(p @ rng.normal(size=3) * k + rng.uniform(0, 6)) for k in (3, 5, 8, 11)) / 2
    points = p * r[:, None] * np.asarray(size) / 2
    corners = points[f]
    n = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    normals = unit(np.stack([np.bincount(f.reshape(-1), np.repeat(n[:, k], 3), len(p)) for k in range(3)], 1))
    m = Mesh(SIZES)
    # Pictures from three sides, by where a face looks.
    side = np.abs(n).argmax(1)
    for axis in range(3):
        mine = f[side == axis]
        if len(mine):
            used, back = np.unique(mine, return_inverse=True)
            m.add(material, points[used], normals[used], np.delete(points[used], axis, 1) + seed, back)
    return m


# --- By the water -------------------------------------------------------------

def crag(size=(5.0, 12.0, 4.5), seed=1, material="dark stone", stones=7):
    """A tall rock grown out of several, narrower towards its top; `size`
    metres across, the origin in its middle."""
    m, rng = mesh(38), np.random.default_rng(seed)
    wide, tall, deep = size
    for i in range(stones):
        t = i / (stones - 1)
        share = 1.0 - 0.62 * t ** 1.3
        piece = (wide * share * rng.uniform(0.75, 1.0), tall * rng.uniform(0.34, 0.5), deep * share * rng.uniform(0.75, 1.0))
        way = turn(rng.uniform(0, 360)) @ turn(rng.uniform(-13, 13), "x")
        reach = 0.16 * share
        at = (wide * rng.uniform(-reach, reach), tall * (-0.32 + 0.60 * t), deep * rng.uniform(-reach, reach))
        m.put(rock(piece, seed * 31 + i, material), at, way)
    return m


def raft(wide=3.0, deep=2.2, tall=0.5):
    """Logs lashed together, a deck, a mast with a lantern. Its middle is the
    origin, as that of the box it floats with."""
    m, rng = mesh(31), np.random.default_rng(4)
    count, r = 7, tall * 0.42
    for i in range(count):
        z = (i + 0.5) / count * deep - deep / 2
        long = wide / 2 + rng.uniform(-0.05, 0.12)
        log(m, (-long, -0.03, z), (long, -0.03 + rng.normal(0, 0.01), z), deep / count / 2 * 1.04, rng)
    for x in (-wide * 0.36, wide * 0.36):
        m.beam("timber", (x, r * 0.72, -deep / 2 - 0.05), (x, r * 0.72, deep / 2 + 0.05), 0.12, 0.09)
    n = 9
    for i in range(n):
        x = (i + 0.5) / n * wide * 0.66 - wide * 0.33
        m.beam("planks", (x, r * 0.95, -deep / 2 + 0.12 + rng.uniform(0, 0.06)), (x, r * 0.95, deep / 2 - 0.12 - rng.uniform(0, 0.06)), wide * 0.66 / n - 0.018, 0.035)
    for x in (-wide * 0.36, wide * 0.36):
        for k in range(count):
            z = (k + 0.5) / count * deep - deep / 2
            m.tube("rope", [(x + 0.09 * np.cos(a), -0.02 + 0.235 * np.sin(a), z) for a in np.linspace(0, 2 * np.pi, 13)], 0.012, 5, False)
    top = (-wide * 0.36, 1.75, -deep * 0.30)
    m.tube("timber", [(top[0], 0.05, top[2]), (top[0], 1.0, top[2]), top], [0.05, 0.045, 0.035], 9)
    m.tube("iron", smooth_line([(top[0], 1.62, top[2]), (top[0] + 0.16, 1.72, top[2]), (top[0] + 0.30, 1.66, top[2]), (top[0] + 0.31, 1.56, top[2])]), 0.010, 6)
    return m, np.array([top[0] + 0.31, 1.55, top[2]])


def pier(long=16.0, wide=2.2, deck=0.75, deep=4.0):
    """Starts at the origin and runs out along +Z, its deck `deck` above the water."""
    m, rng = mesh(32), np.random.default_rng(8)
    boards = int(long / 0.2)
    for i in range(boards):
        z = (i + 0.5) * long / boards
        push = rng.normal(0, 0.02)
        m.box("planks", (push, deck + rng.normal(0, 0.004), z), (wide + rng.uniform(-0.05, 0.05), 0.045, 0.182), bevel=0.008)
    for x in (-wide * 0.36, wide * 0.36):
        m.beam("timber", (x, deck - 0.12, 0), (x, deck - 0.12, long), 0.14, 0.18)
    for k in range(int(long / 2.6) + 1):
        z = 0.5 + k * 2.6
        for x in (-wide / 2 - 0.06, wide / 2 + 0.06):
            tall = deck + (0.62 if k % 2 else 0.12) + rng.uniform(-0.05, 0.05)
            m.tube("bark", [(x, -deep, z), (x, tall, z)], rng.uniform(0.085, 0.11), 10)
        m.beam("timber", (-wide / 2, deck - 0.30, z), (wide / 2, deck - 0.30, z), 0.10, 0.16)
    return m


def boat(long=3.6, wide=1.35):
    """A rowing boat, its keel's middle at the origin, the bow along +Z."""
    m = mesh(33)
    t, a = np.linspace(0, 1, 25), np.linspace(-1, 1, 15)
    def hull(shrink):
        rows = []
        for s in t:
            fill = np.sin(np.pi * np.clip(0.18 + 0.82 * (1 - s) if s > 0.22 else 0.80 + 0.25 * s / 0.22 * 0.6, 0, 1) * 0.5) if s > 0.22 else 0.78 + s
            half = max(wide / 2 * min(fill, 1.0) - shrink, 0.004)
            edge, keel = 0.46 + 0.30 * (2 * s - 0.9) ** 2 * (1 if s > 0.45 else 0.35), 0.03 + 0.34 * max(s - 0.72, 0) ** 1.6 / 0.28 ** 1.6 * 0.5
            rows.append([(half * np.sin(k * np.pi / 2) if abs(k) < 1 else half * np.sign(k), keel + shrink + (edge - keel - shrink) * (1 - np.cos(k * np.pi / 2)) ** 0.8, (s - 0.5) * long) for k in a])
        return np.array(rows)
    outer, inner = hull(0.0), hull(0.028)
    uvs = [[(k * 0.7, s * long) for k in a] for s in t]
    m.grid("hull paint", outer, uvs, flip=False)
    m.grid("planks", inner, uvs, flip=True)
    for side in (0, -1):
        m.tube("timber", outer[:, side] + [0, 0.01, 0], 0.026, 7)
    m.polygon("hull paint", outer[0][::-1])
    m.polygon("planks", inner[0])
    for z, w in ((-1.15, 1.02), (-0.15, 1.22), (0.85, 0.92)):
        m.box("planks", (0, 0.36, z), (w, 0.035, 0.24), bevel=0.008)
    for x, lean in ((-0.24, 4), (0.20, -5)):
        way = turn(lean) @ np.array([0, 0, 1.0])
        middle = np.array([x, 0.42, 0.1])
        m.tube("timber", [middle - way * 1.0, middle + way * 0.75], 0.02, 8)
        m.box("timber", middle + way * 0.98, (0.13, 0.018, 0.5), turn(lean), 0.006)
    return m


# --- In a clearing ------------------------------------------------------------

def tent(wide=2.3, long=2.8, tall=1.65):
    """A canvas tent with its flaps tied back, its mouth at z = 0."""
    m, rows = mesh(34), 14
    for side in (-1, 1):
        points, uvs = [], []
        for i, s in enumerate(np.linspace(0, 1, rows)):
            sag = 0.10 * np.sin(np.pi * s)
            points.append([(side * (wide / 2 * s), tall * (1 - s) - sag + 0.02 * np.sin(z * 7 + s * 5) * np.sin(np.pi * s) - 0.05 * np.sin(np.pi * (-z / long)) * (1 - s), z)
                           for z in np.linspace(0, -long, 15)])
            uvs.append([(z, s * 2) for z in np.linspace(0, long, 15)])
        m.grid("canvas", np.array(points), uvs, flip=side < 0)
        # The tied-back flap.
        flap = [[(side * (0.10 + (wide / 2 - 0.10) * s) * (1 - 0.0 * w) - side * w * 0.36 * np.sin(np.pi * min(s * 1.1, 1)), (tall - 0.02) * (1 - s), 0.01 + 0.05 * np.sin(w * 9)) for w in np.linspace(0, 1, 9)]
                for s in np.linspace(0.02, 1, 12)]
        m.grid("canvas", np.array(flap), [[(w, s * 2) for w in np.linspace(0, 0.5, 9)] for s in np.linspace(0, 1, 12)], flip=side > 0)
        for z in (0.0, -long / 2, -long):
            foot = np.array([side * (wide / 2 + 0.55), 0.03, z * 1.05])
            m.tube("rope", [(side * wide * 0.36, tall * 0.28, z), foot], 0.006, 5)
            m.beam("timber", foot + [side * 0.05, -0.1, 0], foot + [-side * 0.03, 0.10, 0], 0.03, 0.03)
    m.polygon("canvas", [(wide / 2, 0, -long), (-wide / 2, 0, -long), (0, tall, -long)])
    m.polygon("canvas", [(-wide / 2, 0.02, 0), (wide / 2, 0.02, 0), (wide / 2, 0.02, -long), (-wide / 2, 0.02, -long)], UP)
    for z in (0.03, -long + 0.03):
        m.tube("timber", [(0, 0, z), (0, tall + 0.12, z)], 0.028, 8)
    m.box("blanket", (0.42, 0.09, -1.45), (0.72, 0.14, 1.9), bevel=0.05)
    m.box("canvas", (0.42, 0.20, -2.15), (0.5, 0.14, 0.3), bevel=0.06)
    return m


def seat_log(long=1.9, r=0.21):
    m, rng = mesh(35), np.random.default_rng(12)
    log(m, (-long / 2, r * 0.92, 0), (long / 2, r * 0.92, 0), r, rng)
    return m


def stump(r=0.34, tall=0.52):
    m, rng = mesh(36), np.random.default_rng(13)
    a = np.linspace(0, 2 * np.pi, 29)
    wave = 1 + 0.05 * np.sin(5 * a) + 0.04 * np.sin(3 * a + 1)
    rows = [[(r * w * s * np.cos(t), y, -r * w * s * np.sin(t)) for t, w in zip(a, wave)] for y, s in ((tall, 0.94), (tall * 0.6, 0.97), (0.12, 1.08), (-0.05, 1.45))]
    m.grid("bark", np.array(rows)[::-1], [[(t * r, y) for t in a] for y in (-0.05, 0.12, tall * 0.6, tall)], flip=True)
    m.polygon("cut wood", rows[0][:-1], UP)
    return m


def rocket():
    """A firework rocket as long as a person, its nose along -Z."""
    m, lay = mesh(37), turn(-90, "x")
    m.lathe("rocket red", [(0.0, -0.62), (0.13, -0.62), (0.17, -0.55), (0.175, 0.30), (0.15, 0.55)], sides=32, rotation=lay, crease=50)
    m.lathe("rocket white", [(0.177, -0.30), (0.177, -0.12)], sides=32, rotation=lay)
    m.lathe("rocket white", [(0.177, 0.14), (0.177, 0.20)], sides=32, rotation=lay)
    m.lathe("rocket white", smooth_line([(0.15, 0.55, 0), (0.10, 0.76, 0), (0.05, 0.90, 0), (0.0, 0.98, 0)])[:, :2], sides=32, rotation=lay, crease=60)
    m.lathe("iron", [(0.0, -0.58), (0.09, -0.60), (0.13, -0.72), (0.12, -0.72), (0.08, -0.60)], sides=24, rotation=lay)
    for i in range(4):
        out = turn(90 * i + 45, "z") @ np.array([1.0, 0, 0])
        corners = [out * r + np.array([0, 0, z]) for r, z in ((0.16, 0.18), (0.42, 0.52), (0.42, 0.72), (0.16, 0.60))]
        thick = np.cross(out, [0, 0, 1.0]) * 0.012
        m.polygon("rocket white", [c + thick for c in corners], thick)
        m.polygon("rocket white", [c - thick for c in corners[::-1]], -thick)
        for a, b in zip(corners, corners[1:]):
            m.beam("rocket white", a, b, 0.024, 0.012, bevel=0.004)
    return m
