"""Buildings of a crowded city: blocks of flats, offices, workshops, towers.

A front is put together from bays, one window wide and one storey tall. A
front stands on z = 0, runs along +X around x = 0 and looks along +Z. Behind a
window lies the material "rooms": its texture coordinates count bays, so that
every window has a room of its own (`rooms.soxshader`).
"""
import numpy as np

from .shapes import Mesh, turn

SIZES = {"concrete": 3.2, "concrete dark": 3.2, "panels": 2.4, "panels red": 2.4, "panels blue": 2.4, "panels dark": 2.4, "tiles": 1.2, "tiles green": 1.2,
         "pavers": 2.4, "asphalt": 3.0, "shutter": 2.0, "canvas": 0.8, "carbon": 0.05}
STOREY = 3.2
GROUND = 4.6


class Plain(Mesh):
    """Edges too fine to be seen from the street are left sharp: a house has
    thousands of boxes."""

    def box(self, material, at, size, rotation=None, bevel=0.0, grain=None):
        super().box(material, at, size, rotation, bevel if bevel >= 0.02 else 0.0, grain)

    def beam(self, material, a, b, wide, tall, roll=0.0, bevel=0.0):
        super().beam(material, a, b, wide, tall, roll, bevel)


def new(seed=1):
    return Plain(SIZES, seed)


def rooms(m, corner, right, wide, tall, at, material="rooms"):
    """A pane that shows rooms. `at`: the bays of its lower left and upper
    right corner."""
    corner, right = np.asarray(corner, float), np.asarray(right, float)
    up = np.array([0, 1.0, 0])
    points = [corner, corner + right * wide, corner + right * wide + up * tall, corner + up * tall]
    (u0, v0), (u1, v1) = at
    m.add(material, points, np.tile(np.cross(right, up), (4, 1)), [(u0, -v0), (u1, -v0), (u1, -v1), (u0, -v1)], [(0, 1, 2), (0, 2, 3)])


# --- Things that hang on a wall ----------------------------------------------------

def cooler(m, x, y, z=0.0, size=0.8):
    """An air conditioner on two brackets, its fan behind a grille."""
    w, h, d = size, size * 0.68, size * 0.36
    at = np.array([x, y, z + d / 2 + 0.05])
    m.box("casing", at, (w, h, d), bevel=0.02)
    fan = at + [-w * 0.16, 0, d / 2]
    m.lathe("gap", [(h * 0.40, 0.004), (0.0, 0.004)], fan, 14, turn(90, "x"))
    for k in range(3):
        m.box("casing", fan + [0, 0, 0.012], (h * 0.80, 0.014, 0.008), turn(60 * k, "z"), 0.002)
    for s in (-1, 1):
        m.box("iron dark", (x + s * w * 0.35, y - h / 2 - 0.02, z + d / 2), (0.03, 0.03, d + 0.1), bevel=0.004)
    m.tube("rubber", [(x + w * 0.42, y - h * 0.3, z + 0.12), (x + w * 0.52, y - h * 0.5, z + 0.05), (x + w * 0.52, y - h * 1.6, z + 0.03)], 0.018, 5)


def railing(m, x0, x1, y, z, tall=1.0, material="iron dark", step=0.14):
    m.beam(material, (x0, y + tall, z), (x1, y + tall, z), 0.05, 0.04, bevel=0.006)
    m.beam(material, (x0, y + 0.08, z), (x1, y + 0.08, z), 0.03, 0.03, bevel=0.004)
    for x in np.arange(x0 + step / 2, x1, step):
        m.box(material, (x, y + tall / 2, z), (0.014, tall - 0.06, 0.014), bevel=0.002)


def washing(m, x0, x1, y, z, rng):
    m.tube("iron dark", [(x0, y, z), (x1, y, z)], 0.012, 5)
    x = x0 + 0.1
    while x < x1 - 0.35:
        w, h = rng.uniform(0.28, 0.55), rng.uniform(0.45, 0.9)
        m.box(str(rng.choice(["cloth pale", "cloth red", "cloth blue"])), (x + w / 2, y - h / 2, z), (w, h, 0.012), turn(rng.uniform(-6, 6), "x"), 0.004)
        x += w + rng.uniform(0.04, 0.3)


