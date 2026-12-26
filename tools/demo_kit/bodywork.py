"""Bodies of vehicles: one skin of metal with windows, doors and stripes cut
into it, and the wheels, lamps and tubes that go on it.

A vehicle looks along -Z, with +X on its right.
"""
import numpy as np

from .shapes import Mesh, turn, unit
from .skin import split, surface


def curve(*points):
    """A smooth line through `(at, value)`, level beyond its ends, and never
    higher or lower than the points around it."""
    at, value = np.array(points, float).T
    gap, rise = np.diff(at), np.diff(value)
    lean = rise / gap
    slope = np.zeros(len(at))
    same = lean[:-1] * lean[1:] > 0
    slope[1:-1][same] = 2 * lean[:-1][same] * lean[1:][same] / (lean[:-1] + lean[1:])[same]

    def read(x):
        x = np.clip(x, at[0], at[-1])
        i = np.clip(np.searchsorted(at, x) - 1, 0, len(gap) - 1)
        t = (x - at[i]) / gap[i]
        return (value[i] * (1 + 2 * t) * (1 - t) ** 2 + slope[i] * gap[i] * t * (1 - t) ** 2
                + value[i + 1] * t * t * (3 - 2 * t) - slope[i + 1] * gap[i] * t * t * (1 - t))
    return read


def below(line, along, across):
    """How far points are above the line `across = line(along)`."""
    e = 5e-3
    steep = (line(along + e) - line(along - e)) / (2 * e)
    return (across - line(along)) / np.sqrt(1 + np.minimum(steep * steep, 9))


# --- Drawings on a flat side, as distances ------------------------------------

def outline(*corners, round=0.0):
    """Inside of a closed line, its corners rounded."""
    p = np.array(corners, float)

    def distance(x, y):
        at = np.stack([x, y], -1)
        far, inside = np.full(x.shape, 1e9), np.zeros(x.shape, bool)
        for a, b in zip(p, np.roll(p, -1, 0)):
            way, to = b - a, at - a
            t = np.clip(to @ way / (way @ way), 0, 1)
            far = np.minimum(far, np.linalg.norm(to - t[..., None] * way, axis=-1))
            crosses = (a[1] > y) != (b[1] > y)
            inside ^= crosses & (x < a[0] + (y - a[1]) * way[0] / (way[1] if way[1] else 1e-12))
        return np.where(inside, -far, far)

    if not round:
        return distance
    # Shrunk and grown again, which rounds the corners.
    middle = p.mean(0)
    smaller = outline(*(middle + (p - middle) * (1 - round * 1.3 / np.linalg.norm(p - middle, axis=1, keepdims=True))))
    return lambda x, y: smaller(x, y) - round


def oval(centre, wide, tall):
    return lambda x, y: (np.hypot((x - centre[0]) / wide, (y - centre[1]) / tall) - 1) * min(wide, tall)


def stroke(points, half):
    """A line with round ends, `half` its width."""
    p = np.array(points, float)

    def distance(x, y):
        at, far = np.stack([x, y], -1), np.full(x.shape, 1e9)
        for a, b in zip(p, p[1:]):
            way, to = b - a, at - a
            t = np.clip(to @ way / (way @ way), 0, 1)
            far = np.minimum(far, np.linalg.norm(to - t[..., None] * way, axis=-1))
        return far - half
    return distance


def grown(drawing, by):
    return lambda x, y: drawing(x, y) - by


# As if written on a board one unit high, its middle at zero.
DIGITS = {"1": [(-0.14, 0.32), (0.05, 0.5), (0.05, -0.5)], "2": [(-0.24, 0.28), (-0.1, 0.48), (0.12, 0.48), (0.25, 0.28), (0.2, 0.05), (-0.26, -0.48), (0.27, -0.48)],
          "4": [(0.1, -0.5), (0.1, 0.48), (-0.27, -0.2), (0.28, -0.2)], "7": [(-0.27, 0.46), (0.27, 0.46), (-0.08, -0.5)],
          "3": [(-0.24, 0.48), (0.24, 0.48), (-0.02, 0.1), (0.2, 0.0), (0.26, -0.25), (0.08, -0.48), (-0.24, -0.4)]}


def digits(text, centre, tall, half=None, mirrored=False):
    step, way = 0.72 * tall, -1 if mirrored else 1
    marks = [stroke([(centre[0] + way * (x * tall + step * (i - (len(text) - 1) / 2)), centre[1] + y * tall) for x, y in DIGITS[c]], half or tall * 0.085)
             for i, c in enumerate(text)]
    return lambda x, y: np.min([m(x, y) for m in marks], 0)


# --- The skin -----------------------------------------------------------------

