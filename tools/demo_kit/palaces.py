"""The rich half of a city: fronts of black stone folded into facets, pale
palaces with cut arches, screens of hexagons, fins of brass, a vault of
triangles over a square, and towers that lean.

One idea runs through all of it: the shapes of the Renaissance, cut into flat
planes. Fronts are built like those of `city.py`: on z = 0, along +X around
x = 0, looking along +Z.
"""
import numpy as np

from .city import GROUND, STOREY, new, rooms, strip
from .shapes import turn, unit

UP = np.array([0.0, 1.0, 0.0])


def plane(m, material, corners, out):
    """A flat piece seen from the side `out` points to."""
    corners = np.asarray(corners, float)
    if np.cross(corners[1] - corners[0], corners[2] - corners[0]) @ np.asarray(out, float) < 0:
        corners = corners[::-1]
    m.polygon(material, corners)


def pane(m, points, at, material="rooms"):
    """A flat piece of glass of any outline with rooms behind it. `at`: which
    room each corner looks into."""
    points = np.asarray(points, float)
    normal = sum(np.cross(points[i] - points[0], points[i + 1] - points[0]) for i in range(1, len(points) - 1))
    m.add(material, points, np.tile(normal, (len(points), 1)), [(u, -v) for u, v in at], [(0, i, i + 1) for i in range(1, len(points) - 1)])


def edge(m, points, material="gold", thick=0.06, closed=False):
    points = [np.asarray(p, float) for p in points]
    for a, b in zip(points, points[1:] + (points[:1] if closed else [])):
        m.beam(material, a, b, thick, thick)


def cut_arch(m, wall, x, y, w, h, hole, deep, trim="gold", thick=0.07):
    """Wall with an opening whose upper corners are cut off, as if an arch had
    been made of three planks. `hole`: left, bottom, width, height, cut."""
    a, b, wide, tall, cut = hole
    m.wall(wall, (x, y, 0), (1, 0, 0), w, h, [(a, b, wide, tall)], deep)
    x0, x1, top = x + a, x + a + wide, y + b + tall
    for s, corner in ((1, x0), (-1, x1)):
        tri = [(corner, top, 0), (corner, top - cut, 0), (corner + s * cut, top, 0)]
        plane(m, wall, tri, (0, 0, 1))
        low, high = np.array([corner, top - cut, 0]), np.array([corner + s * cut, top, 0])
        back = np.array([0, 0, -deep])
        plane(m, wall, [low, low + back, high + back, high], (s, -1, 0))
    if trim:
        edge(m, [(x0, y + b, 0.02), (x0, top - cut, 0.02), (x0 + cut, top, 0.02), (x1 - cut, top, 0.02), (x1, top - cut, 0.02), (x1, y + b, 0.02)], trim, thick)


# --- Fronts: each fills `long` meters and `floors` storeys above the shops -------------

def folded(m, long, floors, first, rng, wall="black stone"):
    """Black stone in facets two storeys tall, windows in some of them."""
    n = max(2, round(long / 3.6))
    w, h = long / n, 2 * STOREY
    rows = int(np.ceil(floors / 2))
    for r in range(rows):
        for i in range(n):
            tall = min(h, floors * STOREY - r * h)
            x0, x1, y0, y1 = -long / 2 + i * w, -long / 2 + (i + 1) * w, GROUND + r * h, GROUND + r * h + tall
            lean = 1 if (i + r) % 2 else -1
            tip = np.array([(x0 + x1) / 2 + lean * w * 0.22, y0 + tall * (0.36 if lean > 0 else 0.64), 0.75])
            corners = [np.array(p, float) for p in ((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0))]
            # The two broad facets are glass in turn, never all of them.
            glass = {3 if lean > 0 else 1} | ({2} if rng.random() < 0.45 else set())
            for k in range(4):
                a, b = corners[k], corners[(k + 1) % 4]
                if k not in glass:
                    m.polygon(wall, [a, b, tip])
                    continue
                inset = lambda p: p + (np.mean([a, b, tip], 0) - p) * 0.13
                p, q, t = inset(a), inset(b), inset(tip)
                for u, v, s, e in ((a, b, q, p), (b, tip, t, q), (tip, a, p, t)):
                    m.polygon(wall, [u, v, s, e])
                look = lambda c: (first + (c[0] + long / 2) / 3.0, first + (c[1] - GROUND) / STOREY)
                pane(m, [p, q, t], [look(c) for c in (p, q, t)])
                edge(m, [p, q, t], "bronze", 0.045, closed=True)
            for c in corners[:2] if lean > 0 else corners[2:]:
                edge(m, [c + [0, 0, 0.01], tip + [0, 0, 0.01]], "gold", 0.04)


