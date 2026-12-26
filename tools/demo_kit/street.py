"""What stands in the street of a crowded city: road, lamps, rails, signs,
machines that sell things, food stalls, cables, a railway overhead."""
import numpy as np

from .city import new, railing, rooms
from .palaces import hex_lamp
from .shapes import turn

KERB = 0.15


def road(long, half=7.0, lanes=(-3.5, 0.0, 3.5), crossings=(), ends=True):
    """Asphalt along Z around the origin, with its paint."""
    m = new(2)
    m.polygon("asphalt", [(-half, 0, long / 2), (half, 0, long / 2), (half, 0, -long / 2), (-half, 0, -long / 2)], (0, 1, 0))
    line = lambda x, z0, z1, wide=0.13, paint="road paint": m.polygon(paint, [(x - wide / 2, 0.006, z1), (x + wide / 2, 0.006, z1), (x + wide / 2, 0.006, z0), (x - wide / 2, 0.006, z0)], (0, 1, 0))
    clear = lambda z: all(abs(z - c) > 5.5 for c in crossings)
    for x in lanes:
        if x == 0:
            for s in (-0.16, 0.16):
                z = -long / 2
                while z < long / 2:
                    if clear(z + 1):
                        line(x + s, z, z + 2, 0.12, "road paint yellow")
                    z += 2
        else:
            for z in np.arange(-long / 2 + 1, long / 2 - 2, 8.0):
                if clear(z + 1.5):
                    line(x, z, z + 3)
    for s in (-1, 1):
        line(s * (half - 0.35), -long / 2, long / 2, 0.12)
    for c in crossings:
        for x in np.arange(-half + 0.8, half - 0.5, 1.0):
            line(x, c - 2, c + 2, 0.5)
        for s in (-1, 1):
            z = c - s * 3.6
            m.polygon("road paint", [(min(0.3 * s, s * (half - 0.6)), 0.006, z + 0.2), (max(0.3 * s, s * (half - 0.6)), 0.006, z + 0.2), (max(0.3 * s, s * (half - 0.6)), 0.006, z - 0.2),
                                     (min(0.3 * s, s * (half - 0.6)), 0.006, z - 0.2)], (0, 1, 0))
    return m


def pavement(wide, long):
    """Slabs with a kerb all around; its top is `KERB` above the road."""
    m = new(3)
    x, z, k = wide / 2, long / 2, 0.22
    m.polygon("hexagons", [(-x + k, KERB, z - k), (x - k, KERB, z - k), (x - k, KERB, -z + k), (-x + k, KERB, -z + k)], (0, 1, 0))
    for a, b in (((-x, z), (x, z)), ((x, z), (x, -z)), ((x, -z), (-x, -z)), ((-x, -z), (-x, z))):
        a, b = np.array(a), np.array(b)
        way = (b - a) / np.linalg.norm(b - a)
        inward = np.array([way[1], -way[0]]) * k / 2
        inward = inward if inward @ -a > 0 else -inward
        p, q = a + inward, b + inward
        m.beam("concrete", (p[0], 0.02, p[1]), (q[0], 0.02, q[1]), k, 2 * (KERB - 0.01), bevel=0.025)
        # What blind people follow with their stick.
        p, q = a + inward * 8, b + inward * 8
        m.beam("gold worn", (p[0], KERB, p[1]), (q[0], KERB, q[1]), 0.30, 0.012)
    return m


def lamp_post(glow="glow lamp"):
    """Leans over the road along -Z; the light hangs 7.7 m up, 2.2 m out."""
    m = new(4)
    m.box("concrete dark", (0, 0.25, 0), (0.42, 0.5, 0.42), bevel=0.03)
    for s in (-1, 1):
        # Two blades that part at the foot and meet again over the road.
        line = [(s * 0.20, 0.4, 0), (s * 0.07, 3.0, 0.10), (s * 0.12, 6.0, 0.0), (s * 0.10, 7.7, -1.0), (s * 0.16, 7.86, -2.9)]
        for a, b in zip(line, line[1:]):
            m.beam("post", a, b, 0.07, 0.16)
            m.beam("gold", np.add(a, (s * 0.04, 0, 0)), np.add(b, (s * 0.04, 0, 0)), 0.02, 0.05)
    for y in (1.6, 3.0, 4.5, 6.0):
        m.beam("gold", (-0.13, y, 0.03), (0.13, y + 0.25, 0.03), 0.03, 0.05)
    m.box("post", (0, 7.80, -2.2), (0.40, 0.08, 1.5), bevel=0.02)
    m.box(glow, (0, 7.74, -2.2), (0.24, 0.05, 1.36))
    m.box("casing", (0.14, 1.5, 0), (0.16, 0.5, 0.26), bevel=0.02)
    m.box("casing", (0, 4.9, 0.22), (0.16, 0.13, 0.32), bevel=0.02)
    m.lathe("gap", [(0.045, 0.0), (0.0, 0.0)], (0, 4.9, 0.39), 12, turn(90, "x"))
    return m