def dish(m, x, y, z, yaw=20):
    r = turn(yaw) @ turn(60, "x")
    m.lathe("casing", [(0.0, 0.0), (0.18, 0.03), (0.32, 0.10), (0.33, 0.105), (0.18, 0.045), (0.0, 0.015)], (x, y, z + 0.32), 16, r, crease=60)
    m.tube("iron dark", [(x, y - 0.1, z), (x, y - 0.1, z + 0.28), (x, y, z + 0.32)], 0.018, 6)


def pipe(m, x, y0, y1, z=0.14, r=0.07, material="pipe"):
    m.tube(material, [(x, y0, z), (x, y1, z)], r, 9, False)
    for y in np.arange(y0 + 1.6, y1, 3.2):
        m.lathe("iron dark", [(r, -0.05), (r + 0.025, -0.04), (r + 0.025, 0.04), (r, 0.05)], (x, y, z), 9)
        m.box("iron dark", (x, y, z / 2), (0.05, 0.05, z), bevel=0.004)


def strip(m, a, b, glow, thick=0.06):
    """A tube of light in its holder."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m.beam("iron dark", a - [0, 0, thick], b - [0, 0, thick], thick * 1.8, thick * 1.8, bevel=0.004)
    m.beam(glow, a, b, thick, thick, bevel=thick * 0.3)


# --- Bays: (mesh, x, y, width, room number, dice) -----------------------------------

def window(m, x, y, w, h, room, low=0.9, tall=1.55, side=0.55, deep=0.16, wall="concrete", bars=1):
    """Wall with a window in it."""
    m.wall(wall, (x, y, 0), (1, 0, 0), w, h, [(side, low, w - 2 * side, tall)], deep)
    a, b, wide = x + side, y + low, w - 2 * side
    rooms(m, (a, b, -deep), (1, 0, 0), wide, tall, ((room[0] + side / w, room[1] + low / h), (room[0] + 1 - side / w, room[1] + (low + tall) / h)))
    for yy in (b, b + tall):
        m.box("frame dark", (a + wide / 2, yy, -deep + 0.03), (wide, 0.06, 0.07), bevel=0.006)
    for k in range(bars + 2):
        m.box("frame dark", (a + wide * k / (bars + 1), b + tall / 2, -deep + 0.03), (0.05, tall, 0.07), bevel=0.006)


def flat(m, x, y, w, room, rng, wall):
    """A flat with a window, and what people have put outside."""
    window(m, x, y, w, STOREY, room, side=rng.choice([0.45, 0.6]), wall=wall)
    m.box("concrete dark", (x + w / 2, y + 0.86, 0.05), (w - 0.8, 0.08, 0.24), bevel=0.01)
    dice = rng.random()
    if dice < 0.42:
        cooler(m, x + w / 2 + rng.uniform(-0.5, 0.5), y + 0.42)
    elif dice < 0.58:
        # A cage around the window, as wide as a shelf.
        x0, x1 = x + 0.4, x + w - 0.4
        for yy in (y + 0.86, y + 1.7, y + 2.55):
            for a, b in (((x0, yy, 0), (x0, yy, 0.5)), ((x1, yy, 0), (x1, yy, 0.5)), ((x0, yy, 0.5), (x1, yy, 0.5))):
                m.beam("iron dark", a, b, 0.025, 0.025, bevel=0.003)
        for xx in np.linspace(x0, x1, 10):
            m.box("iron dark", (xx, y + 1.7, 0.5), (0.014, 1.7, 0.014), bevel=0.002)
    elif dice < 0.66:
        dish(m, x + 0.35, y + 1.9, 0.0, rng.uniform(-40, 40))
    if rng.random() < 0.16:
        m.box(str(rng.choice(["cloth red", "cloth blue", "casing"])), (x + w / 2, y + 2.72, 0.34), (w - 0.8, 0.03, 0.75), turn(24, "x"), 0.006)


def balcony(m, x, y, w, room, rng, wall):
    """A recess with a door to it, a parapet and what does not fit indoors."""
    deep = 1.15
    m.wall(wall, (x, y, 0), (1, 0, 0), w, STOREY, [(0.14, 0.12, w - 0.28, STOREY - 0.34)], deep, "concrete dark")
    rooms(m, (x + 0.14, y + 0.12, -deep), (1, 0, 0), w - 0.28, STOREY - 0.34, ((room[0] + 0.05, room[1] + 0.04), (room[0] + 0.95, room[1] + 0.93)))
    for xx in np.linspace(x + 0.16, x + w - 0.16, 4):
        m.box("frame dark", (xx, y + STOREY / 2, -deep + 0.03), (0.06, STOREY - 0.3, 0.07), bevel=0.006)
    if rng.random() < 0.5:
        m.box("concrete dark", (x + w / 2, y + 0.55, 0.02), (w - 0.2, 0.95, 0.10), bevel=0.012)
    else:
        railing(m, x + 0.14, x + w - 0.14, y + 0.1, 0.0)
    dice = rng.random()
    if dice < 0.40:
        washing(m, x + 0.25, x + w - 0.25, y + 2.45, -0.18, rng)
    elif dice < 0.62:
        cooler(m, x + 0.7, y + 0.55, -deep + 0.05)
    elif dice < 0.72:
        strip(m, (x + 0.2, y + STOREY - 0.28, -0.05), (x + w - 0.2, y + STOREY - 0.28, -0.05), str(rng.choice(["glow pink", "glow cyan", "glow warm"])), 0.035)


def office(m, x, y, w, room, rng, wall):
    """Glass from floor to ceiling behind thin posts."""
    rooms(m, (x, y + 0.45, -0.10), (1, 0, 0), w, STOREY - 0.45, ((room[0], room[1] + 0.14), (room[0] + 1, room[1] + 1)))
    m.box(wall, (x + w / 2, y + 0.22, -0.04), (w, 0.46, 0.20), bevel=0.012)
    for k in (0, 0.5):
        m.box("frame dark", (x + w * k, y + STOREY / 2, 0.02), (0.07, STOREY, 0.26), bevel=0.01)


def workshop(m, x, y, w, room, rng, wall):
    """Sheet metal with a low band of windows, ducts and boxes on it."""
    window(m, x, y, w, STOREY, room, 1.25, 0.95, 0.18, 0.10, wall, 3)
    m.box("frame dark", (x, y + STOREY / 2, 0.06), (0.16, STOREY, 0.20), bevel=0.02)
    m.box("frame dark", (x + w / 2, y + 0.06, 0.05), (w, 0.14, 0.16), bevel=0.02)
    dice = rng.random()
    if dice < 0.28:
        m.box("casing", (x + w / 2, y + 0.65, 0.24), (w * 0.7, 0.75, 0.48), bevel=0.03)
        for k in range(7):
            m.box("gap", (x + w / 2, y + 0.40 + 0.08 * k, 0.485), (w * 0.6, 0.03, 0.02), bevel=0.002)
    elif dice < 0.40:
        m.tube("pipe", [(x + 0.3, y + 2.6, 0.22), (x + w - 0.3, y + 2.6, 0.22)], 0.15, 12)


KINDS = {"flats": (flat, "tiles", 3.0), "green flats": (flat, "tiles green", 3.0), "balconies": (balcony, "concrete", 3.6), "offices": (office, "panels dark", 3.0),
         "workshops": (workshop, "panels", 3.4), "red workshops": (workshop, "panels red", 3.4), "blue workshops": (workshop, "panels blue", 3.4)}


def plain(m, x, y, w, room, rng, wall):
    window(m, x, y, w, STOREY, room, side=w * 0.3, wall=wall)


# --- The street side ---------------------------------------------------------------

def shop(m, x, w, room, rng, wall, kind):
    """One unit of the ground floor between two piers."""
    pier, high = 0.28, GROUND - 1.15
    for xx in (x + pier / 2, x + w - pier / 2):
        m.box(wall, (xx, GROUND / 2, -0.10), (pier, GROUND, 0.45), bevel=0.02)
    m.box("frame dark", (x + w / 2, GROUND - 0.55, 0.02), (w, 1.1, 0.30), bevel=0.02)
    a, b = x + pier, x + w - pier
    if kind == "shutter":
        m.wall("shutter", (a, 0.02, -0.12), (1, 0, 0), b - a, high - 0.02)
        m.box("casing", ((a + b) / 2, high - 0.1, 0.0), (b - a, 0.3, 0.3), bevel=0.03)
        return
    back = -0.35
    rooms(m, (a, 0.35, back), (1, 0, 0), b - a, high - 0.35, ((room, 0.08), (room + 1, 0.97)), "shop")
    m.box("frame dark", ((a + b) / 2, 0.18, back + 0.06), (b - a, 0.36, 0.16), bevel=0.01)
    door = a + (b - a) * rng.choice([0.0, 0.62])
    for xx in (a, door, door + (b - a) * 0.38, b):
        m.box("frame dark", (xx, high / 2, back + 0.05), (0.07, high, 0.10), bevel=0.01)
    m.polygon("concrete dark", [(a, high, 0), (a, high, back), (b, high, back), (b, high, 0)], (0, -1, 0))
    if kind == "noodles":
        # A short curtain in strips, and two lanterns.
        for k in range(5):
            u = a + (b - a) * (k + 0.5) / 5
            m.box("cloth red", (u, high - 0.42, 0.18), ((b - a) / 5 - 0.03, 0.72, 0.015), turn(rng.uniform(-5, 5), "x"), 0.004)
        m.tube("iron dark", [(a, high - 0.06, 0.18), (b, high - 0.06, 0.18)], 0.02, 6)
        for u in (a + 0.1, b - 0.1):
            lantern(m, (u, high - 0.55, 0.55))
    elif kind == "awning":
        m.box(str(rng.choice(["cloth red", "cloth blue", "casing"])), ((a + b) / 2, high + 0.05, 0.62), (b - a + 0.2, 0.04, 1.3), turn(16, "x"), 0.008)
        for u in (a, b):
            m.beam("iron dark", (u, high + 0.2, 0.05), (u, high - 0.12, 1.2), 0.03, 0.03, bevel=0.004)
    strip(m, (a, high + 0.03, 0.10), (b, high + 0.03, 0.10), str(rng.choice(["glow pink", "glow cyan", "glow warm", "glow violet"])), 0.05)


def lantern(m, at, r=0.19):
    at = np.asarray(at, float)
    turns = [(r * (0.55 + 0.45 * np.sin(np.pi * t)) * (1 + 0.035 * (k % 2)), (t - 0.5) * r * 2.5) for k, t in enumerate(np.linspace(0, 1, 15))]
    m.lathe("glow lantern", turns, at, 14, crease=80)
    for y in (-1, 1):
        m.lathe("iron dark", [(0.0, -0.03), (r * 0.6, -0.03), (r * 0.6, 0.03), (0.0, 0.03)], at + [0, y * r * 1.28, 0], 12)
    m.tube("iron dark", [at + [0, r * 1.3, 0], at + [0, r * 2.2, 0]], 0.008, 4)


def roof(m, wide, deep, y, rng, busy=1.0):
    """A parapet, tanks, ducts, masts with a red lamp."""
    for a, b in (((-wide / 2, 0), (wide / 2, 0)), ((-wide / 2, -deep), (wide / 2, -deep)), ((-wide / 2, 0), (-wide / 2, -deep)), ((wide / 2, 0), (wide / 2, -deep))):
        m.beam("concrete dark", (a[0], y + 0.45, a[1]), (b[0], y + 0.45, b[1]), 0.3, 0.9, bevel=0.03)
    m.polygon("concrete dark", [(-wide / 2, y, 0), (wide / 2, y, 0), (wide / 2, y, -deep), (-wide / 2, y, -deep)], (0, 1, 0))
    for _ in range(int(3 * busy) + 1):
        x, z = rng.uniform(-0.36, 0.36) * wide, -deep * rng.uniform(0.18, 0.82)
        dice = rng.random()
        if dice < 0.35:
            r = rng.uniform(0.9, 1.5)
            m.lathe("pipe", [(0.0, 0.0), (r, 0.0), (r, r * 1.7), (r * 0.6, r * 2.1), (0.0, r * 2.2)], (x, y + 0.8, z), 20)
            for k in range(4):
                a = np.pi * (k + 0.5) / 2
                m.box("iron dark", (x + r * 0.8 * np.cos(a), y + 0.4, z + r * 0.8 * np.sin(a)), (0.12, 0.8, 0.12), bevel=0.01)
        elif dice < 0.75:
            s = rng.uniform(1.4, 2.6)
            m.box("casing", (x, y + s * 0.4, z), (s * 1.4, s * 0.8, s), bevel=0.05)
            m.lathe("gap", [(s * 0.38, 0.02), (0.0, 0.02)], (x, y + s * 0.8, z), 18)
            m.tube("pipe", [(x + s * 0.7, y + s * 0.4, z), (x + s * 1.3, y + s * 0.4, z), (x + s * 1.3, y, z)], 0.22, 10)
        else:
            m.box("concrete", (x, y + 1.4, z), (3.0, 2.8, 2.6), bevel=0.04)
    tall = rng.uniform(5, 9)
    x, z = rng.uniform(-0.3, 0.3) * wide, -deep * 0.5
    m.tube("iron dark", [(x, y, z), (x, y + tall, z)], [0.09, 0.03], 7)
    for k in range(4):
        m.beam("iron dark", (x - 0.7 + 0.1 * k, y + tall * (0.5 + 0.11 * k), z), (x + 0.7 - 0.1 * k, y + tall * (0.5 + 0.11 * k), z), 0.04, 0.04, bevel=0.004)
    m.lathe("glow red", [(0.0, -0.12), (0.12, 0.0), (0.0, 0.14)], (x, y + tall + 0.1, z), 10)


def building(seed, wide, deep, floors, kind="flats", shops=("shop",), sides=True, edge=None):
    """A house of `floors` storeys over its shops. `edge`: the light that runs
    up its corners."""
    rng = np.random.default_rng(seed)
    m = new(seed)
    make, wall, bay = KINDS[kind]
    top = GROUND + floors * STOREY
    first = int(rng.integers(0, 40)) * 7

    def front(target, long, maker, stairs, base):
        n = max(1, round(long / bay))
        w = long / n
        for f in range(floors):
            for i in range(n):
                if i == stairs:
                    window(target, -long / 2 + i * w, GROUND + f * STOREY, w, STOREY, (base + i, first + f), 0.3, 2.4, w * 0.36, wall=wall)
                else:
                    maker(target, -long / 2 + i * w, GROUND + f * STOREY, w, (base + i, first + f), rng, wall)

    face = new(seed)
    front(face, wide, make, int(rng.integers(0, 3)) if make is not office else -1, first)
    n = max(1, round(wide / 4.4))
    for i in range(n):
        shop(face, -wide / 2 + i * wide / n, wide / n, first + i * 3, rng, wall if wall != "tiles" else "concrete dark", shops[i % len(shops)])
    face.box("concrete dark", (0, GROUND, 0.12), (wide, 0.28, 0.55), bevel=0.03)
    for f in range(4, floors, 5):
        face.box("concrete dark", (0, GROUND + f * STOREY, 0.08), (wide + 0.1, 0.22, 0.36), bevel=0.03)
    if make is not office:
        for x in (-wide / 2 + 0.16, wide / 2 - 0.2):
            pipe(face, x, 0.3, top, 0.16)
        for x in rng.uniform(-wide / 2 + 1, wide / 2 - 1, 2):
            pipe(face, x, GROUND + 0.3, top - rng.uniform(0, 8), 0.10, 0.035, "iron dark")
    m.put(face)
    for s in (-1, 1):
        side = new(seed + 5 + s)
        side.wall(wall, (-deep / 2, 0, 0), (1, 0, 0), deep, GROUND)
        front(side, deep, make if sides else plain, -1, first + 50 + 20 * s)
        m.put(side, (s * wide / 2, 0, -deep / 2), turn(90 * s))
    back = new(seed + 9)
    back.wall(wall, (-wide / 2, 0, 0), (1, 0, 0), wide, GROUND)
    front(back, wide, plain, -1, first + 90)
    m.put(back, (0, 0, -deep), turn(180))
    roof(m, wide, deep, top, rng)
    if edge:
        for x in (-wide / 2, wide / 2):
            strip(m, (x, GROUND + 1, 0.12), (x, top + 0.6, 0.12), edge, 0.09)
        strip(m, (-wide / 2, top + 0.92, 0.12), (wide / 2, top + 0.92, 0.12), edge, 0.09)
    return m


# --- Towers seen from afar --------------------------------------------------------

def slab(m, x, y, z, wide, deep, tall, room, wall="panels dark", bay=(4.0, 3.4)):
    """A box whose four sides are rooms behind glass, with ribs."""
    for yaw, long, out in ((0, wide, deep), (180, wide, deep), (90, deep, wide), (270, deep, wide)):
        side = new()
        nx, ny = max(1, round(long / bay[0])), max(1, round(tall / bay[1]))
        rooms(side, (-long / 2, 0, 0), (1, 0, 0), long, tall, ((room, room), (room + nx, room + ny)), "far rooms")
        for i in range(0, nx + 1, 3):
            side.box(wall, (-long / 2 + long * i / nx, tall / 2, 0.15), (0.7, tall, 0.8), bevel=0.05)
        for k in range(0, ny + 1, 8):
            side.box(wall, (0, tall * k / ny, 0.1), (long, 0.9, 0.7), bevel=0.05)
        m.put(side, np.array([x, y, z]) + turn(yaw) @ [0, 0, out / 2], turn(yaw))


def tower(seed, wide, tall, glow="glow cyan"):
    """A skyscraper in steps, a crown of light on top. Its middle is at the
    origin."""
    rng = np.random.default_rng(seed)
    m = new(seed)
    y, w, d = 0.0, wide, wide * rng.uniform(0.7, 1.0)
    steps = int(rng.integers(2, 5))
    x = z = 0.0
    for k in range(steps):
        h = tall * (0.5 if k == 0 else 0.5 / (steps - 1)) * rng.uniform(0.9, 1.1)
        slab(m, x, y, z, w, d, h, int(rng.integers(0, 60)))
        y += h
        m.box("panels dark", (x, y + 0.4, z), (w + 0.6, 1.4, d + 0.6), bevel=0.1)
        if k % 2 == 0 or k == steps - 1:
            for s in (-1, 1):
                m.box(glow, (x, y - 0.6, z + s * (d / 2 + 0.36)), (w + 0.8, 0.35, 0.25), bevel=0.05)
                m.box(glow, (x + s * (w / 2 + 0.36), y - 0.6, z), (0.25, 0.35, d + 0.8), bevel=0.05)
        w, d = w * rng.uniform(0.6, 0.85), d * rng.uniform(0.6, 0.85)
        x, z = x + rng.uniform(-1, 1) * wide * 0.06, z + rng.uniform(-1, 1) * wide * 0.06
    corner = int(rng.integers(0, 2)) * 2 - 1
    m.box(glow, (corner * (wide / 2 + 0.3), tall * 0.24, wide * 0.36), (0.3, tall * 0.42, 0.3), bevel=0.05)
    m.tube("iron dark", [(x, y, z), (x, y + tall * 0.16, z)], [0.6, 0.12], 8)
    m.lathe("glow red", [(0.0, -0.6), (0.6, 0.0), (0.0, 0.7)], (x, y + tall * 0.16 + 0.4, z), 10)
    return m


def arcology(wide=150.0, tall=210.0):
    """The company's seat at the end of the avenue: a stepped pyramid split
    down the middle by light."""
    m = new(3)
    n = 13
    for k in range(n):
        t = k / n
        w = wide * (1 - t) ** 1.05 + 12
        h = tall / n
        y = tall * t
        for s in (-1, 1):
            half = w / 2 - 5
            slab(m, s * (half / 2 + 5), y, 0, half, w * 0.7, h, 9 * k + (30 if s > 0 else 0), bay=(6.0, 4.0))
            m.box("glow cyan" if k % 4 else "glow pink", (s * (half / 2 + 5), y + h, w * 0.35 + 0.3), (half, 0.5, 0.4), bevel=0.05)
    m.box("glow white", (0, tall * 0.55, 0), (1.6, tall * 1.1, 1.6), bevel=0.2)
    m.box("panels dark", (0, tall * 0.5, -6), (9.8, tall, 5), bevel=0.2)
    return m