def palace(m, long, floors, first, rng, wall="ivory stone"):
    """Pale stone: cut arches between pilasters, a cornice every third storey."""
    n = max(2, round(long / 3.0))
    w = long / n
    for f in range(floors):
        y = GROUND + f * STOREY
        last = f % 3 == 2
        for i in range(n):
            x = -long / 2 + i * w
            wide, tall, low = w - 1.30, 2.35 if not last else 1.9, 0.45
            cut_arch(m, wall, x, y, w, STOREY, (0.65, low, wide, tall, 0.42 if not last else wide / 2 - 0.02), 0.34)
            rooms(m, (x + 0.65, y + low, -0.32), (1, 0, 0), wide, tall, ((first + i + 0.18, first + f + 0.1), (first + i + 0.82, first + f + 0.9)))
            m.box("frame dark", (x + w / 2, y + low + tall / 2, -0.29), (0.06, tall, 0.06))
            m.box("frame dark", (x + w / 2, y + low + tall * 0.62, -0.29), (wide, 0.05, 0.06))
            if f % 3 == 0 and rng.random() < 0.6:
                lattice(m, x + 0.55, x + w - 0.55, y + low - 0.05, 0.30, 0.75)
                m.box(wall, (x + w / 2, y + low - 0.10, 0.18), (w - 0.9, 0.12, 0.40))
    for i in range(n + 1):
        x = -long / 2 + i * w
        for f in range(0, floors, 3):
            tall = min(3, floors - f) * STOREY
            y = GROUND + f * STOREY
            m.box(wall, (x, y + tall / 2, 0.10), (0.46, tall, 0.26))
            # Three planes instead of a carved capital.
            for s in (-1, 1):
                plane(m, "gold", [(x, y + tall - 1.0, 0.25), (x + s * 0.23, y + tall - 0.25, 0.24), (x, y + tall - 0.25, 0.42)], (s, 0, 1))
    for f in range(3, floors + 1, 3):
        y = GROUND + f * STOREY
        m.box(wall, (0, y - 0.02, 0.24), (long + 0.5, 0.30, 0.62), bevel=0.03)
        m.box("gold", (0, y - 0.20, 0.42), (long + 0.3, 0.05, 0.16))


def lattice(m, x0, x1, y, z, tall):
    """A parapet of triangles in brass."""
    n = max(2, round((x1 - x0) / (tall * 0.95)))
    xs = np.linspace(x0, x1, n + 1)
    edge(m, [(x0, y + tall, z), (x1, y + tall, z)], "gold", 0.05)
    edge(m, [(x0, y, z), (x1, y, z)], "gold", 0.035)
    for a, b in zip(xs, xs[1:]):
        edge(m, [(a, y, z), ((a + b) / 2, y + tall, z), (b, y, z)], "gold", 0.028)


def fins(m, long, floors, first, rng, wall="black metal"):
    """Glass from floor to floor behind blades of brass."""
    top = GROUND + floors * STOREY
    n = max(3, round(long / 1.5))
    w = long / n
    rooms(m, (-long / 2, GROUND, -0.12), (1, 0, 0), long, floors * STOREY, ((first, first), (first + round(long / 3.0), first + floors)))
    for f in range(floors + 1):
        m.box(wall, (0, GROUND + f * STOREY, -0.05), (long, 0.42 if f % 4 else 0.9, 0.22))
        if f % 4 == 0 and 0 < f < floors:
            strip(m, (-long / 2, GROUND + f * STOREY - 0.52, 0.16), (long / 2, GROUND + f * STOREY - 0.52, 0.16), "glow warm", 0.05)
    for i in range(n + 1):
        x = -long / 2 + i * w
        major = i % 4 == 0
        out = 0.75 if major else 0.32
        m.box("bronze" if not major else wall, (x, (GROUND + top) / 2, out / 2 - 0.05), (0.07 if not major else 0.22, top - GROUND, out))
        if major:
            m.box("gold", (x, (GROUND + top) / 2, out - 0.03), (0.10, top - GROUND, 0.06))
        else:
            # The blades end at different heights, like the pipes of an organ.
            y = top - STOREY * (1 + (i % 4)) * 0.6
            plane(m, "gold", [(x, y - 1.2, 0.29), (x + 0.10, y, 0.29), (x, y + 1.2, 0.29), (x - 0.10, y, 0.29)], (0, 0, 1))


