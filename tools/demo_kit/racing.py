"""A road over hills, and what stands beside it on the day of a race."""
import numpy as np

from . import village as v
from .bodywork import bent, facing
from .shapes import UP, along, turn, unit


class Way:
    """A closed line on the map, `points` (x, z), measured in metres."""

    def __init__(self, points):
        self.points = np.asarray(points, float)
        around = np.vstack([self.points, self.points[:1]])
        self.at = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(around, axis=0).T))])
        self.around, self.long = around, self.at[-1]

    def spot(self, s):
        s = np.asarray(s, float) % self.long
        return np.stack([np.interp(s, self.at, self.around[:, k]) for k in (0, 1)], -1)

    def heading(self, s, step=1.2):
        """The way it runs there."""
        return unit(self.spot(np.asarray(s) + step) - self.spot(np.asarray(s) - step))

    def bend(self, s, step=5.0):
        """How sharply it turns: 1 / radius, above 0 towards +X of a car that
        looks along it."""
        a, b = self.heading(np.asarray(s) - step), self.heading(np.asarray(s) + step)
        return np.arcsin(np.clip(a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0], -1, 1)) / (2 * step)

    def beside(self, s, off):
        """`off` metres to the right of its middle."""
        h = self.heading(s)
        return self.spot(s) + np.stack([-h[..., 1], h[..., 0]], -1) * np.asarray(off)[..., None]

    def far(self, x, z):
        """How far places are from it."""
        out = np.full(np.shape(x), 1e9)
        for a, b in zip(self.around, self.around[1:]):
            way = b - a
            t = np.clip(((x - a[0]) * way[0] + (z - a[1]) * way[1]) / (way @ way), 0, 1)
            out = np.minimum(out, np.hypot(x - a[0] - t * way[0], z - a[1] - t * way[1]))
        return out


def strip(m, way, height, ss, offs, stuff, lift=0.0):
    """Skin along the way: `ss` are places on it, `offs` lines beside it, with
    `lift(j)` metres over the land. `stuff(i, j)` names each field's material."""
    ss, offs = np.asarray(ss, float), np.asarray(offs, float)
    p = way.beside(ss[:, None] + 0 * offs[None], np.broadcast_to(offs, (len(ss), len(offs))))
    up = np.broadcast_to(lift, len(offs))
    points = np.stack([p[..., 0], height(p[..., 0], p[..., 1]) + up, p[..., 1]], -1)
    along_, across = np.gradient(points, axis=0), np.gradient(points, axis=1)
    normals = unit(np.cross(across, along_))
    normals *= np.sign(normals[..., 1:2])
    uvs = np.stack(np.broadcast_arrays(offs[None], ss[:, None]), -1)
    fields = {}
    for i in range(len(ss) - 1):
        for j in range(len(offs) - 1):
            name = stuff(i, j)
            if name:
                fields.setdefault(name, []).append((i, j))
    n = len(offs)
    for name, cells in fields.items():
        c = np.array(cells)
        a, b = c[:, 0] * n + c[:, 1], c[:, 0] * n + c[:, 1] + 1
        faces = np.concatenate([np.stack([a, b, b + n], 1), np.stack([a, b + n, a + n], 1)])
        used, back = np.unique(faces, return_inverse=True)
        m.add(name, points.reshape(-1, 3)[used], normals.reshape(-1, 3)[used], uvs.reshape(-1, 2)[used], back)


