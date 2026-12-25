"""Parts of a farmyard: a stone tank with a sluice, a fence, straw, a fire
hose, and a house without its front wall."""
import numpy as np

from .shapes import along, turn, unit
from .village import mesh, ridge, smooth_line


# --- The tank ---------------------------------------------------------------

def tank(low, high, tall, front_tall, step, thick=0.34):
    """Stone walls around the box `low`..`high` (x, z) that is inside. The
    front wall is `front_tall` high to the right of x = `step`."""
    (x0, z0), (x1, z1) = low, high
    m = mesh(31)

    def wall(a, b, top):
        a, b = np.array(a, float), np.array(b, float)
        way = unit(b - a)
        side = np.array([-way[1], way[0]]) * thick / 2
        at = lambda p, y: (p[0], y, p[1])
        size = (abs(b - a) + 2 * abs(side))
        middle = (a + b) / 2
        m.box("masonry", at(middle, top / 2 - 0.05), (size[0], top + 0.1, size[1]), bevel=0.02, grain=1)
        count = max(1, round(np.linalg.norm(b - a) / 0.8))
        for i in range(count):
            p = a + (b - a) * (i + 0.5) / count
            long = np.linalg.norm(b - a) / count - 0.008
            wide = abs(way) * long + abs(side) * 2 * 1.25
            m.box("stone", at(p, top + 0.05), (wide[0], 0.13, wide[1]), bevel=0.025, grain=0 if abs(way[0]) > 0.5 else 2)

    t = thick / 2
    wall((x0 - t, z0 - thick), (x0 - t, z1 + thick), tall)
    wall((x1 + t, z0 - thick), (x1 + t, z1 + thick), tall)
    wall((x0, z0 - t), (x1, z0 - t), tall)
    wall((x0, z1 + t), (step, z1 + t), tall)
    wall((step, z1 + t), (x1, z1 + t), front_tall)
    for i in range(int((x1 - x0) / 0.75)):
        for j in range(int((z1 - z0) / 0.8)):
            m.box("stone", (x0 + (i + 0.5) * 0.75, 0.0, z0 + (j + 0.5) * 0.8), (0.74, 0.12, 0.79), bevel=0.012, grain=0)
    return m


def gate(wide=3.98, tall=1.6, thick=0.15):
    """Upright boards with iron straps, around the middle; it stands across X."""
    m = mesh(32)
    count = 14
    for i in range(count):
        m.box("planks", (0, 0, (i + 0.5) * wide / count - wide / 2), (thick * 0.7, tall, wide / count - 0.006), bevel=0.008)
    for y in (-0.55, 0.0, 0.55):
        m.box("planks", (0, y, 0), (thick, 0.14, wide), bevel=0.01, grain=2)
    for z in (-1.1, 1.1):
        m.box("iron", (0, 0, z), (thick + 0.02, tall + 0.01, 0.09), bevel=0.006)
        m.tube("iron", [(0, tall / 2, z), (0, tall / 2 + 1.9, z)], 0.028, 12)
    return m


def gate_frame(wide=4.3, tall=2.95):
    """Two posts and a beam with the wheels that lift the gate."""
    m = mesh(33)
    for side in (-1, 1):
        for x in (-0.19, 0.19):
            m.box("timber", (x, tall / 2, side * wide / 2), (0.16, tall, 0.2), bevel=0.015)
        m.box("iron", (0, 1.7, side * wide / 2), (0.58, 0.07, 0.24), bevel=0.006)
        m.beam("timber", (0, tall - 0.75, side * wide / 2), (0, tall - 0.05, side * (wide / 2 - 0.7)), 0.13, 0.13)
    m.box("timber", (0, tall + 0.09, 0), (0.58, 0.2, wide + 0.7), bevel=0.02)
    for z in (-1.1, 1.1):
        m.lathe("iron", [(0.10, tall + 0.19), (0.10, tall + 0.27), (0.055, tall + 0.30), (0.055, tall + 0.42), (0.0, tall + 0.42)], (0, 0, z), 20)
        a = np.linspace(0, 2 * np.pi, 33)
        m.tube("iron", np.column_stack([0.25 * np.cos(a), np.full(33, tall + 0.38), z + 0.25 * np.sin(a)]), 0.018, 8, False)
        for i in range(4):
            c, s = np.cos(i * np.pi / 2), np.sin(i * np.pi / 2)
            m.tube("iron", [(0, tall + 0.38, z), (0.25 * c, tall + 0.38, z + 0.25 * s)], 0.013, 8)
    return m