def honeycomb(m, long, floors, first, rng, wall="black metal"):
    """Glass behind a screen of hexagons, some of them closed."""
    top, r = GROUND + floors * STOREY, 1.75
    rooms(m, (-long / 2, GROUND, -0.45), (1, 0, 0), long, floors * STOREY, ((first, first), (first + round(long / 3.0), first + floors)))
    for f in range(floors + 1):
        m.box(wall, (0, GROUND + f * STOREY, -0.40), (long, 0.34, 0.16))
    dx, dy = r * np.sqrt(3), r * 1.5
    columns, rows = int(np.ceil(long / dx)) + 1, int(np.ceil((top - GROUND) / dy)) + 1
    for row in range(rows):
        for c in range(columns):
            middle = np.array([-long / 2 + (c + 0.5 * (row % 2)) * dx, GROUND + row * dy, 0.0])
            ring = [middle + r * np.array([np.sin(a), np.cos(a), 0]) for a in np.radians(np.arange(0, 360, 60))]
            clip = lambda p: np.array([np.clip(p[0], -long / 2, long / 2), np.clip(p[1], GROUND, top), p[2]])
            ring = [clip(p) for p in ring]
            for k in range(3):
                a, b = ring[k], ring[k + 1]
                if np.linalg.norm(b - a) > 0.1:
                    m.beam(wall, a - [0, 0, 0.12], b - [0, 0, 0.12], 0.34, 0.16)
                    m.beam("gold", a + [0, 0, 0.055], b + [0, 0, 0.055], 0.03, 0.17)
            if rng.random() < 0.20 and abs(middle[0]) < long / 2 - r and GROUND + r < middle[1] < top - r:
                # Closed with six planes that rise to a point.
                tip = middle + [0, 0, 0.35 if rng.random() < 0.5 else -0.25]
                for k in range(6):
                    plane(m, "bronze" if k % 2 else wall, [ring[k], tip, ring[(k + 1) % 6]], (0, 0, 1))


STYLES = {"folded": (folded, "black stone"), "palace": (palace, "ivory stone"), "fins": (fins, "black metal"), "honeycomb": (honeycomb, "black metal")}


# --- The street side --------------------------------------------------------------------

def arcade(m, long, first, rng, wall, shops):
    """Shops behind tall cut arches, light in the soffit."""
    n = max(1, round(long / 4.4))
    w = long / n
    for i in range(n):
        x = -long / 2 + i * w
        pier, tall, cut, deep = 0.42, GROUND - 0.75, 1.05, 0.95
        cut_arch(m, wall, x, 0, w, GROUND, (pier, 0.02, w - 2 * pier, tall, cut), deep, "gold", 0.08)
        a, b, back = x + pier, x + w - pier, -deep + 0.02
        if shops[i % len(shops)] == "shutter":
            m.wall("brushed bronze", (a, 0.02, back), (1, 0, 0), b - a, tall)
            for k in range(1, 4):
                edge(m, [(a, tall * k / 4, back + 0.03), ((a + b) / 2, tall * k / 4 + 0.5, back + 0.03), (b, tall * k / 4, back + 0.03)], "bronze", 0.05)
        else:
            rooms(m, (a, 0.35, back), (1, 0, 0), b - a, tall - 0.33, ((first + 3 * i, 0.08), (first + 3 * i + 1, 0.97)), "shop")
            m.box("black metal", ((a + b) / 2, 0.18, back + 0.08), (b - a, 0.36, 0.18))
            door = a + (b - a) * rng.choice([0.0, 0.62])
            for xx in (a, door, door + (b - a) * 0.38, b):
                m.box("bronze", (xx, tall / 2, back + 0.05), (0.06, tall, 0.10))
            m.box("bronze", ((a + b) / 2, tall - cut, back + 0.05), (b - a, 0.06, 0.10))
        m.box("glow warm", ((a + b) / 2, tall - 0.03, -deep * 0.45), (b - a - 2 * cut, 0.03, 0.10))
        # The keystone: a triangle that points down.
        plane(m, "gold", [((a + b) / 2, tall - 0.28, 0.16), ((a + b) / 2 + 0.34, tall + 0.30, 0.08), ((a + b) / 2 - 0.34, tall + 0.30, 0.08)], (0, 0, 1))