def road(way, height, half=6.0, start=None):
    """Tar with its lines, a chequered line at `start`, and kerbs in bends."""
    m = v.mesh(95)
    count = int(round(way.long / 0.9 / 10)) * 10
    ss = np.linspace(0, way.long, count + 1)
    edges = [-half - 0.02, -half, -half + 0.22, -half + 0.36, *np.linspace(-half + 1.4, -0.07, 5), *np.linspace(0.07, half - 1.4, 5), half - 0.36, half - 0.22, half, half + 0.02]
    lift = np.array([-0.10, *[0.015] * (len(edges) - 2), -0.10])
    if start is not None:
        near = int(np.argmin(np.abs(ss - start)))
        ss = np.concatenate([ss[:near + 1], ss[near] + np.array([0.3, 0.6]), ss[near + 1:]])

    def stuff(i, j):
        if j in (2, len(edges) - 4):
            return "road paint"
        k = i if start is None or i <= near else max(near, i - 2)
        return "road paint" if edges[j] == -0.07 and k % 10 < 4 else "asphalt"

    strip(m, way, height, ss, edges, stuff, lift)
    if start is not None:
        squares = np.arange(-half + 0.4, half - 0.2, 0.4)
        strip(m, way, height, ss[near] + np.arange(4) * 0.4, squares, lambda i, j: "road paint" if (i + j) % 2 else "paint black", 0.021)

    # Kerbs where it bends, inside from the start of the bend, outside after it.
    ss = np.arange(0, way.long, 0.5)
    bend = way.bend(ss)
    for side in (-1, 1):
        wanted = np.zeros(len(ss), bool)
        for shift, sign, least in ((0, side, 0.024), (-14, -side, 0.034)):
            wanted |= np.roll(bend, -shift * 1) * sign > least
        starts = np.flatnonzero(wanted & ~np.roll(wanted, 1))
        for a in starts:
            b = a
            while wanted[b % len(ss)]:
                b += 1
            cells = (b - a) // 2 * 2
            if cells < 12:
                continue
            offs = side * np.array([half - 0.10, half + 0.0, half + 0.45, half + 0.85, half + 0.95])
            order = offs if side > 0 else offs[::-1]
            lift = np.array([0.012, 0.025, 0.060, 0.050, -0.08])
            strip(m, way, height, (a + np.arange(cells + 1)) * 0.5, order, lambda i, j: "kerb red" if i // 2 % 2 else "road paint", lift if side > 0 else lift[::-1])
    return m


# --- Things ---------------------------------------------------------------------

def cone():
    """0.6 m high, around its middle."""
    m = v.mesh(96)
    m.box("rubber", (0, -0.285, 0), (0.37, 0.03, 0.37), bevel=0.012)
    r = lambda y: 0.135 + (0.022 - 0.135) * (y + 0.27) / 0.565
    bands = [(-0.27, "cone"), (-0.13, "road paint"), (-0.02, "cone"), (0.07, "road paint"), (0.15, "cone"), (0.295, None)]
    for (a, name), (b, _) in zip(bands, bands[1:]):
        m.lathe(name, [(r(a), a), (r(b), b)], sides=32)
    m.lathe("cone", [(0.15, -0.272), (0.15, -0.262), (0.135, -0.255)], sides=32)
    m.lathe("cone", [(0.022, 0.295), (0.018, 0.301), (0.010, 0.300), (0.008, 0.25)], sides=20)
    return m


def tyres(high=4, seed=0):
    """A stack of old tyres."""
    m, rng = v.mesh(97), np.random.default_rng(seed)
    r, wide = 0.31, 0.19
    for i in range(high):
        at = (rng.normal(0, 0.012), 0.1 + i * (wide + 0.005), rng.normal(0, 0.012))
        profile = [(0.17, -0.085), (0.20, -0.095), (0.265, -0.095), (r - 0.012, -0.080), (r, -0.055), (r, -0.02), (r - 0.01, -0.017), (r - 0.01, 0.017), (r, 0.02), (r, 0.055),
                   (r - 0.012, 0.080), (0.265, 0.095), (0.20, 0.095), (0.17, 0.085), (0.18, 0.05), (0.27, 0.0)]
        m.lathe("tyre white" if i % 2 else "rubber", profile, at, 40, turn(rng.normal(0, 1.2), "x"), crease=50)
    return m


def ramp(wide, tall, long, rows=9):
    """Planks on trestles that rise towards -Z, around the middle of the floor."""
    m = v.mesh(98)
    a, b = np.array([0, 0.02, long / 2]), np.array([0, tall, -long / 2])
    way, size = unit(b - a), np.linalg.norm(b - a)
    out = np.cross(way, [1, 0, 0]) * (1 if np.cross(way, [1, 0, 0])[1] > 0 else -1)
    count = int(size / 0.24)
    spin = np.column_stack([[1, 0, 0], out, np.cross([1, 0, 0], out)])
    for i in range(count):
        m.box("planks", a + way * (i + 0.5) * size / count - out * 0.03, (wide, 0.05, size / count - 0.008), spin, 0.006, grain=0)
    for x in np.linspace(-wide / 2 + 0.12, wide / 2 - 0.12, 4):
        m.beam("timber", a + [x, -0.07, -0.25], b + [x, -0.13, 0.03], 0.12, 0.14)
        for t in np.linspace(0.3, 1, 4):
            y = tall * t - 0.2
            z = long / 2 - long * t + 0.08
            if y > 0.12:
                m.beam("timber", (x, 0, z), (x, y, z), 0.12, 0.12)
    for t in (0.65, 1.0):
        z, y = long / 2 - long * t + 0.08, tall * t - 0.25
        for s in (-1, 1):
            m.beam("timber", (-s * (wide / 2 - 0.15), 0.08, z), (s * (wide / 2 - 0.15), y, z), 0.05, 0.11)
    for s in (-1, 1):
        m.beam("kerb red", a + [s * (wide / 2 - 0.05), 0.025, 0], b + [s * (wide / 2 - 0.05), 0.025, 0], 0.09, 0.03, bevel=0.008)
    return m


def sleeper(wide=6.0, tall=0.16, deep=0.5):
    """Two squared logs with clamps, around its middle, half in the ground."""
    m = v.mesh(99)
    for s in (-1, 1):
        m.box("timber", (0, 0, s * deep / 4), (wide, tall, deep / 2 - 0.012), bevel=0.02)
    for x in np.linspace(-wide / 2 + 0.35, wide / 2 - 0.35, 4):
        m.box("iron", (x, tall / 2 + 0.001, 0), (0.06, 0.012, deep - 0.05), bevel=0.003)
    return m


def platform(wide=6.0, tall=0.24, deep=6.0):
    """A low stage of stone slabs, around its middle."""
    m, rng = v.mesh(100), np.random.default_rng(4)
    n = 6
    for i in range(n):
        for k in range(n):
            m.box("stone", (-wide / 2 + (i + 0.5) * wide / n, 0, -deep / 2 + (k + 0.5) * deep / n), (wide / n - 0.012, tall, deep / n - 0.012), bevel=0.022, grain=int(rng.integers(0, 2)) * 2)
    return m


def skid_pan(wide=26.0, deep=14.0):
    """Smooth painted concrete under a film of water, in a frame of stone."""
    m = v.mesh(101)
    m.box("wet concrete", (0, 0, 0), (wide - 0.4, 0.034, deep - 0.4), bevel=0.0)
    for s in (-1, 1):
        m.box("road paint", (0, 0.001, s * (deep / 2 - 0.1)), (wide, 0.04, 0.2), bevel=0.008)
        m.box("road paint", (s * (wide / 2 - 0.1), 0.001, 0), (0.2, 0.04, deep - 0.4), bevel=0.008)
    for r in (2.2, 4.6):
        ring = np.array([[(rr * np.cos(a), 0.0178, rr * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 61)] for rr in (r, r + 0.12)])
        m.grid("road paint", ring, ring[..., [0, 2]], normals=np.tile(UP, (2, 61, 1)))
    return m


def gantry(wide=15.0, tall=5.4):
    """An arch of steel and timber over the road; the banner hangs from it."""
    m = v.mesh(102)
    for s in (-1, 1):
        x = s * wide / 2
        m.box("stone", (x, 0.2, 0), (1.1, 0.7, 1.1), bevel=0.04)
        posts = [(x + dx, dz) for dx in (-0.25, 0.25) for dz in (-0.25, 0.25)]
        for px, pz in posts:
            m.tube("frame metal", [(px, 0.4, pz), (px, tall + 0.5, pz)], 0.035, 10)
        for i in range(8):
            y0, y1 = 0.6 + i * 0.62, 0.6 + (i + 1) * 0.62
            f = 1 if i % 2 else -1
            for d in (-0.25, 0.25):
                m.tube("frame metal", [(x - 0.25 * f, y0, d), (x + 0.25 * f, y1, d)], 0.016, 8)
                m.tube("frame metal", [(x + d, y0, -0.25 * f), (x + d, y1, 0.25 * f)], 0.016, 8)
    for y in (tall, tall + 0.5):
        for z in (-0.25, 0.25):
            m.tube("frame metal", [(-wide / 2 - 0.25, y, z), (wide / 2 + 0.25, y, z)], 0.035, 10)
    bays = 24
    for i in range(bays):
        a, b = (-wide / 2 + wide * k / bays for k in (i, i + 1))
        f = 0.5 * (i % 2)
        for z in (-0.25, 0.25):
            m.tube("frame metal", [(a, tall + f, z), (b, tall + 0.5 - f, z)], 0.016, 8)
    return m


def banner(wide=9.6, tall=1.35):
    """Cloth with a picture on both sides, its upper edge at y = 0."""
    m = v.mesh(103)
    for side in (-1, 1):
        n = 40
        x = np.linspace(-wide / 2, wide / 2, n + 1)
        rows = [[(a, -t * tall - 0.05 * np.sin(np.pi * (a / wide * 6)) ** 2 * (1 if t == 0 else 0.4), 0.05 * np.sin(a * 1.9 + t * 2) * t + side * 0.004) for a in x] for t in (0, 0.25, 0.5, 0.75, 1)]
        u = np.linspace(1, 0, n + 1) if side > 0 else np.linspace(0, 1, n + 1)
        m.grid("banner", rows, [[(c, t) for c in u] for t in (0, 0.25, 0.5, 0.75, 1)], flip=side < 0)
    for a in np.linspace(-wide / 2 + 0.1, wide / 2 - 0.1, 9):
        m.tube("rope", [(a, 0.12, 0), (a, -0.06, 0)], 0.008, 6)
    return m


def flag(tall=5.0, color="flag"):
    """A pennant on a pole."""
    m = v.mesh(104)
    m.tube("frame metal", [(0, 0, 0), (0, tall, 0)], 0.028, 12)
    m.lathe("brass", [(0.0, tall - 0.01), (0.04, tall + 0.02), (0.045, tall + 0.05), (0.03, tall + 0.085), (0.0, tall + 0.095)], sides=16)
    n = 18
    rows = [[(0.03 + 1.5 * a, tall - 0.08 - 0.85 * t * (1 - 0.55 * a) - 0.16 * a - 0.12 * a * a, 0.13 * np.sin(a * 7 + t) * a) for a in np.linspace(0, 1, n)] for t in np.linspace(0, 1, 5)]
    m.grid(color, rows, [[(a, t) for a in np.linspace(0, 1.5, n)] for t in np.linspace(0, 1, 5)])
    return m


def pump():
    """A petrol pump of the fifties with its hose."""
    m = v.mesh(105)
    m.box("stone", (0, 0.06, 0), (0.75, 0.12, 0.6), bevel=0.02)
    m.box("paint red", (0, 0.86, 0), (0.55, 1.48, 0.42), bevel=0.07)
    m.box("paint cream", (0, 1.35, 0.205), (0.44, 0.40, 0.02), bevel=0.008)
    m.box("window", (0, 1.38, 0.216), (0.38, 0.22, 0.008), bevel=0.003)
    m.box("chrome", (0, 1.10, 0.212), (0.50, 0.025, 0.02), bevel=0.006)
    m.box("chrome", (0, 0.24, 0.0), (0.565, 0.03, 0.435), bevel=0.008)
    m.lathe("paint cream", [(0.0, -0.05), (0.19, -0.05), (0.205, -0.03), (0.205, 0.03), (0.19, 0.05), (0.0, 0.05)], (0, 1.84, 0), 36, facing((0, 0, 1)))
    m.lathe("paint red", [(0.0, 0.052), (0.14, 0.052), (0.14, 0.055), (0.0, 0.056)], (0, 1.84, 0), 36, facing((0, 0, 1)))
    m.lathe("chrome", [(0.05, 1.59), (0.05, 1.66)], sides=16)
    m.tube("rubber", bent([(0.27, 1.05, 0.05), (0.42, 0.75, 0.08), (0.47, 0.35, 0.10), (0.40, 0.30, 0.12), (0.36, 0.70, 0.12), (0.33, 1.02, 0.12)]), 0.017, 10)
    m.beam("alloy", (0.33, 1.00, 0.12), (0.32, 1.18, 0.12), 0.05, 0.05)
    return m


def drum(color="paint blue"):
    m = v.mesh(106)
    r = 0.29
    profile = [(0.0, 0.0), (r, 0.0), (r + 0.008, 0.012), (r, 0.025)]
    for y in (0.29, 0.58):
        profile += [(r, y - 0.03), (r + 0.014, y), (r, y + 0.03)]
    m.lathe(color, [*profile, (r, 0.855), (r + 0.008, 0.868), (r, 0.88), (r - 0.012, 0.872), (r - 0.014, 0.855), (0.0, 0.855)], sides=40, crease=25)
    m.lathe("chrome", [(0.0, 0.855), (0.035, 0.855), (0.035, 0.872), (0.0, 0.874)], (0.16, 0, 0), 14)
    return m


def tool_cart():
    m = v.mesh(107)
    for y in (0.22, 0.52, 0.82):
        m.box("paint red", (0, y, 0), (0.75, 0.05, 0.42), bevel=0.01)
    m.box("paint red", (0, 0.68, 0.0), (0.72, 0.26, 0.40), bevel=0.01)
    for y in (0.62, 0.74):
        m.box("chrome", (0, y, 0.205), (0.30, 0.018, 0.02), bevel=0.005)
        m.box("gap", (0, y + 0.055, 0.2005), (0.70, 0.005, 0.004), bevel=0.0)
    for x in (-0.35, 0.35):
        for z in (-0.18, 0.18):
            m.beam("chrome", (x, 0.08, z), (x, 0.88, z), 0.025, 0.025, bevel=0.005)
            m.lathe("rubber", [(0.0, -0.015), (0.045, -0.015), (0.045, 0.015), (0.0, 0.015)], (x, 0.045, z), 16, turn(90, "z"))
    rng = np.random.default_rng(2)
    for i in range(7):
        x, a = -0.28 + 0.09 * i, rng.normal(0, 9)
        spin = turn(90 + a)
        long = rng.uniform(0.18, 0.28)
        m.box("chrome", (x, 0.852, 0), (long, 0.012, 0.018), spin, 0.004)
        for s in (-1, 1):
            m.lathe("chrome", [(0.0, -0.007), (0.019, -0.007), (0.019, 0.007), (0.0, 0.007)], np.array([x, 0.853, 0]) + spin @ np.array([s * long / 2, 0, 0]), 8)
    return m


def jack_stand(m, at, tall):
    at = np.asarray(at, float)
    for a in (45, 135, 225, 315):
        m.beam("paint red", at + turn(a) @ np.array([0.13, 0, 0]), at + [0, tall - 0.08, 0], 0.025, 0.025, bevel=0.005)
    m.tube("chrome", [at + [0, tall - 0.12, 0], at + [0, tall, 0]], 0.018, 10)


def workshop(wide=13.0, deep=7.5, tall=3.7):
    """Two bays with open arches towards +Z, shelves and a bench inside."""
    m, half, rng = v.mesh(108), wide / 2, np.random.default_rng(12)
    gate, high = 4.3, 3.0
    holes = [(half - 0.55 - gate, 0.0, gate, high), (half + 0.55, 0.0, gate, high)]
    out = 0.35
    m.wall("masonry", (-half, 0, 0), (1, 0, 0), wide, tall, holes, out, "stone")
    m.wall("plaster", (half, 0, -out), (-1, 0, 0), wide, tall, [(wide - x - w, y, w, t) for x, y, w, t in holes], 0.0)
    light = [(1.6 + 2.4 * i, 1.5, 1.1, 1.0) for i in range(2)]
    for corner, right, long, where in (((half, 0, 0), (0, 0, -1), deep, light), ((half, 0, -deep), (-1, 0, 0), wide, []), ((-half, 0, -deep), (0, 0, 1), deep, light)):
        corner, right = np.array(corner, float), np.array(right, float)
        n = np.cross(right, UP)
        m.wall("masonry", corner, right, long, tall, where, out, "stone")
        m.wall("plaster", corner + right * long - n * out, -right, long, tall, [(long - x - w, y, w, t) for x, y, w, t in where], 0.0)
        for x, y, w, t in where:
            spin = np.column_stack([right, UP, n])
            middle = corner + right * (x + w / 2) + UP * (y + t / 2) - n * 0.2
            m.box("screen", middle, (w, t, 0.006), spin, 0.0)
            for d in (-w / 6, w / 6):
                m.box("iron", middle + right * d, (0.03, t, 0.03), spin, 0.004)
            m.box("iron", middle, (w, 0.03, 0.03), spin, 0.004)
    for x, y, w, t in holes:
        m.beam("timber", (-half + x - 0.25, t + 0.13, 0.03), (-half + x + w + 0.25, t + 0.13, 0.03), 0.16, 0.28, bevel=0.02)
        # Doors folded back against the wall.
        for s in (-1, 1):
            hinge = -half + x + (w if s > 0 else 0)
            for i in range(5):
                a = turn(-s * 100) @ np.array([-s * (0.10 + 0.2 * i), 0, 0])
                m.box("shutter green", (hinge + a[0], t / 2 + 0.01, 0.03 + a[2]), (0.195, t - 0.06, 0.045), turn(-s * 100), 0.006, grain=1)
            for h in (0.5, t - 0.5):
                a, b = (np.array([hinge, h, 0.03]) + turn(-s * 100) @ np.array([-s * d, 0, 0.03]) for d in (0.0, 0.95))
                m.beam("iron", a, b, 0.012, 0.06, bevel=0.003)
    n = 8
    for i in range(int(wide / 1.2)):
        for k in range(int(deep / 1.2)):
            m.box("floor concrete", (-half + (i + 0.5) * wide / int(wide / 1.2), -0.03, -(k + 0.5) * deep / int(deep / 1.2)), (wide / int(wide / 1.2) - 0.012, 0.08, deep / int(deep / 1.2) - 0.012), bevel=0.006)
    for x in np.linspace(-half + 0.8, half - 0.8, n):
        m.box("timber", (x, tall + 0.02, -deep / 2), (0.18, 0.22, deep + 0.3), bevel=0.02)
    # The roof runs along the front.
    roof = v.mesh(109)
    v.gable_roof(roof, deep, wide, tall, 2.3, over=0.6, front=0.5, seed=77)
    m.put(roof, (half, 0, -deep / 2), turn(90))
    for x in (-half, half):
        s = np.sign(x)
        order = [(x, tall, 0), (x, tall, -deep), (x, tall + 2.3, -deep / 2)]
        m.polygon("plaster", order if s > 0 else order[::-1])
        m.polygon("plaster", (order if s < 0 else order[::-1]) - np.array([s * 0.02, 0, 0]))
    # Bench along the back, with a vice, tins and tools on a board above.
    back = -deep + out
    m.box("planks", (-2.8, 0.92, back + 0.38), (5.2, 0.07, 0.72), bevel=0.01)
    for x in (-5.2, -3.6, -2.0, -0.4):
        for z in (0.12, 0.66):
            m.beam("timber", (x, 0, back + z), (x, 0.89, back + z), 0.09, 0.09)
    m.box("planks", (-2.8, 0.30, back + 0.38), (5.0, 0.04, 0.6), bevel=0.008)
    m.box("planks", (-2.8, 1.75, back + 0.03), (4.6, 0.95, 0.03), bevel=0.005)
    for i in range(24):
        x, y = -4.95 + 4.3 * (i % 12) / 11, 2.05 - 0.42 * (i // 12)
        long = rng.uniform(0.14, 0.30)
        m.box("chrome" if i % 3 else "iron", (x, y - long / 2, back + 0.06), (0.022, long, 0.014), bevel=0.004)
        m.lathe("chrome" if i % 3 else "iron", [(0.0, -0.007), (0.028, -0.007), (0.028, 0.007), (0.0, 0.007)], (x, y - long, back + 0.06), 8, facing((0, 0, 1)))
    m.box("iron", (-4.6, 1.03, back + 0.55), (0.14, 0.16, 0.24), bevel=0.02)
    m.box("iron", (-4.6, 1.10, back + 0.73), (0.18, 0.10, 0.05), bevel=0.012)
    m.tube("chrome", [(-4.72, 1.0, back + 0.84), (-4.48, 1.0, back + 0.84)], 0.009, 8)
    for i in range(9):
        h, r = rng.uniform(0.12, 0.24), rng.uniform(0.05, 0.085)
        m.lathe(["paint red", "paint blue", "paint cream", "alloy", "paint yellow"][i % 5], [(0.0, 0.0), (r, 0.0), (r, h), (r * 0.9, h + 0.008), (0.0, h + 0.008)], (-3.9 + 0.36 * i + rng.normal(0, 0.03), 0.955, back + rng.uniform(0.16, 0.4)), 20)
    # A rack of tyres on the right.
    for y in (0.5, 1.45):
        for z in (0.12, 0.52):
            m.tube("iron", [(1.2, y, back + z), (5.7, y, back + z)], 0.022, 8)
        for i in range(12):
            m.lathe("rubber", [(0.19, -0.10), (0.30, -0.10), (0.335, -0.06), (0.335, 0.06), (0.30, 0.10), (0.19, 0.10), (0.19, -0.10)], (1.5 + 0.35 * i + rng.normal(0, 0.015), y + 0.24, back + 0.32), 28, turn(90, "z"))
    for x in (1.2, 3.45, 5.7):
        for z in (0.12, 0.52):
            m.beam("iron", (x, 0, back + z), (x, 1.9, back + z), 0.05, 0.05)
    return m


def barrier(long=3.0):
    """A low fence of three rails, white on wooden posts, along +X from its
    middle."""
    m = v.mesh(110)
    for x in (-long / 2 + 0.05, 0.0):
        m.box("road paint", (x, 0.45, 0), (0.11, 1.1, 0.11), bevel=0.012)
    for y in (0.42, 0.82):
        m.box("road paint", (0, y, 0.075), (long - 0.004, 0.13, 0.035), bevel=0.008, grain=0)
    return m