def pillar(wide=0.5, tall=1.5):
    m = mesh(34)
    for i in range(3):
        m.box("stone", (0, (i + 0.5) * tall / 3, 0), (wide, tall / 3 - 0.004, wide), bevel=0.025, grain=1)
    m.box("stone", (0, tall + 0.04, 0), (wide * 1.3, 0.1, wide * 1.3), bevel=0.02)
    return m


def spout(rise=0.9, reach=0.9):
    """An iron pipe that comes up behind a wall and pours over it. Its mouth is
    at the origin, the pipe comes from behind (-Z)."""
    m = mesh()
    m.tube("iron", smooth_line([(0, -0.02, 0), (0, 0.10, -0.03), (0, 0.20, -0.16), (0, 0.22, -reach * 0.6), (0, 0.16, -reach), (0, -0.1, -reach - 0.08),
                                (0, -rise * 2.6, -reach - 0.08)]), 0.075, 18)
    m.lathe("iron", [(0.06, -0.02), (0.10, -0.02), (0.10, 0.05), (0.075, 0.05)], sides=20)
    m.lathe("iron", [(0.0, 0.28), (0.03, 0.28), (0.03, 0.36), (0.0, 0.36)], (0, 0, -reach * 0.6), 12)
    m.box("iron", (0, 0.37, -reach * 0.6), (0.26, 0.03, 0.045), bevel=0.01)
    return m


def drain(r=0.32):
    m = mesh()
    m.lathe("iron", [(r, 0.0), (r + 0.05, 0.03), (r, 0.045), (r - 0.03, 0.03), (r - 0.03, 0.0)], sides=32)
    for x in np.arange(-r + 0.06, r - 0.03, 0.075):
        half = np.sqrt(r * r - x * x) - 0.02
        m.box("iron", (x, 0.02, 0), (0.035, 0.03, 2 * half), bevel=0.006)
    return m


# --- Fence, straw, crates ---------------------------------------------------

def fence_post(to_next, tall=1.2, wide=0.17, seed=0):
    """A pointed board around its middle, with its part of the two rails that
    run to the next one, at `to_next` (x, z)."""
    m, rng = mesh(seed), np.random.default_rng(seed)
    lean = turn(rng.normal(0, 1.5), "z")
    m.box("grey boards", (0, -0.06, 0), (wide, tall - 0.12, 0.035), lean, bevel=0.006)
    top = tall / 2 - 0.12
    for z, sign in ((0.0175, 1), (-0.0175, -1)):
        corners = [(-wide / 2, top, z), (wide / 2, top, z), (0, top + 0.12, z)]
        m.polygon("grey boards", np.array(corners[::sign]) @ lean.T)
    for side in (-1, 1):
        a, b = (side * wide / 2, top), (0, top + 0.12)
        corners = np.array([(*a, 0.0175), (*a, -0.0175), (*b, -0.0175), (*b, 0.0175)])
        m.polygon("grey boards", corners[::side] @ lean.T)
    if to_next is not None:
        way = np.array([to_next[0], 0, to_next[1]], float)
        for y in (-0.28, 0.24):
            m.beam("grey boards", (0, y, -0.04), way + [0, y, -0.04], 0.04, 0.09)
    return m


