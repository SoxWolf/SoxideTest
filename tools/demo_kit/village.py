"""Parts of an old mountain village: houses, a market shelter, street things.

Everything stands on y = 0. A house has the middle of its front at the origin
and looks along +Z.
"""
import numpy as np

from .shapes import UP, Mesh, along, turn, unit

# Metres one picture of a material covers.
SIZES = {"sandstone": 2.4, "cliff": 9.0, "masonry": 2.0, "cobbles": 2.0, "clay": 1.6, "iron": 0.6, "timber": 1.2, "planks": 2.0, "stone": 1.5,
         "earth": 4.0, "plaster": 3.0, "plaster 2": 3.0, "shutter": 1.6, "hills": 60.0, "sand": 3.0, "meadow": 5.0, "bark": 1.2,
         "canvas": 0.8, "blanket": 0.8, "hull paint": 1.2, "rope": 0.4,
         "grey boards": 2.0, "floor tiles": 1.5, "straw floor": 3.0, "varnish": 1.2, "hay": 1.0, "asphalt": 3.0, "floor concrete": 1.5}


def mesh(seed=1):
    return Mesh(SIZES, seed)


def painted(materials, plaster="white", shutter="red"):
    """The materials of a house or church in the colors chosen."""
    swap = {"plaster": f"plaster {plaster}", "shutter": f"shutter {shutter}"}
    return [swap.get(m, m) for m in materials]


# --- Roofs ------------------------------------------------------------------

def tiles(m, corner, right, up, wide, long, seed=0, across=0.21, shown=0.32):
    """Round clay tiles on a slope: `corner` its lower left end, `right` along
    the eaves, `up` along the slope."""
    rng = np.random.default_rng(seed)
    right, up = unit(right), unit(up)
    out = np.cross(right, up)
    columns, rows = int(round(wide / across)), int(np.ceil(long / shown))
    across = wide / columns
    a = np.linspace(0, np.pi, 6)
    hump = np.column_stack([0.5 - 0.31 * np.cos(a), 0.055 * np.sin(a) + 0.012])
    pan = np.array([(0.0, 0.0)]), np.array([(1.0, 0.0)])
    section = np.concatenate([pan[0], hump, pan[1]])
    length = shown * 1.18
    for r in range(rows):
        for c in range(columns):
            turned = rng.normal(0, 0.012)
            lift = rng.uniform(0, 0.006)
            slip = rng.normal(0, 0.008)
            patch = rng.integers(0, 8, 2) * 0.2 + 0.02
            line = lambda s, down: (corner + right * ((c + section[:, :1]) * across + turned * (s - 0.5) * length)
                                    + up * (r * shown + slip - 0.02 + s * length)
                                    + out * (section[:, 1:] * (1 - 0.12 * s) + 0.032 * (1 - s) + lift - down))
            front, back, under = line(0.0, 0.0), line(1.0, 0.0), line(0.0, 0.017)
            uv = lambda s: np.column_stack([patch[0] + section[:, 0] * 0.15, np.full(len(section), patch[1] + 0.15 * s)])
            m.grid("clay", [front, back], [uv(1), uv(0)])
            m.grid("clay", [under, front], [uv(1), uv(0.9)], normals=np.tile(-up + 0.1 * out, (2, len(section), 1)))


def ridge(m, a, b, seed=0):
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, long = unit(b - a), np.linalg.norm(b - a)
    side = unit(np.cross(way, UP))
    angle = np.linspace(-0.62 * np.pi, 0.62 * np.pi, 8)
    count = int(long / 0.34)
    for i in range(count):
        s = i * long / count
        patch = rng.integers(0, 8, 2) * 0.2 + 0.02
        ring = lambda at, r: a + way * at + np.outer(np.sin(angle), side) * r + np.outer(np.cos(angle), UP) * r * 0.8
        uv = lambda v: np.column_stack([patch[0] + 0.15 * np.linspace(0, 1, 8), np.full(8, patch[1] + v)])
        m.grid("clay", [ring(s, 0.145), ring(s + long / count * 1.12, 0.122)], [uv(0), uv(0.15)], flip=True)