VIEWS = {"side": lambda p: (p[:, 2], p[:, 1]), "front": lambda p: (p[:, 0], p[:, 1]), "top": lambda p: (p[:, 0], p[:, 2])}
FACING = {"left": (0, -1), "right": (0, 1), "front": (2, -1), "back": (2, 1), "top": (1, 1), "sides": (0, 0)}


class Shell:
    """A skin around `field`, all of one material until something is painted."""

    def __init__(self, field, low, high, cell=0.022, material="paint"):
        self.field = field
        self.points, self.normals, self.faces = surface(field, low, high, cell)
        self.names, self.kind = [material], np.zeros(len(self.faces), int)

    @classmethod
    def of(cls, mesh, material):
        """A smooth mesh of one material, to be painted."""
        self, part = cls.__new__(cls), mesh.parts[material]
        self.points, self.normals = np.concatenate(part.points), np.concatenate(part.normals)
        self.faces = np.concatenate(part.faces)
        self.names, self.kind = [material], np.zeros(len(self.faces), int)
        return self

    def leave_out(self, material):
        """Removes what has been painted so."""
        keep = self.kind != self.names.index(material)
        self.faces, self.kind = self.faces[keep], self.kind[keep]

    def cut(self, view, drawing):
        """New edges along a drawing, and which triangles it covers."""
        values = drawing(*VIEWS[view](self.points))
        self.points, self.normals, self.faces, under, own = split(self.points, self.normals, self.faces, values)
        self.kind = self.kind[own]
        return under, own

    def paint(self, material, view, drawing, facing, more=0.3, where=None):
        """What `drawing` covers, seen from the "side", "front" or "top", gets
        another material, where the skin faces that way by `more`. `where`
        takes points and leaves some out."""
        self.dip(material, self.cut(view, drawing)[0], facing, more, where)

    def line(self, material, view, drawing, facing, more=0.3, where=None, half=0.0038):
        """Only a thin line along the edge of `drawing`, such as a door's gap."""
        within, _ = self.cut(view, grown(drawing, half))
        inner, own = self.cut(view, grown(drawing, -half))
        self.dip(material, within[own] & ~inner, facing, more, where)

    def dip(self, material, under, facing, more, where):
        axis, way = FACING[facing]
        lean = self.normals[self.faces].mean(1)[:, axis]
        under &= (np.abs(lean) if way == 0 else lean * way) > more
        if where is not None:
            under &= where(self.points[self.faces].mean(1))
        if material not in self.names:
            self.names.append(material)
        self.kind[under] = self.names.index(material)

    def into(self, mesh):
        for i, name in enumerate(self.names):
            mine = self.faces[self.kind == i]
            if len(mine):
                used, back = np.unique(mine, return_inverse=True)
                mesh.add(name, self.points[used], self.normals[used], self.points[used][:, [0, 2]], back)

    def touch(self, start, way, reach=2.5):
        """Where a line from `start` meets the skin first."""
        way = unit(way)
        t = np.linspace(0, reach, 1500)
        inside = self.field(np.asarray(start, float) + t[:, None] * way) < 0
        if not inside.any():
            raise ValueError(f"nothing along {way} from {start}")
        return np.asarray(start, float) + t[inside.argmax()] * way


def around_wheel(p, z, y, r):
    """Distance from the round of a wheel, across the whole vehicle."""
    return np.hypot(p[..., 2] - z, p[..., 1] - y) - r


# --- What goes on it ------------------------------------------------------------