def rail(long=4.0):
    """A stretch of the rail along the kerb, along X."""
    m = new(5)
    for x in np.linspace(-long / 2, long / 2, 3)[:-1] + long / 4:
        m.tube("post", [(x, 0, 0), (x, 0.95, 0)], 0.035, 8)
    for y in (0.45, 0.72, 0.95):
        m.tube("post" if y < 0.9 else "gold worn", [(-long / 2, y, 0), (long / 2, y, 0)], 0.026, 7)
    return m


def signal():
    """A traffic light that looks along +Z, over the road along -X."""
    m = new(6)
    m.tube("post", [(0, 0, 0), (0, 6.0, 0)], 0.09, 10)
    m.tube("post", [(0, 5.7, 0), (-5.2, 6.0, 0)], 0.055, 9)
    for x in (-4.6, -1.8):
        m.box("casing", (x, 5.75, 0.08), (1.05, 0.40, 0.18), bevel=0.05)
        for k, glow in enumerate(("glow green", "gap", "gap")):
            m.lathe(glow, [(0.13, 0.0), (0.0, 0.02)], (x - 0.33 + 0.33 * k, 5.75, 0.175), 16, turn(90, "x"))
    m.box("casing", (0.2, 2.4, 0.0), (0.24, 0.46, 0.2), bevel=0.03)
    m.box("glow red", (0.2, 2.5, 0.105), (0.14, 0.14, 0.01))
    return m


# --- Signs ------------------------------------------------------------------------

def tall_sign(wide=0.95, tall=3.8):
    """Sticks out of a wall that lies at z = 0 and is read from both sides.
    The first material is the picture."""
    m = new(7)
    out = wide / 2 + 0.35
    for s in (-1, 1):
        x = s * 0.135
        corners = [(x, -tall / 2, out + s * wide / 2), (x, -tall / 2, out - s * wide / 2), (x, tall / 2, out - s * wide / 2), (x, tall / 2, out + s * wide / 2)]
        m.picture("sign", corners)
    m.box("sign case", (0, 0, out), (0.25, tall + 0.08, wide + 0.08), bevel=0.03)
    for y in (-0.36, 0.36):
        m.box("iron dark", (0, tall * y, 0.18), (0.06, 0.08, 0.36))
        m.tube("iron dark", [(0, tall * y + 0.5, 0.0), (0, tall * y, 0.42)], 0.018, 5)
    return m


def wide_sign(wide=3.6, tall=0.95):
    """Flat on a wall, its middle at the origin."""
    m = new(8)
    m.picture("sign", [(-wide / 2, -tall / 2, 0.215), (wide / 2, -tall / 2, 0.215), (wide / 2, tall / 2, 0.215), (-wide / 2, tall / 2, 0.215)])
    m.box("sign case", (0, 0, 0.1), (wide + 0.08, tall + 0.08, 0.22), bevel=0.02)
    return m


def screen(wide, tall, legs=False):
    """A large screen on a wall; the first material is what it shows."""
    m = new(9)
    m.picture("screen", [(-wide / 2, -tall / 2, 0.52), (wide / 2, -tall / 2, 0.52), (wide / 2, tall / 2, 0.52), (-wide / 2, tall / 2, 0.52)])
    m.box("sign case", (0, 0, 0.3), (wide + 0.3, tall + 0.3, 0.42), bevel=0.05)
    for x in np.linspace(-wide / 2 + 0.6, wide / 2 - 0.6, max(2, int(wide / 2.5))):
        m.beam("iron dark", (x, -tall / 2 - 0.1, 0.0), (x, -tall / 2 - 0.1, 0.9), 0.09, 0.09)
        for y in (-tall / 3, tall / 3):
            m.box("iron dark", (x, y, 0.05), (0.12, 0.12, 0.3))
    m.box("iron dark", (0, -tall / 2 - 0.14, 0.75), (wide, 0.04, 0.6))
    railing(m, -wide / 2, wide / 2, -tall / 2 - 0.12, 1.05, 0.9, step=0.8)
    return m