def crown(m, wide, deep, y, rng, light=None):
    """A parapet of leaning planes, and a penthouse like a cut stone."""
    m.polygon("concrete dark", [(-wide / 2, y, 0), (wide / 2, y, 0), (wide / 2, y, -deep), (-wide / 2, y, -deep)], (0, 1, 0))
    corners = [np.array(p, float) for p in ((-wide / 2, y, 0), (wide / 2, y, 0), (wide / 2, y, -deep), (-wide / 2, y, -deep))]
    middle = np.mean(corners, 0)
    for a, b in zip(corners, corners[1:] + corners[:1]):
        n = max(2, round(np.linalg.norm(b - a) / 3.0))
        way, out = unit(b - a), unit((a + b) / 2 - middle)
        for k in range(n):
            p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            tip = (p + q) / 2 + out * 0.30 + UP * 1.7
            plane(m, "black metal", [p, q, tip], out)
            plane(m, "black metal", [q, p, tip], -out)
            edge(m, [p, tip, q], "gold", 0.05)
        if light:
            m.beam(light, a + out * 0.10 - UP * 0.12, b + out * 0.10 - UP * 0.12, 0.07, 0.07)
    r, high = min(wide, deep) * rng.uniform(0.22, 0.30), rng.uniform(3.5, 6.0)
    base = [middle + [r * np.cos(a) * 1.3, 0, -r * np.sin(a)] for a in np.radians(np.arange(0, 360, 60) + 15)]
    tips = [middle + (p - middle) * 0.62 + UP * high for p in base]
    skin(m, base, tips, int(rng.integers(0, 50)), "rooms", 3.0, 0.07)
    plane(m, "black metal", tips, UP)
    x = middle + [0, high, 0]
    m.tube("gold", [x, x + UP * rng.uniform(5, 10)], [0.10, 0.02], 6)


def mansion(seed, wide, deep, floors, style, shops=("shop",), light=None):
    """A house in one of the `STYLES`. `light` runs along its crown."""
    rng = np.random.default_rng(seed)
    m = new(seed)
    make, wall = STYLES[style]
    top, first = GROUND + floors * STOREY, int(rng.integers(0, 40)) * 7
    for yaw, long, at in ((0, wide, (0, 0, 0)), (90, deep, (wide / 2, 0, -deep / 2)), (-90, deep, (-wide / 2, 0, -deep / 2)), (180, wide, (0, 0, -deep))):
        side = new(seed + yaw % 360)
        if yaw == 0:
            arcade(side, long, first, rng, wall, shops)
        else:
            side.wall(wall, (-long / 2, 0, 0), (1, 0, 0), long, GROUND)
        make(side, long, floors, first + yaw % 7 * 20, rng, wall)
        side.box("black metal", (0, GROUND - 0.02, 0.16), (long + 0.4, 0.30, 0.50), bevel=0.03)
        side.box("gold", (0, GROUND - 0.20, 0.36), (long + 0.4, 0.05, 0.12))
        m.put(side, at, turn(yaw))
    crown(m, wide, deep, top, rng, light)
    return m


# --- Towers seen from afar --------------------------------------------------------------

def skin(m, lower, upper, room, material="far rooms", bay=4.0, thick=0.5, trim="gold", floor=3.4):
    """Glass between two outlines of the same number of corners, brass along
    the edges and slantwise across each side."""
    n = len(lower)
    middle = (np.mean(lower, 0) + np.mean(upper, 0)) / 2
    for k in range(n):
        a, b, c, d = lower[k], lower[(k + 1) % n], upper[(k + 1) % n], upper[k]
        across, high = max(1, round(np.linalg.norm(b - a) / bay)), max(1, round(np.linalg.norm(d - a) / floor))
        narrow = np.linalg.norm(c - d) / max(np.linalg.norm(b - a), 1e-6)
        u0, u1 = room + across * (1 - narrow) / 2, room + across * (1 + narrow) / 2
        quad, look = [a, b, c, d], [(room, room), (room + across, room), (u1, room + high), (u0, room + high)]
        if np.cross(b - a, d - a) @ ((a + b + c + d) / 4 - middle) < 0:
            quad, look = quad[::-1], look[::-1]
        pane(m, quad, look, material)
        out = unit((a + b + c + d) / 4 - middle) * thick * 0.2
        m.beam(trim, a + out, d + out, thick, thick)
        m.beam("bronze" if trim == "gold" else trim, (a if k % 2 else b) + out, (c if k % 2 else d) + out, thick * 0.6, thick * 0.6)
        m.beam("black metal", a + out, b + out, thick * 1.6, thick * 1.6)