def straw_patch(wide, deep, tall=0.42, tufts=1500, seed=41):
    """Ripe grass, dense and a little trampled."""
    m, rng = mesh(seed), np.random.default_rng(seed)
    points, normals, uvs, faces = [], [], [], []
    for _ in range(tufts):
        at = np.array([rng.uniform(-wide, wide) / 2 + rng.normal(0, 0.07), 0, rng.uniform(-deep, deep) / 2 + rng.normal(0, 0.07)])
        lean = rng.normal(0, 0.16, 2)
        for _ in range(6):
            a, h = rng.uniform(0, 2 * np.pi), tall * rng.uniform(0.55, 1.15)
            foot = at + [rng.normal(0, 0.05), 0, rng.normal(0, 0.05)]
            side = np.array([np.cos(a), 0, np.sin(a)]) * 0.009
            bend = np.array([lean[0] + rng.normal(0, 0.10), 0, lean[1] + rng.normal(0, 0.10)])
            up = lambda t: foot + bend * t * t + [0, h * t, 0]
            first = len(points)
            foot[1] = -0.05
            points += [up(0) - side, up(0) + side, up(0.6) + side * 0.9, up(0.6) - side * 0.9, up(0.8) + side * 1.7, up(0.8) - side * 1.7, up(1.0)]
            normals += [unit(np.array([side[2], 0.012, -side[0]]) + [0, 0.02, 0])] * 7
            uvs += [(0, 0)] * 7
            faces += [first + i for i in (0, 1, 2, 0, 2, 3, 3, 2, 4, 3, 4, 5, 5, 4, 6)]
    m.add("straw", points, normals, uvs, faces)
    m.box("straw floor", (0, -0.045, 0), (wide - 0.3, 0.03, deep - 0.3), bevel=0.01)
    return m


def packing_crate(size=1.0, seed=0):
    """A closed box of boards around its middle, with a frame and braces."""
    m = mesh(seed)
    h, t = size / 2, size * 0.035
    count, edge = 6, size * 0.12
    for axis in range(3):
        for side in (-1, 1):
            facing = [turn(90 * side, "z"), np.eye(3) if side > 0 else turn(180, "x"), turn(90 * side, "x")][axis]
            for i in range(count):
                m.box("planks", facing @ np.array([(i + 0.5) * size / count - h, h - 1.5 * t, 0]), (size / count - 0.006, t, size - 2 * t), facing, 0.004)
            for s in (-1, 1):
                m.box("planks", facing @ np.array([s * (h - edge / 2), h - t / 2, 0]), (edge, t, size), facing, 0.006)
                m.box("planks", facing @ np.array([0, h - t / 2, s * (h - edge / 2)]), (size - 2 * edge, t, edge), facing, 0.006)
            if axis != 1:
                brace = facing @ turn(45)
                m.box("planks", facing @ np.array([0, h - t * 0.55, 0]), (edge * 0.9, t * 0.8, (size - 2 * edge) * 1.27), brace, 0.004)
    return m


# --- The fire hose ----------------------------------------------------------

def nozzle(long=0.62):
    """A brass nozzle whose mouth is at the origin and looks down -Y."""
    m = mesh()
    m.lathe("brass", [(0.022, 0.05), (0.03, 0.0), (0.042, 0.0), (0.042, 0.05), (0.034, 0.07), (0.055, 0.34), (0.072, 0.35), (0.072, 0.40), (0.058, 0.41),
                      (0.058, long), (0.0, long)], sides=28)
    for side in (-1, 1):
        m.tube("iron", smooth_line([(side * 0.06, 0.38, 0), (side * 0.17, 0.40, 0), (side * 0.18, 0.52, 0), (side * 0.06, 0.58, 0)]), 0.014, 10)
    return m


def nozzle_stand(tall=1.3):
    """Three legs with a fork on top; the fork's middle is at `tall`."""
    m = mesh()
    m.lathe("iron", [(0.045, tall - 0.42), (0.06, tall - 0.40), (0.06, tall - 0.24), (0.03, tall - 0.20), (0.0, tall - 0.20)], sides=20)
    for i in range(3):
        a = np.radians(120 * i + 30)
        m.tube("iron", [(0.03 * np.cos(a), tall - 0.30, 0.03 * np.sin(a)), (0.52 * np.cos(a), 0.0, 0.52 * np.sin(a))], 0.022, 10)
        m.lathe("iron", [(0.0, 0.0), (0.05, 0.0), (0.04, 0.03), (0.0, 0.03)], (0.52 * np.cos(a), 0, 0.52 * np.sin(a)), 12)
    m.tube("iron", smooth_line([(-0.12, tall - 0.06, 0), (-0.11, tall - 0.18, 0), (0, tall - 0.22, 0), (0.11, tall - 0.18, 0), (0.12, tall - 0.06, 0)]), 0.018, 10)
    return m