# --- Things on the pavement ---------------------------------------------------------

def vending(front="vending"):
    """A machine that sells drinks, looking along +Z. In one closed piece, so
    that it can break."""
    m = new(10)
    m.box("machine black", (0, 0.95, -0.38), (1.0, 1.84, 0.76), bevel=0.035)
    m.picture(front, [(-0.44, 0.62, 0.006), (0.44, 0.62, 0.006), (0.44, 1.78, 0.006), (-0.44, 1.78, 0.006)])
    m.box("gap", (0, 0.32, 0.0), (0.7, 0.24, 0.02), bevel=0.0)
    m.box("glow warm", (0, 1.85, 0.0), (0.92, 0.035, 0.03))
    return m


def bin_and_bags(seed=1):
    rng = np.random.default_rng(seed)
    m = new(seed)
    m.box("machine dark", (0, 0.55, 0), (1.5, 0.95, 0.8), bevel=0.05)
    m.box("machine dark", (0, 1.08, -0.05), (1.56, 0.07, 0.86), turn(rng.uniform(4, 16), "x"), 0.03)
    for x in (-0.6, 0.6):
        m.lathe("rubber", [(0.0, -0.03), (0.08, -0.03), (0.08, 0.03), (0.0, 0.03)], (x, 0.08, 0.3), 12, turn(90, "z"))
    for k in range(int(rng.integers(4, 8))):
        r = rng.uniform(0.2, 0.34)
        x, z = rng.uniform(-1.5, 1.6), rng.uniform(0.45, 1.0)
        shape = [(r * np.sin(t) ** 0.8 * rng.uniform(0.92, 1.08), r * 0.85 * (1 - np.cos(t))) for t in np.linspace(0.02, np.pi * 0.86, 9)]
        m.lathe("bag", [*shape, (r * 0.12, r * 1.75), (r * 0.25, r * 2.0), (0.0, r * 2.0)], (x, 0.0, z), 11, turn(rng.uniform(-14, 14), "z"), crease=70)
    return m


def crate(size=0.6):
    """A plastic crate; closed, to break."""
    m = new(12)
    m.box("crate", (0, size * 0.3, 0), (size, size * 0.6, size * 0.75), bevel=0.02)
    return m


def planter():
    """A block of black stone against cars."""
    m = new(13)
    m.box("black stone", (0, 0.45, 0), (1.9, 0.9, 0.65), bevel=0.05)
    return m


def drum():
    m = new(14)
    m.lathe("panels rust", [(0.0, 0.0), (0.29, 0.0), (0.30, 0.02), (0.29, 0.28), (0.305, 0.30), (0.29, 0.32), (0.29, 0.58), (0.305, 0.60), (0.29, 0.62), (0.29, 0.88), (0.30, 0.90),
                             (0.27, 0.90), (0.26, 0.55), (0.0, 0.55)], sides=24)
    return m