def outline(r, sides, spin=0.0, squeeze=1.0, at=(0, 0, 0)):
    a = np.radians(spin) + np.arange(sides) * 2 * np.pi / sides
    return np.column_stack([r * np.cos(a), np.zeros(sides), -r * squeeze * np.sin(a)]) + np.asarray(at, float)


def spire(seed, wide, tall, glow="glow warm", sides=6):
    """A tower with a cut plan that tapers and turns in steps."""
    rng = np.random.default_rng(seed)
    m = new(seed)
    r, y, spin = wide / 2 * 1.08, 0.0, 0.0
    steps = 5
    squeeze = rng.uniform(0.75, 1.0)
    for k in range(steps):
        h = tall / steps * (1.25 - 0.12 * k)
        r1 = r * rng.uniform(0.80, 0.97)
        lower, upper = outline(r, sides, spin, squeeze, (0, y, 0)), outline(r1, sides, spin + (30 if k == steps - 2 else 0) / 2, squeeze, (0, y + h, 0))
        skin(m, lower, upper, int(rng.integers(0, 60)), thick=0.7)
        if k in (1, steps - 1):
            for a, b in zip(upper, np.roll(upper, -1, 0)):
                m.beam(glow, a * [1.02, 1, 1.02], b * [1.02, 1, 1.02], 0.5, 0.5)
        y, r, spin = y + h, r1 * 0.94, spin + (15 if k == steps - 2 else 0)
        plane(m, "black metal", outline(r1 * 1.0, sides, spin, squeeze, (0, y, 0)), UP)
    # The point: planes that do not quite meet.
    for k in range(sides):
        a, b = outline(r, sides, spin, squeeze, (0, y, 0))[[k, (k + 1) % sides]]
        tip = np.array([0, y + tall * (0.16 + 0.05 * (k % 3)), 0]) + (a + b) / 2 * [0.25, 0, 0.25]
        out = (a + b) / 2 * [1, 0, 1]
        plane(m, "bronze", [a, b, tip], out)
        plane(m, "bronze", [b, a, tip], -out)
        m.beam("gold", a, tip, 0.35, 0.35)
    m.lathe("glow red", [(0.0, -0.6), (0.6, 0.0), (0.0, 0.7)], (0, y + tall * 0.27, 0), 8)
    return m


def gate(tall=230.0, wide=150.0):
    """The seat of the company at the end of the avenue: two towers that lean
    against each other, and the light between them."""
    m = new(3)
    steps = 9
    at = lambda s, t: np.array([s * (wide / 2 * (1 - t) ** 1.15 + 9.0), tall * t, 0.0])
    size = lambda t: (26.0 - 14.0 * t, 34.0 - 16.0 * t)
    plan = lambda s, t: at(s, t) + np.array([(x * size(t)[0], 0, z * size(t)[1]) for x, z in ((-0.5, 0.9), (0.5, 0.9), (1.0, 0.0), (0.5, -0.9), (-0.5, -0.9), (-1.0, 0.0))]) * [0.75, 1, 0.75]
    for s in (-1, 1):
        for k in range(steps):
            t0, t1 = k / steps, (k + 1) / steps
            skin(m, plan(s, t0), plan(s, t1), 9 * k + (30 if s > 0 else 0), bay=6.0, thick=1.2, floor=4.0)
        plane(m, "black metal", plan(s, 1.0), UP)
        # A line of light runs up the side that looks at the other tower.
        for k in range(steps):
            a, b = (at(s, t) - [s * size(t)[0] * 0.78, 0, -4.0] for t in (k / steps, (k + 1) / steps))
            m.beam("glow gold", a, b, 0.9, 0.9)
    # What both hold: a cut stone of light.
    middle, r = np.array([0, tall * 1.02, 0]), 13.0
    ring = outline(r, 6, 30, 1.0, middle)
    for end in (middle - UP * 30, middle + UP * 17):
        for a, b in zip(ring, np.roll(ring, -1, 0)):
            plane(m, "crystal", [a, b, end], (a + b + end) / 3 - middle)
            m.beam("gold", a, end, 0.6, 0.6)
    edge(m, list(ring), "gold", 0.8, closed=True)
    # Bridges tie the towers together.
    for t in (0.30, 0.52, 0.70):
        a, b = at(-1, t), at(1, t)
        m.beam("black metal", a, b, 5.0, 2.6)
        for z in (-2.6, 2.6):
            m.beam("glow warm", a + [0, 0, z], b + [0, 0, z], 0.3, 0.3)
    return m