def gable_roof(m, wide, deep, eaves, rise, over=0.55, front=0.7, seed=0):
    """The ridge runs along Z above x = 0. The house front is at z = 0, its
    back at z = -deep."""
    half = wide / 2
    slope = np.hypot(half, rise)
    tilt = np.array([half, rise]) / slope
    z0, z1 = front, -deep - front * 0.6
    long = slope + over
    for side in (-1, 1):
        up = np.array([-side * tilt[0], tilt[1], 0.0])
        foot = np.array([side * half, eaves, 0.0]) - up * over
        out = np.array([side * tilt[1], tilt[0], 0.0])
        middle = foot + up * long / 2 + out * 0.10 + np.array([0, 0, (z0 + z1) / 2])
        m.box("planks", middle, (long, 0.035, z0 - z1), np.column_stack([up, out, np.cross(up, out)]), 0.004, grain=0)
        for z in np.arange(z1 + 0.1, z0, 0.62):
            m.beam("timber", foot + UP * 0.02 + [0, 0, z], foot + up * (long - 0.05) + [0, 0, z], 0.11, 0.16)
        for z, s in ((z0 + 0.02, 1), (z1 - 0.02, -1)):
            m.beam("timber", foot + out * 0.03 + [0, 0, z], foot + up * long + out * 0.03 + [0, 0, z], 0.045, 0.24)
        right = np.array([0, 0, -side], float)
        start = foot + out * 0.125 + np.array([0, 0, z0 if side > 0 else z1])
        tiles(m, start + right * -0.03, right, up, z0 - z1 + 0.06, long - 0.04, seed + side)
        gutter = foot + np.array([side * 0.07, 0.05, 0])
        m.tube("iron", [gutter + [0, 0, z0 + 0.05], gutter + [0, 0, z1 - 0.05]], 0.06, 10)
    top = eaves + rise + 0.17
    ridge(m, (0, top, z0 + 0.04), (0, top, z1 - 0.04), seed)


# --- Windows and doors ------------------------------------------------------

def window(wide=0.9, tall=1.25, lit=True, shutters=True, flowers=False, seed=0):
    """Lower middle of the opening at the origin, the wall's face at z = 0."""
    m = mesh(seed)
    rng = np.random.default_rng(seed)
    deep, f = -0.13, 0.055
    m.picture("window lit" if lit else "window dark",
              [(-wide / 2, 0, deep - 0.02), (wide / 2, 0, deep - 0.02), (wide / 2, tall, deep - 0.02), (-wide / 2, tall, deep - 0.02)])
    for x in (-wide / 2 + f / 2, 0, wide / 2 - f / 2):
        m.box("frame", (x, tall / 2, deep), (f, tall, 0.06), bevel=0.006)
    for y, t in ((f / 2, f), (tall * 0.36, 0.028), (tall * 0.68, 0.028), (tall - f / 2, f)):
        m.box("frame", (0, y, deep - 0.004), (wide, t, 0.045), bevel=0.005)
    m.box("stone", (0, -0.05, 0.03), (wide + 0.24, 0.09, 0.30), bevel=0.015)
    m.beam("timber", (-wide / 2 - 0.2, tall + 0.09, -0.04), (wide / 2 + 0.2, tall + 0.09, -0.04), 0.16, 0.18)
    if shutters:
        w = wide / 2 - 0.01
        for side in (-1, 1):
            swing = turn(-side * rng.uniform(3, 16))
            hinge = np.array([side * (wide / 2 + 0.02), 0, 0.025])
            for i in range(4):
                at = np.array([side * (i + 0.5) * w / 4, tall / 2, 0.02])
                m.box("shutter", hinge + swing @ at, (w / 4 - 0.006, tall + 0.02, 0.026), swing, 0.005)
            for y in (0.18, tall - 0.18):
                m.box("shutter", hinge + swing @ np.array([side * w / 2, y, 0.045]), (w - 0.02, 0.09, 0.022), swing, 0.005)
                m.box("iron", hinge + swing @ np.array([side * w * 0.35, y, 0.06]), (w * 0.7, 0.028, 0.007), swing, 0.002)
    if flowers:
        m.box("planks", (0, 0.06, 0.24), (wide + 0.1, 0.17, 0.19))
        for _ in range(130):
            at = np.array([rng.uniform(-wide / 2, wide / 2), rng.uniform(0.13, 0.30), 0.25 + rng.normal(0, 0.055)])
            leaf(m, "leaves" if rng.random() < 0.55 else "petals", at, 0.05, rng)
    return m