def noodle_stall():
    """A cart with a roof, pots, stools and lanterns; one eats at its +Z side."""
    m = new(15)
    m.box("varnished", (0, 0.52, 0), (2.8, 1.04, 1.1), bevel=0.02)
    m.box("varnished", (0, 1.06, 0.62), (3.0, 0.06, 0.55), bevel=0.02)
    m.box("steel", (0, 1.06, -0.12), (2.7, 0.05, 0.85), bevel=0.02)
    for x in (-1.36, 1.36):
        for z in (-0.5, 0.82):
            m.beam("varnished", (x, 1.0, z), (x, 2.45, z), 0.07, 0.07)
    m.box("panels rust", (0, 2.52, 0.18), (3.3, 0.06, 2.0), turn(5, "x"), 0.02)
    for k in range(6):
        m.box("cloth ochre", (-1.2 + 0.48 * k, 2.16, 0.90), (0.44, 0.44, 0.012))
    for x in (-1.5, -0.5, 0.5, 1.5):
        hex_lamp(m, (x, 2.05, 1.18), 0.16)
    for x, r in ((-0.8, 0.26), (-0.1, 0.22), (0.55, 0.22)):
        m.lathe("steel", [(0.0, 0.0), (r, 0.0), (r, 0.34), (r + 0.02, 0.35), (r - 0.01, 0.35), (r - 0.02, 0.28), (0.0, 0.28)], (x, 1.08, -0.14), 24)
    for k in range(5):
        m.lathe("bowl", [(0.0, 0.0), (0.05, 0.0), (0.10, 0.07), (0.093, 0.07), (0.0, 0.025)], (-1.1 + 0.55 * k, 1.09, 0.66), 16)
    for k in range(9):
        m.lathe("bottle", [(0.0, 0.0), (0.035, 0.0), (0.035, 0.17), (0.014, 0.22), (0.014, 0.27), (0.0, 0.27)], (0.95 + 0.09 * (k % 5), 1.08, -0.42 + 0.10 * (k // 5)), 10)
    for k in range(4):
        x = -1.05 + 0.7 * k
        m.lathe("cloth ochre", [(0.0, 0.52), (0.16, 0.52), (0.17, 0.56), (0.0, 0.59)], (x, 0.0, 1.35), 16)
        m.tube("steel", [(x, 0.03, 1.35), (x, 0.53, 1.35)], 0.025, 8)
        m.lathe("steel", [(0.0, 0.0), (0.18, 0.0), (0.16, 0.03), (0.0, 0.05)], (x, 0.0, 1.35), 16)
    m.box("glow warm", (0, 2.36, -0.2), (2.2, 0.03, 0.06))
    for x in (-1.0, 1.0):
        m.lathe("rubber", [(0.0, -0.05), (0.27, -0.05), (0.28, 0.0), (0.27, 0.05), (0.0, 0.05)], (x * 1.44, 0.28, -0.2), 20, turn(90, "z"))
    return m


def grate(wide=1.6, deep=0.9):
    m = new(16)
    m.box("gap", (0, -0.01, 0), (wide, 0.03, deep))
    for x in np.arange(-wide / 2 + 0.04, wide / 2, 0.08):
        m.box("steel worn", (x, 0.008, 0), (0.025, 0.02, deep))
    for z in (-deep / 2, 0, deep / 2):
        m.box("steel worn", (0, 0.010, z), (wide, 0.022, 0.04))
    return m


def cables(points, sag=0.8, many=4, seed=1):
    """A bundle that hangs from point to point."""
    rng = np.random.default_rng(seed)
    m = new(seed)
    for a, b in zip(points, points[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        for _ in range(many):
            t = np.linspace(0, 1, 13)[:, None]
            low = sag * rng.uniform(0.6, 1.4)
            off = rng.uniform(-0.25, 0.25, 3)
            m.tube("rubber", a + off * (1 - t) + (b + rng.uniform(-0.25, 0.25, 3) - a) * t - [0, 1, 0] * (4 * low * t * (1 - t)), rng.uniform(0.010, 0.022), 5, False)
    return m


# --- Overhead ------------------------------------------------------------------------

def viaduct(long=20.0, high=11.0):
    """One span of a railway along X, its rail at `high`; a pier at -X."""
    m = new(17)
    m.box("concrete", (0, high - 0.9, 0), (long, 1.5, 1.5), bevel=0.08)
    m.box("steel worn", (0, high - 0.08, 0), (long, 0.16, 0.7), bevel=0.02)
    x = -long / 2
    m.box("concrete", (x, high - 2.2, 0), (1.6, 1.5, 4.6), bevel=0.12)
    m.box("concrete", (x, (high - 2.6) / 2, 0), (1.5, high - 2.6, 1.9), bevel=0.15)
    for z in (-0.78, 0.78):
        m.box("glow gold", (0, high - 1.5, z), (long, 0.08, 0.05))
    m.box("gold worn", (x, 1.2, 0), (1.56, 0.12, 1.96), bevel=0.0)
    return m


def train_car(long=17.0, end=0):
    """Hangs astride the rail (y = 0 is the top of it). `end`: -1 or 1 for a
    nose at that side."""
    m = new(18)
    half, low, high = 1.35, 0.35, 3.25
    outline = [(-half, low + 0.25), (-half + 0.2, low), (half - 0.2, low), (half, low + 0.25), (half, 2.5), (half - 0.55, high), (-half + 0.55, high), (-half, 2.5)]
    x0, x1 = -long / 2 + 0.25, long / 2 - 0.25
    ring = lambda x, grow=1.0, drop=0.0: [(x, drop + (y - 1.6) * grow + 1.6, z * grow) for z, y in outline]
    rows = [ring(x0), ring(x1)]
    if end:
        a = x1 if end > 0 else x0
        nose = [ring(a + end * 1.0, 0.93, -0.03), ring(a + end * 2.1, 0.70, -0.18), ring(a + end * 2.6, 0.40, -0.35)]
        rows = rows + nose if end > 0 else nose[::-1] + rows
    for a, b in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            quad = [a[i], a[j], b[j], b[i]]
            normal = np.cross(np.subtract(quad[1], quad[0]), np.subtract(quad[3], quad[0]))
            middle = np.mean(quad, 0) - [np.mean(quad, 0)[0], 1.6, 0]
            m.polygon("train", quad if normal @ middle > 0 else quad[::-1], normal if normal @ middle > 0 else -normal)
    for tip, s in ((rows[0], -1), (rows[-1], 1)):
        m.polygon("window", tip, (s, 0, 0))
    for s in (-1, 1):
        side = new()
        rooms(side, (-long / 2 + 0.8, 1.45, half + 0.012), (1, 0, 0), long - 1.6, 1.0, ((0, 0.05), (6, 0.95)), "train rooms")
        side.box("glow warm" if s > 0 else "glow gold", (0, 0.95, half + 0.01), (long - 0.5, 0.05, 0.03))
        for x in np.linspace(-long / 2 + 0.8, long / 2 - 0.8, 7):
            side.box("train", (x, 1.95, half + 0.015), (0.16, 1.04, 0.04))
        m.put(side, rotation=turn(0 if s > 0 else 180))
        m.box("iron dark", (0, 0.05, s * 0.6), (long * 0.8, 0.9, 0.35), bevel=0.05)
    if end:
        a = (x1 if end > 0 else x0) + end * 2.05
        for z in (-0.75, 0.75):
            m.box("glow white" if end > 0 else "glow red", (a, 0.95, z), (0.5, 0.10, 0.34), bevel=0.02)
    return m


def footbridge(long=25.6):
    """A closed bridge along X, from house to house."""
    m = new(19)
    for s in (-1, 1):
        side = new()
        rooms(side, (-long / 2, 0.5, 1.7), (1, 0, 0), long, 2.7, ((0, 0), (round(long / 3.2), 0.95)), "shop")
        for x in np.linspace(-long / 2, long / 2, 9):
            side.box("panels dark", (x, 1.85, 1.75), (0.18, 3.0, 0.24), bevel=0.02)
        for a, b in zip(np.linspace(-long / 2, long / 2, 9), np.linspace(-long / 2, long / 2, 9)[1:]):
            side.beam("gold", (a, 0.4, 1.86), ((a + b) / 2, 3.3, 1.86), 0.10, 0.10)
            side.beam("gold", ((a + b) / 2, 3.3, 1.86), (b, 0.4, 1.86), 0.10, 0.10)
        side.box("glow gold", (0, 3.52, 1.86), (long, 0.08, 0.06))
        side.box("glow warm", (0, 0.10, 1.86), (long, 0.08, 0.06))
        m.put(side, rotation=turn(0 if s > 0 else 180))
    m.box("panels dark", (0, 0.2, 0), (long, 0.5, 3.6), bevel=0.05)
    m.box("panels dark", (0, 3.45, 0), (long, 0.35, 3.8), bevel=0.05)
    return m


def pool(wide, deep, rim=0.6):
    """The edge of a basin, its water a hand below."""
    m = new(20)
    for x, z, w, d in ((0, deep / 2 + rim / 2, wide + 2 * rim, rim), (0, -deep / 2 - rim / 2, wide + 2 * rim, rim), (wide / 2 + rim / 2, 0, rim, deep), (-wide / 2 - rim / 2, 0, rim, deep)):
        m.box("black stone", (x, 0.25, z), (w, 0.5, d), bevel=0.03)
        m.box("glow warm", (x - np.sign(x) * (rim / 2 + 0.01), 0.40, z - np.sign(z) * (rim / 2 + 0.01)), (w if d == rim else 0.03, 0.03, d if d != rim else 0.03))
    m.polygon("black stone", [(-wide / 2, 0.02, deep / 2), (wide / 2, 0.02, deep / 2), (wide / 2, 0.02, -deep / 2), (-wide / 2, 0.02, -deep / 2)], (0, 1, 0))
    return m