def coil(turns=5, r=0.42, tube=0.035, tail=(2.2, -0.5)):
    """A hose lying in a coil, its end running away to `tail`."""
    m = mesh()
    a = np.linspace(0, 2 * np.pi * turns, 26 * turns)
    out = r - (a / a[-1]) * (r - 0.16)
    path = np.column_stack([out * np.cos(a), np.full(len(a), tube), out * np.sin(a)])
    away = smooth_line([(r + tail[0], tube, tail[1]), (r + tail[0] * 0.6, tube, tail[1] - 0.35), (r + tail[0] * 0.25, tube, -0.55), (r + 0.02, tube, -0.35), tuple(path[0])])
    m.tube("canvas", np.concatenate([away[:-1], path]), tube, 10)
    return m


# --- A house without its front ----------------------------------------------

def open_house(low, high, tall, lintel, hatch, divider):
    """Rooms inside the box `low`..`high` (x, z), open to +Z below `lintel`.
    `hatch`: the hole in the flat roof (x0, z0, x1, z1). `divider`: the wall
    between the rooms: its middle x, half its width, and the doorway's z0, z1
    and height."""
    (x0, z0), (x1, z1) = low, high
    m, rng, out = mesh(51), np.random.default_rng(51), 0.32
    top = tall + 0.2
    # Walls: a skin inside, one outside.
    m.wall("plaster", (x0, 0, z1), (0, 0, -1), z1 - z0, tall)
    m.wall("plaster", (x1, 0, z0), (0, 0, 1), z1 - z0, tall)
    m.wall("plaster", (x0, 0, z0), (1, 0, 0), x1 - x0, tall)
    m.wall("plaster", (x1, 0, z1 - 0.0), (-1, 0, 0), x1 - x0, tall, [(0, 0, x1 - x0, lintel)], 0.0)
    m.box("plaster", ((x0 + x1) / 2, (lintel + top + 0.3) / 2, z1 + 0.13), (x1 - x0 + 2 * out, top + 0.3 - lintel, 0.26), bevel=0.03)
    for x in (x0 - out / 2, x1 + out / 2):
        m.box("plaster", (x, top / 2 + 0.1, (z0 + z1) / 2), (out - 0.01, top + 0.4, z1 - z0 + 0.5), bevel=0.03, grain=1)
    m.box("plaster", ((x0 + x1) / 2, top / 2 + 0.1, z0 - out / 2), (x1 - x0 + 2 * out, top + 0.4, out - 0.01), bevel=0.03, grain=1)
    m.box("timber", ((x0 + x1) / 2, lintel + 0.02, z1 + 0.13), (x1 - x0 + 0.5, 0.2, 0.30), bevel=0.02)
    # Tiles on the edge of the roof, beams that come out in front.
    y = top + 0.31
    for a, b in (((x0 - out - 0.05, z1 + 0.13), (x1 + out + 0.05, z1 + 0.13)), ((x0 - out / 2, z0 - out), (x0 - out / 2, z1)),
                 ((x1 + out / 2, z0 - out), (x1 + out / 2, z1)), ((x0 - out, z0 - out / 2), (x1 + out, z0 - out / 2))):
        ridge(m, (a[0], y, a[1]), (b[0], y, b[1]), int(rng.integers(99)))
    for x in np.arange(x0 + 0.5, x1, 1.13):
        m.box("timber", (x, tall + 0.06, z1 + 0.42), (0.15, 0.17, 0.75), bevel=0.015)
        m.box("timber", (x, tall - 0.05, (z0 + z1) / 2), (0.15, 0.13, z1 - z0), bevel=0.012)
    # Roof and floor, boards in between.
    hx0, hz0, hx1, hz1 = hatch
    for a0, b0, a1, b1 in ((x0, z0, hx0, z1), (hx1, z0, x1, z1), (hx0, z0, hx1, hz0), (hx0, hz1, hx1, z1)):
        m.box("stone", ((a0 + a1) / 2, tall + 0.13, (b0 + b1) / 2), (a1 - a0, 0.14, b1 - b0), bevel=0.0, grain=1)
        for x in np.arange(a0, a1 - 0.05, 0.22):
            w = min(0.22, a1 - x)
            m.box("planks", (x + w / 2, tall + 0.04, (b0 + b1) / 2), (w - 0.004, 0.05, b1 - b0), bevel=0.004)
    side = 0.47
    for i in range(int(np.ceil((x1 - x0) / side))):
        for j in range(int(np.ceil((z1 + 0.25 - z0) / side))):
            a, b = x0 + i * side, z0 + j * side
            w, d = min(side, x1 - a), min(side, z1 + 0.25 - b)
            m.box("floor tiles", (a + w / 2, 0.02, b + d / 2), (w - 0.008, 0.08, d - 0.008), bevel=0.006, grain=0)
    # The wall between the rooms.
    x, half, d0, d1, high_ = divider
    m.box("plaster", (x, tall / 2, (z0 + d0) / 2), (2 * half, tall, d0 - z0), bevel=0.01, grain=1)
    m.box("plaster", (x, tall / 2, (d1 + z1) / 2), (2 * half, tall, z1 - d1), bevel=0.01, grain=1)
    m.box("plaster", (x, (tall + high_) / 2, (d0 + d1) / 2), (2 * half, tall - high_, d1 - d0), bevel=0.0, grain=1)
    m.box("timber", (x - 0.02, high_ + 0.06, (d0 + d1) / 2), (2 * half + 0.02, 0.14, d1 - d0 + 0.4), bevel=0.012)
    m.tube("iron", [(x + half + 0.11, high_ + 0.07, d0 - 0.1), (x + half + 0.11, high_ + 0.07, z1 - 0.05)], 0.02, 10)
    return m