# --- Over the square ----------------------------------------------------------------------

def vault(wide, deep, low, high, across=6, down=7, legs=4, seed=7):
    """A roof of triangles in brass over a square, open to the rain. Its -X
    side lies on a house, the +X side stands on `legs` that branch."""
    rng = np.random.default_rng(seed)
    m = new(seed)
    nodes = {}
    for i in range(across + 1):
        for j in range(down + 1):
            u, v = i / across, (j + 0.5 * (i % 2)) / (down + 0.5)
            rise = np.sin(np.pi * (0.16 + 0.78 * u)) * (0.72 + 0.28 * np.sin(np.pi * v))
            y = low + (high - low) * rise + (0.0 if i in (0, across) else rng.uniform(-0.9, 0.9))
            nodes[i, j] = np.array([(u - 0.5) * wide, y, (v - 0.5) * deep])
    lines, faces = set(), []
    for i in range(across):
        for j in range(down + 1):
            # Rows are shifted by half: every node has two neighbours in the next.
            step = 0 if i % 2 == 0 else 1
            for a, b, c in (((i, j), (i, j + 1), (i + 1, j + step)), ((i + 1, j), (i + 1, j + 1), (i, j + 1 - step))):
                if all(p in nodes for p in (a, b, c)):
                    faces.append((a, b, c))
                    lines |= {tuple(sorted(p)) for p in ((a, b), (b, c), (c, a))}
    for a, b in sorted(lines):
        main = a[0] != b[0]
        m.beam("gold", nodes[a], nodes[b], 0.16 if main else 0.12, 0.30 if main else 0.20)
    for face in faces:
        dice = rng.random()
        if dice > 0.42:
            continue
        corners = np.array([nodes[p] for p in face])
        corners = corners + (corners.mean(0) - corners) * 0.10
        material = "black metal" if dice < 0.27 else "panel of light"
        plane(m, material, corners, -UP)
        plane(m, "black metal", corners + UP * 0.08, UP)
    for p in nodes.values():
        m.lathe("bronze", [(0.0, -0.24), (0.22, 0.0), (0.0, 0.24)], p, 6)
    # The legs: a trunk of three planes, branches to the nearest nodes.
    x = wide / 2
    for k in range(legs):
        z = (k + 0.5) / legs * deep - deep / 2
        foot, fork = np.array([x, 0.0, z]), np.array([x - 0.4, low * 0.52, z])
        for s in range(3):
            a0, a1 = np.radians(120 * s + 30), np.radians(120 * s + 150)
            ring = lambda c, r, a: c + [r * np.cos(a), 0, r * np.sin(a)]
            quad = [ring(foot, 0.42, a1), ring(foot, 0.42, a0), ring(fork, 0.24, a0), ring(fork, 0.24, a1)]
            plane(m, "black stone", quad, np.mean(quad, 0) - (foot + fork) / 2)
            edge(m, [ring(foot, 0.43, a0), ring(fork, 0.25, a0)], "gold", 0.05)
        near = sorted((p for (i, _), p in nodes.items() if i >= across - 1), key=lambda p: np.linalg.norm((p - fork) * [1.3, 0.2, 1]))[:4]
        for p in near:
            m.beam("gold", fork, p, 0.15, 0.24)
    return m


def hex_lamp(m, at, r=0.19, glow="glow lantern"):
    """A lantern of six panes in a cage of brass."""
    at = np.asarray(at, float)
    wide, up, down = outline(r, 6, 0, 1.0, at), outline(r * 0.55, 6, 0, 1.0, at + UP * r * 1.25), outline(r * 0.40, 6, 0, 1.0, at - UP * r * 1.5)
    for a, b in ((down, wide), (wide, up)):
        for k in range(6):
            j = (k + 1) % 6
            plane(m, glow, [a[k], a[j], b[j], b[k]], (a[k] + a[j] + b[j] + b[k]) / 4 - at)
            edge(m, [a[k] * 1.0, b[k]], "gold", 0.012)
    edge(m, list(wide), "gold", 0.016, closed=True)
    m.lathe("bronze", [(0.0, -0.03), (r * 0.62, -0.03), (r * 0.30, 0.06), (0.0, 0.07)], at + UP * r * 1.28, 6)
    m.tube("bronze", [at + UP * r * 1.5, at + UP * r * 2.3], 0.008, 4)