def bent(points, steps=8):
    """A smooth line through a few points."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, steps, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.array([*out, p[-2]])


def facing(way):
    """The rotation that turns +Y, the axis of a lathe, to `way`."""
    y = unit(way)
    x = unit(np.cross(y, (0, 1, 0) if abs(y[1]) < 0.9 else (0, 0, 1)))
    return np.column_stack([x, y, np.cross(x, y)])


def lamp(m, at, way, r, glass="lamp", deep=0.05):
    """A round lamp in a ring of chrome."""
    spin = facing(way)
    m.lathe("chrome", [(r * 0.90, -deep), (r * 1.10, -deep), (r * 1.13, 0.0), (r * 1.08, 0.014), (r * 0.96, 0.016), (r * 0.94, 0.004)], at, 36, spin, crease=60)
    m.lathe(glass, [(r * 0.96, 0.0)] + [(r * 0.96 * np.cos(a), 0.30 * r * np.sin(a)) for a in np.linspace(0.12, np.pi / 2 - 1e-3, 8)], at, 36, spin, crease=80)


def tyre(m, r, wide, rim, shoulder=0.22):
    """Rubber with grooves, turned about Y; `rim` is its inner radius."""
    w = wide / 2
    s = shoulder * wide
    side = [(rim, -w * 0.80), (rim + 0.01, -w * 0.94), ((rim + r) / 2, -w * 1.03), (r - s * 0.8, -w * 0.99), (r - s * 0.22, -w * 0.88), (r, -w * 0.66)]
    tread = []
    for x in (-0.36, 0.0, 0.36):
        g = 0.05 * w
        tread += [(r, w * x - g), (r - 0.012, w * x - g * 0.8), (r - 0.012, w * x + g * 0.8), (r, w * x + g)]
    m.lathe("rubber", side + tread + [(a, -b) for a, b in side[::-1]], (0, 0, 0), 56, turn(90, "z"), crease=40)


def knobs(m, r, wide, count):
    """Blocks of rubber for soft ground."""
    for i in range(count):
        for k, x in enumerate((-0.36, -0.12, 0.12, 0.36)):
            a = 360 * (i + 0.5 * (k % 2)) / count
            m.box("rubber", turn(a, "x") @ np.array([x * wide, r, 0]), (wide * 0.2, 0.05, 2 * np.pi * r / count * 0.55), turn(a, "x"), 0.006)


def rim(m, r, wide, spokes=8, material="alloy", dish=0.35, hub=0.24):
    """A cast wheel. Both faces are alike, so that it fits either side."""
    w = wide / 2
    axis = turn(90, "z")
    lip = [(r + 0.014, 0.86), (r + 0.014, 0.96), (r, 0.97), (r - 0.012, 0.88), (r - 0.022, 0.4)]
    m.lathe(material, [(a, w * b) for a, b in lip] + [(a, -w * b) for a, b in lip[::-1]], (0, 0, 0), 56, axis, crease=35)
    f = w * (1 - dish)
    m.lathe(material, [(0, -f - 0.012), (r * hub * 0.55, -f - 0.012), (r * hub, -f + 0.004), (r * hub * 1.1, -f * 0.6), (r * hub * 1.1, f * 0.6), (r * hub, f - 0.004), (r * hub * 0.55, f + 0.012), (0, f + 0.012)],
            (0, 0, 0), 28, axis, crease=30)
    m.lathe("iron dark", [(0, -f * 0.25), (r * 0.80, -f * 0.25), (r * 0.80, f * 0.25), (0, f * 0.25)], (0, 0, 0), 40, axis)
    for i in range(spokes):
        spin = turn(360 * i / spokes, "x")
        for side in (-1, 1):
            inner, outer = spin @ np.array([side * f * 0.92, r * hub * 0.9, 0]), spin @ np.array([side * f * 1.05, r - 0.014, 0])
            m.beam(material, inner, outer, r * 1.5 / spokes, 0.022, bevel=0.007)
            m.lathe("chrome", [(0, 0.012), (0.009, 0.010), (0.010, -0.01)], spin @ np.array([side * (f + 0.004), r * hub * 0.72, 0]), 8, facing((side, 0, 0)))


def tube_frame(m, material, lines, r):
    for line in lines:
        m.tube(material, bent(line) if len(line) > 2 else np.array(line, float), r, 12)


def mirrored(line):
    return [np.asarray(p, float) * [-1, 1, 1] for p in line]


def seat(m, at, wide=0.46, tall=0.62, lean=14, material="leather"):
    """A bucket seat; `at` is the middle of its cushion's lower edge."""
    at = np.asarray(at, float)
    m.box(material, at + [0, 0.06, 0], (wide, 0.12, 0.46), turn(7, "x"), 0.045)
    back = turn(lean, "x")
    m.box(material, at + [0, 0.10, 0.22] + back @ np.array([0, tall / 2, 0]), (wide * 0.96, tall, 0.11), back, 0.045)
    for s in (-1, 1):
        m.box(material, at + [s * wide * 0.47, 0.11, 0.0], (0.075, 0.13, 0.42), turn(7, "x"), 0.035)
        m.box(material, at + [s * wide * 0.45, 0.10, 0.17] + back @ np.array([0, tall * 0.42, 0]), (0.075, tall * 0.72, 0.13), back, 0.035)


def steering_wheel(m, at, way, r=0.17):
    """`way`: along its column, towards the driver."""
    spin, at = facing(way), np.asarray(at, float)
    ring = np.array([at + spin @ np.array([r * np.cos(a), 0, r * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 33)])
    m.tube("leather", ring, 0.014, 10, False)
    for a in (90, 210, 330):
        m.beam("chrome", at + spin @ np.array([0, -0.015, 0]), at + spin @ np.array([r * np.cos(np.radians(a)), 0, r * np.sin(np.radians(a))]), 0.03, 0.005, bevel=0.002)
    m.lathe("leather", [(0.0, 0.012), (0.03, 0.008), (0.034, -0.03), (0.018, -0.04)], at, 20, spin)


def new():
    return Mesh({"leather": 0.5, "planks": 1.6})