def leaf(m, material, at, size, rng):
    out = unit(rng.normal(size=3) + UP * 0.7)
    side = unit(np.cross(out, rng.normal(size=3)))
    way = np.cross(side, out)
    corners = [at - way * size, at + side * size * 0.6, at + way * size, at - side * size * 0.6]
    m.polygon(material, corners, out)


def door(wide=1.05, tall=2.1, seed=0):
    m = mesh(seed)
    deep = -0.16
    for i in range(6):
        w = wide / 6
        m.box("shutter", (-wide / 2 + (i + 0.5) * w, tall / 2, deep), (w - 0.006, tall, 0.05), bevel=0.006)
    for y in (0.35, 1.05, 1.75):
        m.box("iron", (0, y, deep + 0.032), (wide * 0.9, 0.045, 0.01), bevel=0.003)
    ring = [(0.36 + 0.055 * np.cos(a), 1.0 + 0.055 * np.sin(a), deep + 0.06) for a in np.linspace(0, 2 * np.pi, 17)]
    m.tube("iron", ring, 0.009, 6, False)
    for side in (-1, 1):
        for i, t in enumerate((0.46, 0.4, 0.5, 0.42, 0.44)):
            y = sum((0.46, 0.4, 0.5, 0.42, 0.44)[:i]) + t / 2
            m.box("stone", (side * (wide / 2 + 0.11 + 0.03 * (i % 2)), y, 0.0), (0.24 + 0.06 * (i % 2), t - 0.012, 0.16), bevel=0.018)
    m.box("stone", (0, tall + 0.14, 0.0), (wide + 0.62, 0.28, 0.18), bevel=0.02)
    m.box("stone", (0, -0.02, 0.18), (wide + 0.5, 0.20, 0.6), bevel=0.02)
    return m


# --- Houses -----------------------------------------------------------------