def sliding_door(thick=0.12, tall=2.2, wide=1.2):
    """Around its middle, facing X."""
    m = mesh(53)
    for i in range(6):
        m.box("planks", (0, 0, (i + 0.5) * wide / 6 - wide / 2), (thick * 0.5, tall, wide / 6 - 0.006), bevel=0.006)
    for y in (-tall / 2 + 0.12, 0, tall / 2 - 0.12):
        m.box("planks", (thick * 0.3, y, 0), (thick * 0.4, 0.15, wide), bevel=0.006, grain=2)
    for z in (-0.35, 0.35):
        m.box("iron", (thick * 0.45, tall / 2 - 0.02, z), (0.02, 0.32, 0.05), bevel=0.004)
    m.tube("iron", smooth_line([(thick / 2, -0.12, -0.42), (thick / 2 + 0.06, -0.08, -0.42), (thick / 2 + 0.06, 0.12, -0.42), (thick / 2, 0.16, -0.42)]), 0.011, 8)
    return m


def hatch_lid(wide=1.7, thick=0.12):
    m = mesh(54)
    for i in range(8):
        m.box("planks", ((i + 0.5) * wide / 8 - wide / 2, 0, 0), (wide / 8 - 0.006, thick * 0.55, wide), bevel=0.006)
    for z in (-0.55, 0.55):
        m.box("planks", (0, thick * 0.35, z), (wide, thick * 0.4, 0.14), bevel=0.006, grain=0)
    m.tube("iron", smooth_line([(-0.6, 0.04, -0.1), (-0.6, 0.12, -0.08), (-0.6, 0.12, 0.08), (-0.6, 0.04, 0.1)]), 0.012, 8)
    return m