def house(wide=7.0, deep=6.5, floors=2, rise=2.9, seed=1, braces=True, balcony=False, dark=0.3):
    """The gable to the street, upper floor in timber and plaster. Returns the
    mesh and where a lamp over the door hangs."""
    m, rng = mesh(seed), np.random.default_rng(seed)
    storey, half = 2.75, wide / 2
    eaves = storey * floors
    door_at = -half + 1.5 if seed % 2 else half - 1.5
    sides = ((np.array([-half, 0, 0]), np.array([1.0, 0, 0]), wide, 0), (np.array([half, 0, 0]), np.array([0, 0, -1.0]), deep, 90),
             (np.array([half, 0, -deep]), np.array([-1.0, 0, 0]), wide, 180), (np.array([-half, 0, -deep]), np.array([0, 0, 1.0]), deep, 270))
    for number, (corner, right, long, yaw) in enumerate(sides):
        out = np.cross(right, UP)
        spin = np.column_stack([right, UP, out])
        for floor in range(floors):
            ground, holes = floor == 0, []
            count = max(2, int(long / 2.1))
            for i in range(count):
                x = (i + 0.5) * long / count
                if number == 0 and ground and abs(x - half - door_at) < 1.35:
                    continue
                w, t, y = (0.9, 1.2, 0.95) if ground else (0.85, 1.2, 0.85)
                holes.append((x - w / 2, y, w, t))
                lit = rng.random() > dark
                m.put(window(w, t, lit, True, number == 0 and not ground and not balcony, int(rng.integers(1e6))),
                      corner + right * x + UP * (floor * storey + y), spin)
            if number == 0 and ground:
                holes.append((half + door_at - 0.525, 0.0, 1.05, 2.1))
            m.wall("masonry" if ground else "plaster", corner + UP * floor * storey, right, long, storey, holes)
            if ground:
                m.beam("timber", corner + UP * storey + out * 0.05 - right * 0.12,
                       corner + UP * storey + out * 0.05 + right * (long + 0.12), 0.26, 0.24)
            else:
                base = floor * storey
                posts = [0.0, *[(i + 1) * long / count for i in range(count - 1)], long]
                for x in posts:
                    m.beam("timber", corner + right * x + UP * (base + 0.1) + out * 0.02, corner + right * x + UP * (base + storey) + out * 0.02, 0.19, 0.19)
                m.beam("timber", corner + UP * (base + storey - 0.1) + out * 0.025, corner + UP * (base + storey - 0.1) + right * long + out * 0.025, 0.18, 0.18)
                m.beam("timber", corner + UP * (base + 0.72) + out * 0.005, corner + UP * (base + 0.72) + right * long + out * 0.005, 0.12, 0.13)
                if braces:
                    for x, s in ((0.0, 1), (long, -1)):
                        m.beam("timber", corner + right * (x + s * 0.1) + UP * (base + 0.78) + out * 0.0,
                               corner + right * (x + s * 0.52) + UP * (base + storey - 0.2) + out * 0.0, 0.10, 0.13)
    m.put(door(seed=seed), (door_at, 0, 0))
    # Gable: upright boards, thin strips over the joints, one small window.
    for z, face in ((0.0, 1), (-deep, -1)):
        count = int(wide / 0.24)
        for i in range(count):
            x = -half + (i + 0.5) * wide / count
            top = eaves + rise * (1 - abs(x) / half) + 0.02
            low = eaves - 0.02
            if top - low > 0.08:
                if face > 0 and abs(x) < 0.42 and top - low > 1.5:
                    m.box("planks", (x, low + 0.25, z + 0.02), (wide / count - 0.005, 0.5, 0.05), bevel=0.006, grain=1)
                    low += 1.35
                m.box("planks", (x, (top + low) / 2, z + face * 0.02), (wide / count - 0.005, top - low, 0.05), bevel=0.006, grain=1)
    m.put(window(0.85, 0.84, True, False, False, seed), (0, eaves + 0.5, 0.05))
    gable_roof(m, wide, deep, eaves, rise, seed=seed)
    if balcony:
        y, z = storey + 0.12, 1.15
        m.box("planks", (0, y, z / 2), (wide - 0.3, 0.06, z), grain=0)
        for x in np.linspace(-half + 0.3, half - 0.3, 5):
            m.beam("timber", (x, y - 0.12, -0.1), (x, y - 0.12, z + 0.08), 0.14, 0.17)
            m.beam("timber", (x, y - 0.85, 0.05), (x, y - 0.16, z - 0.15), 0.11, 0.11)
            m.beam("timber", (x, y, z), (x, y + 1.0, z), 0.10, 0.10)
        for h in (0.18, 0.98):
            m.beam("timber", (-half + 0.2, y + h, z), (half - 0.2, y + h, z), 0.08, 0.07)
        for x in np.arange(-half + 0.42, half - 0.35, 0.165):
            m.box("planks", (x, y + 0.58, z), (0.10, 0.78, 0.025), bevel=0.006)
        for _ in range(int(wide * 170)):
            at = np.array([rng.uniform(-half + 0.3, half - 0.3), y + 1.05 + rng.normal(0, 0.07), z + 0.1 + rng.normal(0, 0.06)])
            leaf(m, "leaves" if rng.random() < 0.55 else "petals", at, 0.055, rng)
    x, z = half * 0.45, -deep * 0.62
    foot = eaves + rise * 0.35
    m.box("masonry", (x, foot + 1.25, z), (0.72, 2.5, 0.58), bevel=0.02)
    m.box("stone", (x, foot + 2.54, z), (0.92, 0.12, 0.78), bevel=0.02)
    for dx in (-0.36, 0.36):
        m.box("stone", (x + dx, foot + 2.72, z), (0.12, 0.26, 0.62), bevel=0.01)
    m.box("stone", (x, foot + 2.89, z), (0.95, 0.09, 0.8), bevel=0.02)
    return m


def church():
    """A tower with a pointed roof and a nave behind it."""
    m, half, tall = mesh(7), 2.6, 15.0
    corners = [np.array([-half, 0, half]), np.array([half, 0, half]), np.array([half, 0, -half]), np.array([-half, 0, -half])]
    ways = [np.array([1.0, 0, 0]), np.array([0, 0, -1.0]), np.array([-1.0, 0, 0]), np.array([0, 0, 1.0])]
    for corner, right in zip(corners, ways):
        spin = np.column_stack([right, UP, np.cross(right, UP)])
        m.wall("masonry", corner, right, 2 * half, 5.0)
        m.wall("plaster", corner + UP * 5, right, 2 * half, tall - 5, [(1.35, 6.4, 0.9, 2.2), (2.95, 6.4, 0.9, 2.2)], 0.5, "stone")
        out = spin[:, 2]
        middle = corner + right * half
        for x in (1.8, 3.4):
            m.picture("window lit", [corner + right * (x + dx) + UP * (11.4 + dy) - out * 0.45 for dx, dy in ((-0.45, 0), (0.45, 0), (0.45, 2.2), (-0.45, 2.2))])
        disc = [middle + UP * 9.3 + out * 0.06 + 0.95 * (right * np.cos(a) + UP * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 28, endpoint=False)]
        m.polygon("clock", disc, out)
        for hour in range(12):
            a = hour * np.pi / 6
            way = right * np.sin(a) + UP * np.cos(a)
            m.beam("iron", middle + UP * 9.3 + out * 0.08 + way * 0.70, middle + UP * 9.3 + out * 0.08 + way * 0.88, 0.03, 0.09)
        for a, long in ((np.radians(155), 0.52), (np.radians(60), 0.78)):
            m.beam("iron", middle + UP * 9.3 + out * 0.09, middle + UP * 9.3 + out * 0.09 + long * (right * np.sin(a) + UP * np.cos(a)), 0.03, 0.11)
        for y in (5.0, 10.8, tall):
            m.beam("stone", corner + UP * y - right * 0.1 + out * 0.05, corner + UP * y + right * (2 * half + 0.1) + out * 0.05, 0.26, 0.28)
    top, r = tall + 8.5, half + 0.5
    ring = [np.array([sx * r, tall + 0.1, sz * r]) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        m.polygon("shingles", [a, b, np.array([0, top, 0])])
    m.tube("iron", [(0, top - 0.1, 0), (0, top + 1.5, 0)], 0.05)
    m.beam("iron", (-0.45, top + 1.05, 0), (0.45, top + 1.05, 0), 0.08, 0.08)
    nave = mesh(8)
    for corner, right, long in ((np.array([-3.6, 0, -12.0]), np.array([0, 0, 1.0]), 10.0), (np.array([3.6, 0, -2.0]), np.array([0, 0, -1.0]), 10.0)):
        holes = [(1.2 + 2.6 * i, 2.0, 0.9, 2.6) for i in range(4)]
        nave.wall("plaster", corner, right, long, 6.0, holes, 0.3, "stone")
        for x, y, w, t in holes:
            out = np.cross(right, UP)
            nave.picture("window lit", [corner + right * (x + dx) + UP * (y + dy) - out * 0.25 for dx, dy in ((0, 0), (w, 0), (w, t), (0, t))])
    nave.polygon("plaster", [(-3.6, 0, -2.0), (3.6, 0, -2.0), (3.6, 6, -2.0), (0, 9.4, -2.0), (-3.6, 6, -2.0)])
    gable_roof(nave, 7.2, 10.0, 6.0, 3.4, seed=5)
    return m, nave


# --- The square -------------------------------------------------------------

def shelter(wide=7.4, deep=4.6):
    """An open market roof on timber posts, a boarded wall at the back."""
    m, half, tall = mesh(11), wide / 2, 2.75
    rise = 1.75
    for z in (0.0, -deep):
        for x in np.linspace(-half, half, 4 if z else 3):
            m.box("stone", (x, 0.2, z), (0.46, 0.4, 0.46), bevel=0.03)
            m.beam("timber", (x, 0.38, z), (x, tall, z), 0.24, 0.24, bevel=0.02)
            for s in (-1, 1):
                if abs(x + s * 0.7) < half + 0.1:
                    m.beam("timber", (x + s * 0.06, tall - 0.8, z), (x + s * 0.78, tall - 0.06, z), 0.12, 0.13)
        m.beam("timber", (-half - 0.35, tall + 0.02, z), (half + 0.35, tall + 0.02, z), 0.24, 0.26, bevel=0.02)
    for x in np.linspace(-half, half, 3):
        m.beam("timber", (x, tall + 0.24, 0.3), (x, tall + 0.24, -deep - 0.3), 0.2, 0.2, bevel=0.02)
        m.beam("timber", (x, tall + 0.3, -deep / 2), (x, tall + rise + 0.1, -deep / 2), 0.18, 0.18)
        for s in (-1, 1):
            m.beam("timber", (x, tall + 0.36, -deep / 2 + s * 0.1), (x, tall + 1.05, -deep / 2 + s * 0.95), 0.12, 0.12)
    roof = mesh(12)
    gable_roof(roof, deep, wide, tall + 0.3, rise, over=0.75, front=0.65, seed=30)
    m.put(roof, (half, 0, -deep / 2), turn(90))
    for i in range(int(wide / 0.2)):
        x = -half + 0.1 + i * 0.2
        m.box("planks", (x, 1.25, -deep - 0.05), (0.19, 1.9, 0.04), bevel=0.006, grain=1)
    for y in (0.5, 2.0):
        m.beam("timber", (-half, y, -deep + 0.02), (half, y, -deep + 0.02), 0.09, 0.12)
    for i in range(int(deep / 0.3) + 2):
        m.box("planks", (0, 0.04, 0.35 - i * 0.3), (wide + 0.5, 0.08, 0.292), bevel=0.008, grain=0)
    return m


def barrel(seed=0, tall=0.92, r=0.33):
    m, rng = mesh(seed), np.random.default_rng(seed)
    ring = lambda y: r * (0.80 + 0.20 * np.sin(np.pi * np.clip(y / tall, 0, 1)) ** 0.8)
    levels = np.linspace(0, tall, 8)
    for i in range(16):
        a0, a1 = 2 * np.pi * i / 16 + 0.012, 2 * np.pi * (i + 1) / 16 - 0.012
        rows = [[(ring(y) * np.cos(a), y, -ring(y) * np.sin(a)) for a in (a0, (a0 + a1) / 2, a1)] for y in levels]
        shift = rng.uniform(0, 5, 2)
        m.grid("planks", rows, [[(shift[1] + y, shift[0] + r * a) for a in (a0, (a0 + a1) / 2, a1)] for y in levels])
    m.lathe("iron", [(r * 0.79, 0.03), (r * 0.79, tall - 0.03)], sides=32)
    for y in (0.09, 0.27, tall - 0.27, tall - 0.09):
        m.lathe("iron", [(ring(y) + 0.001, y - 0.02), (ring(y) + 0.008, y - 0.018), (ring(y) + 0.008, y + 0.018), (ring(y) + 0.001, y + 0.02)], sides=32)
    for i in range(4):
        x = (i - 1.5) * r * 0.38
        m.box("planks", (x, tall - 0.045, 0), (r * 0.37, 0.03, 2 * np.sqrt((r * 0.78) ** 2 - x * x)), bevel=0.004)
    return m


def crate(wide=0.62, tall=0.36, deep=0.44, seed=0, apples=None):
    m, rng = mesh(seed), np.random.default_rng(seed)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box("planks", (sx * (wide / 2 - 0.03), tall / 2, sz * (deep / 2 - 0.03)), (0.05, tall, 0.05))
    slats = max(2, int(tall / 0.12))
    for i in range(slats):
        y = (i + 0.5) * tall / slats
        for sz in (-1, 1):
            m.box("planks", (0, y, sz * (deep / 2)), (wide, tall / slats - 0.018, 0.016), bevel=0.004)
        for sx in (-1, 1):
            m.box("planks", (sx * wide / 2, y, 0), (0.016, tall / slats - 0.018, deep), bevel=0.004)
    m.box("planks", (0, 0.02, 0), (wide - 0.02, 0.02, deep - 0.02), bevel=0.004)
    if apples:
        r = 0.041
        profile = [(r * np.sin(t) * (1 + 0.08 * np.cos(t)), r * (1 - np.cos(t)) - 0.008 * np.exp(-((np.pi - t) * 3) ** 2)) for t in np.linspace(0.02, np.pi - 0.02, 9)]
        fruit = mesh()
        fruit.lathe(apples, profile, sides=12, crease=80)
        for x in np.arange(-wide / 2 + 0.07, wide / 2 - 0.05, 0.078):
            for z in np.arange(-deep / 2 + 0.07, deep / 2 - 0.05, 0.078):
                m.put(fruit, (x + rng.normal(0, 0.006), tall - 0.07 + rng.uniform(-0.01, 0.03), z + rng.normal(0, 0.006)),
                      turn(rng.uniform(-40, 40), "x") @ turn(rng.uniform(0, 360)), rng.uniform(0.92, 1.12))
    return m


def table(wide=2.2, deep=0.8, tall=0.78):
    m = mesh(15)
    for i in range(4):
        m.box("planks", (0, tall - 0.025, (i - 1.5) * deep / 4), (wide, 0.05, deep / 4 - 0.008), bevel=0.008)
    for x in (-wide / 2 + 0.3, wide / 2 - 0.3):
        for s in (-1, 1):
            m.beam("timber", (x, 0, s * 0.33), (x, tall - 0.05, -s * 0.18), 0.07, 0.08)
        m.beam("timber", (x, tall - 0.09, -deep / 2 + 0.05), (x, tall - 0.09, deep / 2 - 0.05), 0.08, 0.08)
    m.beam("timber", (-wide / 2 + 0.3, 0.36, 0), (wide / 2 - 0.3, 0.36, 0), 0.05, 0.08)
    return m


def bench(wide=1.7):
    m = mesh(16)
    for z in (-0.1, 0.1):
        m.box("planks", (0, 0.45, z), (wide, 0.055, 0.19), bevel=0.012)
    for x in (-wide / 2 + 0.22, wide / 2 - 0.22):
        m.box("timber", (x, 0.21, 0), (0.09, 0.42, 0.34), bevel=0.012, grain=1)
    m.beam("timber", (-wide / 2 + 0.2, 0.2, 0), (wide / 2 - 0.2, 0.2, 0), 0.05, 0.09)
    return m


def lantern(tall=0.42):
    """Hangs from the origin."""
    m, w = mesh(17), 0.115
    top, low = -0.13, -0.13 - tall * 0.62
    m.lathe("iron", [(0.17, top - 0.01), (0.165, top + 0.005), (0.06, top + 0.09), (0.035, top + 0.12), (0.0, top + 0.13)], sides=4, rotation=turn(45))
    m.lathe("iron", [(0.0, low - 0.045), (0.09, low - 0.04), (0.155, low - 0.012), (0.155, low + 0.006), (0.0, low + 0.008)], sides=4, rotation=turn(45))
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.beam("iron", (sx * w * 0.86, low, sz * w * 0.86), (sx * w, top, sz * w), 0.016, 0.016, bevel=0.003)
    m.lathe("glow", [(0.0, low + 0.03), (0.035, low + 0.05), (0.045, low + 0.12), (0.03, top - 0.07), (0.0, top - 0.05)], sides=12, crease=80)
    m.tube("iron", [(0.03 * np.sin(a), -0.03 + 0.03 * np.cos(a), 0) for a in np.linspace(0, 2 * np.pi, 13)], 0.006, 6, False)
    return m


def lamp_post(tall=3.3):
    """An iron post with a lantern on a curl. Returns the mesh and the light's place."""
    m = mesh(18)
    m.lathe("stone", [(0.0, 0.0), (0.24, 0.0), (0.24, 0.10), (0.20, 0.13), (0.0, 0.13)], sides=8)
    m.lathe("iron", [(0.13, 0.13), (0.13, 0.2), (0.085, 0.26), (0.075, 0.62), (0.095, 0.66), (0.06, 0.72), (0.042, 0.9),
                     (0.036, tall - 0.1), (0.055, tall - 0.08), (0.055, tall - 0.02), (0.02, tall + 0.05), (0.0, tall + 0.14)], sides=16)
    arm = [(0, tall - 0.45, 0), (0.18, tall - 0.12, 0), (0.42, tall + 0.03, 0), (0.62, tall - 0.02, 0), (0.70, tall - 0.12, 0)]
    m.tube("iron", smooth_line(arm), 0.017, 8)
    curl = [(0.05 + 0.13 * t * np.cos(9 * t) + 0.12, tall - 0.42 + 0.13 * t * np.sin(9 * t) + 0.1, 0) for t in np.linspace(0.15, 1, 26)]
    m.tube("iron", curl, 0.010, 6)
    m.put(lantern(), (0.70, tall - 0.12, 0))
    return m, np.array([0.70, tall - 0.36, 0.0])


def smooth_line(points, steps=6):
    p = np.asarray(points, float)
    p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, steps, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.array([*out, p[-2]])


def brazier():
    """A fire basket on three legs. The wood lies in it at y = 0.75."""
    m = mesh(19)
    ring = lambda r, y, k=25: [(r * np.cos(a), y, r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, k)]
    for r, y, t in ((0.24, 0.56, 0.013), (0.34, 0.74, 0.012), (0.40, 0.92, 0.018)):
        m.tube("iron", ring(r, y), t, 6, False)
    for i in range(14):
        a = 2 * np.pi * i / 14
        way = np.array([np.cos(a), 0, np.sin(a)])
        m.tube("iron", [way * 0.05 + UP * 0.55, way * 0.24 + UP * 0.56, way * 0.34 + UP * 0.74, way * 0.42 + UP * 0.98], 0.010, 5)
    for i in range(3):
        a = 2 * np.pi * i / 3 + 0.3
        way = np.array([np.cos(a), 0, np.sin(a)])
        m.tube("iron", [way * 0.42, way * 0.23 + UP * 0.34, way * 0.25 + UP * 0.56], 0.019, 6)
    m.tube("iron", ring(0.235, 0.34), 0.01, 6, False)
    return m


def log(m, a, b, r, rng):
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = unit(b - a)
    m.tube("bark", [a, (a + b) / 2 + rng.normal(0, 0.006, 3), b], r, 9, False)
    side = unit(np.cross(way, [0.3, 0.9, 0.2]))
    up = np.cross(way, side)
    for end, s in ((a, -1), (b, 1)):
        m.polygon("cut wood", [end + r * (np.cos(t) * side + s * np.sin(t) * up) for t in np.linspace(0, 2 * np.pi, 10)[:-1]], way * s)


def firewood():
    m, rng = mesh(20), np.random.default_rng(3)
    for i in range(7):
        a = i * 2.4
        way = np.array([np.cos(a), rng.uniform(-0.1, 0.35), np.sin(a)]) * 0.22
        at = np.array([0, 0.02 + i * 0.028, 0])
        log(m, at - way, at + way, rng.uniform(0.035, 0.05), rng)
    return m


def woodpile(wide=2.2, tall=1.25, long=0.42):
    m, rng = mesh(21), np.random.default_rng(6)
    y, row = 0.08, 0
    while y < tall:
        x = -wide / 2 + (0.075 if row % 2 else 0.0)
        while x < wide / 2:
            r = rng.uniform(0.055, 0.082)
            push = rng.normal(0, 0.02)
            log(m, (x, y, push), (x, y, push + long), r, rng)
            x += 0.15
        y, row = y + 0.13, row + 1
    for x in (-wide / 2 - 0.12, wide / 2 + 0.12):
        m.beam("timber", (x, 0, long / 2), (x, tall + 0.2, long / 2), 0.09, 0.09)
    return m


def fountain(wide=2.5, deep=1.15, tall=0.62):
    """A stone trough with a post and a spout. Water stands at y = 0.5."""
    m, t = mesh(22), 0.15
    for i in range(3):
        w = wide / 3
        for z in (-deep / 2 + t / 2, deep / 2 - t / 2):
            m.box("stone", ((i - 1) * w, tall / 2, z), (w - 0.006, tall, t), bevel=0.03, grain=1)
    for x in (-wide / 2 + t / 2, wide / 2 - t / 2):
        m.box("stone", (x, tall / 2, 0), (t, tall, deep - 2 * t), bevel=0.03, grain=1)
    m.box("stone", (0, 0.05, 0), (wide - 0.1, 0.1, deep - 0.1))
    m.box("stone", (0, 0.03, 0), (wide + 0.5, 0.07, deep + 0.5), bevel=0.02)
    m.box("stone", (0, 0.75, -deep / 2 - 0.17), (0.42, 1.5, 0.34), bevel=0.035)
    m.box("stone", (0, 1.55, -deep / 2 - 0.17), (0.56, 0.13, 0.48), bevel=0.03)
    m.lathe("stone", [(0.20, 1.61), (0.12, 1.70), (0.10, 1.76), (0.17, 1.86), (0.19, 1.96), (0.13, 2.08), (0.0, 2.14)], (0, 0, -deep / 2 - 0.17), 24, crease=60)
    m.tube("iron", smooth_line([(0, 1.12, -deep / 2 - 0.02), (0, 1.17, -deep / 2 + 0.16), (0, 1.13, -deep / 2 + 0.3), (0, 1.05, -deep / 2 + 0.33)]), 0.022, 10)
    return m


def garland(a, b, sag, bulbs):
    """Bulbs on a wire between two points. Returns the mesh and their places."""
    m, a, b = mesh(23), np.asarray(a, float), np.asarray(b, float)
    line = lambda t: a + (b - a) * t - UP * sag * 4 * t * (1 - t)
    m.tube("iron", [line(t) for t in np.linspace(0, 1, 33)], 0.007, 5)
    places = [line((i + 0.5) / bulbs) for i in range(bulbs)]
    for p in places:
        m.lathe("iron", [(0.0, -0.055), (0.017, -0.055), (0.017, 0.0), (0.0, 0.004)], p, 8)
        m.lathe("glow", [(0.0, -0.135), (0.026, -0.12), (0.034, -0.095), (0.018, -0.055), (0.0, -0.053)], p, 10, crease=80)
    return m, places