def stove():
    """A round iron stove with a pot on it, on y = 0; the pot's rim is at 0.62."""
    m = mesh(55)
    for i in range(3):
        a = 2 * np.pi * i / 3 + 0.5
        m.tube("iron", [(0.17 * np.cos(a), 0.12, 0.17 * np.sin(a)), (0.21 * np.cos(a), 0.0, 0.21 * np.sin(a))], 0.018, 8)
    m.lathe("iron", [(0.0, 0.08), (0.20, 0.09), (0.23, 0.13), (0.23, 0.35), (0.25, 0.36), (0.25, 0.385), (0.0, 0.385)], sides=36)
    m.box("iron", (0, 0.22, 0.225), (0.20, 0.13, 0.03), bevel=0.008)
    m.box("glow", (0, 0.20, 0.238), (0.13, 0.025, 0.01), bevel=0.002)
    m.lathe("copper", [(0.0, 0.385), (0.16, 0.39), (0.20, 0.44), (0.20, 0.60), (0.215, 0.62), (0.19, 0.61), (0.185, 0.45), (0.0, 0.42)], sides=36, crease=50)
    for side in (-1, 1):
        m.tube("copper", smooth_line([(side * 0.195, 0.52, -0.05), (side * 0.25, 0.54, -0.04), (side * 0.25, 0.54, 0.04), (side * 0.195, 0.52, 0.05)]), 0.011, 8)
    return m


def dresser(wide=1.5, tall=1.95, deep=0.42, seed=6):
    """A kitchen dresser with plates and jars, its back at z = 0."""
    m, rng = mesh(seed), np.random.default_rng(seed)
    z = deep / 2
    m.box("planks", (0, 0.44, z), (wide, 0.80, deep), bevel=0.012, grain=0)
    m.box("planks", (0, 0.87, z + 0.01), (wide + 0.08, 0.05, deep + 0.06), bevel=0.012)
    for x in (-wide / 4, wide / 4):
        m.box("shutter", (x, 0.44, deep + 0.008), (wide / 2 - 0.09, 0.62, 0.022), bevel=0.012)
        m.lathe("brass", [(0.0, 0.0), (0.014, 0.0), (0.02, 0.02), (0.0, 0.03)], (x * 0.35, 0.46, deep + 0.018), 14, turn(90, "x"))
    for x in (-wide / 2 + 0.025, wide / 2 - 0.025):
        m.box("planks", (x, (0.9 + tall) / 2, 0.13), (0.05, tall - 0.9, 0.24), bevel=0.008)
    for y in (1.25, 1.60, tall):
        m.box("planks", (0, y, 0.14), (wide, 0.035, 0.27), bevel=0.008)
    m.box("planks", (0, (0.9 + tall) / 2, 0.012), (wide, tall - 0.9, 0.02), bevel=0.0, grain=0)
    plate = [(0.0, 0.0), (0.07, 0.0), (0.12, 0.022), (0.118, 0.026), (0.068, 0.008), (0.0, 0.006)]
    for y in (1.27, 1.62):
        x = -wide / 2 + 0.17
        while x < wide / 2 - 0.14:
            if rng.random() < 0.6:
                m.lathe("glazed white", plate, (x, y + 0.12, 0.06), 28, turn(76, "x"))
                x += 0.27
            else:
                r = rng.uniform(0.04, 0.06)
                m.lathe(("clay", "glazed blue")[int(rng.random() < 0.5)], [(0.0, 0.0), (r * 0.8, 0.0), (r, 0.05), (r, 0.12), (r * 0.6, 0.16), (r * 0.7, 0.18), (r * 0.5, 0.18), (0.0, 0.1)],
                        (x - 0.04, y, 0.14), 22, crease=60)
                x += 0.18
    m.lathe("glazed blue", [(0.0, 0.0), (0.07, 0.0), (0.10, 0.07), (0.08, 0.16), (0.05, 0.21), (0.065, 0.26), (0.05, 0.25), (0.0, 0.1)], (wide * 0.30, 0.895, 0.24), 28, crease=70)
    return m
