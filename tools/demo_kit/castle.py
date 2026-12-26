"""Parts of a castle: walls to walk on, round towers, a keep with its door,
and what lies about in a courtyard.

A wall runs along X and is seen from its inner side, +Z; a tower and the keep
stand around the origin. Everything stands on y = 0.
"""
import numpy as np

from .shapes import UP, turn, unit
from .village import mesh, ridge, tiles


def coping(m, at, size, rotation=None):
    """A slab of stone that covers the top of a wall."""
    m.box("stone", at, size, rotation, bevel=0.03, grain=0)


def blocks(m, at, size, rotation=None):
    """Masonry with its corners a little worn."""
    m.box("masonry", at, size, rotation, bevel=0.025, grain=1)


def corbels(m, left, right, y, z, step=0.62):
    """Stones that carry what juts out above them, looking along +Z."""
    n = max(2, int(round((right - left) / step)))
    for x in np.linspace(left + step / 2, right - step / 2, n):
        for k, out in enumerate((0.13, 0.25, 0.36)):
            m.box("stone", (x, y + 0.15 * k, z + out / 2 - 0.05), (0.24, 0.155, out + 0.1), bevel=0.018)


def merlons(m, left, right, y, z, deep=0.42, wide=1.0, gap=0.72, tall=0.95):
    """The teeth of a wall, on a low parapet."""
    blocks(m, ((left + right) / 2, y + 0.35, z), (right - left, 0.7, deep))
    n = max(1, int(round((right - left + gap) / (wide + gap))))
    wide = (right - left + gap) / n - gap
    for i in range(n):
        x = left + wide / 2 + i * (wide + gap)
        blocks(m, (x, y + 0.7 + tall / 2 - 0.02, z), (wide, tall, deep))
        coping(m, (x, y + 0.7 + tall + 0.05, z), (wide + 0.10, 0.12, deep + 0.12))


def curtain(long, tall=3.5, thick=1.9):
    """A wall with its walk: the inner face is at z = 0, the teeth stand on the
    outer side. A thicker foot carries it."""
    m = mesh(91)
    left, right = -long / 2, long / 2
    blocks(m, (0, tall / 2, -thick / 2), (long, tall, thick))
    foot = [(0.16, 0.0), (0.16, 0.45), (0.0, 0.72)]
    for (z0, y0), (z1, y1) in zip(foot, foot[1:]):
        m.polygon("masonry", [(left, y0, z0), (right, y0, z0), (right, y1, z1), (left, y1, z1)])
    m.box("stone", (0, tall - 0.62, 0.02), (long, 0.13, 0.16), bevel=0.03, grain=0)
    n = int(long / 1.35)
    for i in range(n):
        coping(m, (left + (i + 0.5) * long / n, tall + 0.05, -0.32), (long / n - 0.012, 0.14, 0.86))
    m.box("cobbles", (0, tall + 0.02, -thick / 2 - 0.35), (long, 0.1, thick - 0.75), bevel=0.01, grain=0)
    merlons(m, left, right, tall, -thick + 0.21)
    return m


def cone_roof(m, r, y, rise, rows=15, around=44):
    """Shingles around a tower, row over row."""
    for i in range(rows):
        t, u = i / rows, (i + 1.35) / rows
        low, high = r * (1 - t), r * max(1 - u, 0)
        angle = np.linspace(0, 2 * np.pi, around * 2 + 1) + 0.07 * (i % 2)
        lift = 0.022 + 0.010 * (np.arange(len(angle)) % 2)
        ring = lambda q, h, out: np.column_stack([np.cos(angle) * (q + out), np.full(len(angle), h), -np.sin(angle) * (q + out)])
        rows_ = [ring(low, y + rise * t - 0.03, lift), ring(high, y + rise * min(u, 1), 0 * lift)]
        slope = unit(np.column_stack([np.cos(angle) * rise, np.full(len(angle), r), -np.sin(angle) * rise]))
        uv = lambda v: np.column_stack([angle * r, np.full(len(angle), v + 0.37 * i)])
        m.grid("shingles", rows_, [uv(0.0), uv(0.5)], normals=np.stack([slope, slope]))
        under = np.tile(-UP, (2, len(angle), 1))
        m.grid("shingles", [ring(low, y + rise * t - 0.045, 0 * lift - 0.05), rows_[0]], [uv(0.0), uv(0.05)], normals=under)
    m.lathe("timber", [(0.0, y + rise - 0.1), (r - 0.04, y - 0.06)], sides=around)  # seen from below
    m.lathe("iron", [(0.13, y + rise - 0.25), (0.05, y + rise + 0.1), (0.09, y + rise + 0.18), (0.02, y + rise + 0.32), (0.015, y + rise + 0.9), (0.0, y + rise + 0.95)], sides=12)


def loop_hole(m, at, rotation, tall=1.0):
    """A slit for archers in a frame of stone."""
    at = np.asarray(at, float)
    m.box("gap", at, (0.11, tall, 0.10), rotation, bevel=0.002)
    for s in (-1, 1):
        m.box("stone", at + rotation @ [s * 0.13, 0, 0], (0.16, tall + 0.1, 0.15), rotation, bevel=0.02, grain=1)
        m.box("stone", at + rotation @ [0, s * (tall / 2 + 0.09), 0], (0.46, 0.18, 0.17), rotation, bevel=0.02, grain=0)


def tower(r=2.3, tall=6.6, roof=True, looks=(0,)):
    """Round, wider at the foot and under its teeth. `looks`: the directions
    of its slits, degrees from +Z."""
    m = mesh(92)
    m.lathe("masonry", [(r + 0.38, 0.0), (r + 0.30, 0.5), (r, 1.6), (r, tall)], sides=48)
    m.lathe("stone", [(r, tall * 0.52), (r + 0.07, tall * 0.52 + 0.03), (r + 0.07, tall * 0.52 + 0.12), (r, tall * 0.52 + 0.16)], sides=48)
    out = r + 0.34
    for a in np.arange(0, 360, 360 / 24):
        way = turn(a)
        for k, reach in enumerate((0.13, 0.25, 0.36)):
            m.box("stone", way @ [0, tall - 0.42 + 0.15 * k, r + reach / 2 - 0.05], (0.24, 0.155, reach + 0.1), way, bevel=0.018)
    m.lathe("masonry", [(out, tall), (out, tall + 0.85), (out - 0.36, tall + 0.85), (out - 0.36, tall + 0.1), (0.0, tall + 0.1)], sides=48)
    m.lathe("stone", [(r - 0.1, tall - 0.01), (out + 0.03, tall - 0.01), (out + 0.03, tall + 0.09), (out, tall + 0.12)], sides=48)
    for a in np.arange(0, 360, 36):
        way = turn(a)
        blocks(m, way @ [0, tall + 1.25, out - 0.19], (0.92, 0.85, 0.40), way)
        coping(m, way @ [0, tall + 1.72, out - 0.19], (1.02, 0.12, 0.52), way)
    for a in looks:
        loop_hole(m, turn(a) @ [0, tall * 0.74, r - 0.02], turn(a))
        loop_hole(m, turn(a) @ [0, tall * 0.36, r - 0.02 + 0.03], turn(a))
    if roof:
        for a in np.arange(18, 360, 36):
            foot = turn(a) @ [0, 0, out - 0.42]
            m.beam("timber", foot + UP * (tall + 0.1), foot + UP * (tall + 2.45), 0.15, 0.15)
        m.lathe("timber", [(out - 0.62, tall + 2.36), (out - 0.32, tall + 2.36), (out - 0.32, tall + 2.54), (out - 0.62, tall + 2.54)], sides=40)
        cone_roof(m, out + 0.42, tall + 2.42, r * 1.75)
    return m


def arch(m, x, y, z, wide, tall, deep=0.3, thick=0.34):
    """Dressed stones around an opening with a round head; its foot is at
    `(x, y, z)`, `tall` goes up to the crown."""
    r = wide / 2
    spring = y + tall - r
    n = int(round((spring - y) / 0.36))
    for s in (-1, 1):
        for i in range(n):
            w = thick + 0.12 * (i % 2)
            m.box("stone", (x + s * (r + w / 2), y + (i + 0.5) * (spring - y) / n, z), (w, (spring - y) / n - 0.008, deep), bevel=0.02, grain=0)
    count = int(np.pi * (r + thick / 2) / 0.36) | 1
    for i in range(count):
        a = 180 * (i + 0.5) / count
        key = 0.09 if i == count // 2 else 0.0
        away = r + thick / 2 + key / 2
        m.box("stone", (x + away * np.cos(np.radians(a)), spring + away * np.sin(np.radians(a)), z + key / 3),
              (thick + key, np.pi * (r + thick / 2) / count - 0.008, deep), turn(a, "z"), bevel=0.02, grain=0)


def great_door(wide=2.6, tall=3.5):
    """Two leaves of oak with iron bands under an arch, a step before it."""
    m, r = mesh(93), wide / 2
    spring = tall - r
    boards = 14
    for i in range(boards):
        x = -r + (i + 0.5) * wide / boards
        top = spring + np.sqrt(max(r * r - (abs(x) - wide / boards / 2) ** 2, 0))
        m.box("timber", (x, top / 2, -0.03 - 0.006 * (i % 2)), (wide / boards - 0.008, top, 0.07), bevel=0.008, grain=1)
    m.box("gap", (0, spring / 2 + 0.6, 0.004), (0.018, spring + 1.2, 0.02), bevel=0.001)
    for s in (-1, 1):
        for y in (0.45, 1.35, 2.25):
            m.box("iron", (s * (r * 0.52), y, 0.022), (r * 0.94, 0.085, 0.022), bevel=0.005)
            for k in range(6):
                m.lathe("iron", [(0.024, 0.0), (0.018, 0.014), (0.0, 0.02)], (s * (0.14 + 0.2 * k), y, 0.032), 8, turn(90, "x"))
        ring = [(s * 0.2 + 0.085 * np.cos(a), 1.12 + 0.085 * np.sin(a), 0.055) for a in np.linspace(0, 2 * np.pi, 25)]
        m.tube("iron", ring, 0.011, 6, False)
    arch(m, 0, 0, 0.03, wide, tall)
    m.box("stone", (0, tall + 0.62, 0.02), (0.62, 0.62, 0.16), bevel=0.05)
    m.box("brass", (0, tall + 0.62, 0.11), (0.26, 0.26, 0.03), turn(45, "z"), bevel=0.01)
    return m


def round_window(m, x, y, z, wide=0.8, tall=1.7):
    """Two lights would be too many: one, with a round head and lead bars."""
    r = wide / 2
    head = [(x + r * np.cos(a), y + tall - r + r * np.sin(a), z) for a in np.linspace(0, np.pi, 13)]
    m.polygon("window dark", [(x - r, y, z), (x + r, y, z), *head])
    for dy in np.arange(0.3, tall - 0.1, 0.32):
        half = r if dy < tall - r else np.sqrt(max(r * r - (dy - tall + r) ** 2, 0))
        m.box("iron", (x, y + dy, z + 0.012), (2 * half, 0.022, 0.02), bevel=0.002)
    m.box("iron", (x, y + tall / 2, z + 0.012), (0.022, tall, 0.02), bevel=0.002)
    arch(m, x, y, z + 0.03, wide, tall, 0.22, 0.2)
    m.box("stone", (x, y - 0.08, z + 0.08), (wide + 0.6, 0.16, 0.34), bevel=0.03, grain=0)


def keep(wide=13.0, deep=9.0, tall=10.0):
    """The great house of the castle, its front at z = 0. The door comes
    apart, from `great_door`."""
    m = mesh(94)
    half = wide / 2
    blocks(m, (0, tall / 2, -deep / 2), (wide, tall, deep))
    for s in (-1, 1):
        for i in range(int(tall / 0.44)):
            m.box("stone", (s * (half - 0.2 - 0.07 * (i % 2)), 0.22 + i * 0.44, -0.16), (0.52 + 0.14 * (i % 2), 0.43, 0.42), bevel=0.025, grain=0)
        x = s * wide * 0.29
        blocks(m, (x, tall * 0.21, 0.18), (0.95, tall * 0.42, 0.5))
        m.box("stone", (x, tall * 0.42 + 0.12, 0.10), (1.05, 0.5, 0.46), turn(-34, "x"), bevel=0.03, grain=0)
    for y in (tall * 0.5, tall * 0.985):
        m.box("stone", (0, y, 0.02), (wide + 0.1, 0.16, 0.18), bevel=0.03, grain=0)
    for x in (-wide * 0.36, 0, wide * 0.36):
        round_window(m, x, tall * 0.58, 0.015)
    corbels(m, -half, half, tall - 0.3, 0.0)
    out = 0.32
    blocks(m, (0, tall + 0.3, -deep / 2), (wide + 2 * out, 0.34, deep + 2 * out))
    merlons(m, -half - out, half + out, tall + 0.4, out - 0.21)
    merlons(m, -half - out, half + out, tall + 0.4, -deep - out + 0.21)
    for s in (-1, 1):
        side = mesh(95)
        merlons(side, -deep / 2 - out, deep / 2 + out, tall + 0.4, 0)
        m.put(side, (s * (half + out - 0.21), 0, -deep / 2), turn(90 * s))
    roof = mesh(96)
    hip(roof, wide - 2.0, deep - 2.2, tall + 0.45, 3.4)
    m.put(roof, (0, 0, -deep / 2))
    return m


def hip(m, wide, deep, y, rise):
    """A roof of clay with four slopes around the origin."""
    x, z, top = wide / 2, deep / 2, (wide - deep) / 2
    blocks(m, (0, y + 0.2, 0), (wide - 0.5, 0.9, deep - 0.5))
    y += 0.6
    a, b, c, d = (-x, y, z), (x, y, z), (x, y, -z), (-x, y, -z)
    p, q = (-top, y + rise, 0), (top, y + rise, 0)
    for face in ((a, b, q, p), (c, d, p, q), (b, c, q), (d, a, p)):
        m.polygon("clay", face)
    m.polygon("timber", [a, d, c, b])
    # Rows of tiles cut to the slopes: columns of their own length.
    for low, right, long, slant in ((a, (1, 0, 0), wide, top), (c, (-1, 0, 0), wide, top), (b, (0, 0, -1), deep, 0.0), (d, (0, 0, 1), deep, 0.0)):
        right = np.array(right, float)
        inward = np.cross(UP, right)
        up = unit(inward * z + UP * rise) if slant else unit(inward * (x - top) + UP * rise)
        slope = np.hypot(z if slant else x - top, rise)
        n = int(long / 0.42)
        for i in range(n):
            edge = min(i, n - 1 - i) * long / n
            run = min(1.0, edge / ((long / 2 - slant) if slant else long / 2) + 0.06)
            tiles(m, np.array(low) + right * i * long / n - up * 0.14, right, up, long / n, slope * run, seed=i)
    ridge(m, p, q)
    for foot, head in ((a, p), (d, p), (b, q), (c, q)):
        ridge(m, foot, head, 2)


def standard(color, wide=1.25, tall=3.1):
    """A long banner that hangs from an iron bar, the wall behind it at
    z = 0; `color` names its cloth. On it a shield with a star."""
    m = mesh(97)
    m.tube("iron", [(-wide / 2 - 0.14, 0, 0.13), (wide / 2 + 0.14, 0, 0.13)], 0.018, 10)
    for s in (-1, 1):
        m.lathe("brass", [(0.0, -0.05), (0.04, 0.0), (0.0, 0.07)], (s * (wide / 2 + 0.16), 0, 0.13), 12, turn(-90 * s, "z"))
        m.tube("iron", [(s * wide * 0.36, 0, 0.13), (s * wide * 0.36, 0.05, 0.0)], 0.012, 6)
    depth = lambda x, y: 0.13 + 0.035 * np.sin(x * 9 + 0.8 + y) * (0.15 + y)
    xs, ys = np.linspace(-wide / 2, wide / 2, 25), np.linspace(0, 1, 20)
    low = lambda x: tall - 0.55 * abs(abs(x) - wide / 4) / (wide / 4)

    def sheet(material, x0, x1, y0, y1, push):
        a, b = np.linspace(x0, x1, 25), np.linspace(y0, y1, 20)
        m.grid(material, [[(x, -y * low(x), depth(x, y) + push) for x in a] for y in b], [[(x, -y * tall) for x in a] for y in b], flip=True)

    sheet(color, xs[0], xs[-1], ys[0], ys[-1], 0.0)
    for x0, x1 in ((-wide / 2 + 0.05, -wide / 2 + 0.11), (wide / 2 - 0.11, wide / 2 - 0.05)):
        sheet("gold cloth", x0, x1, 0.0, 0.985, 0.006)
    spot = lambda x, y, push: (x, -y, depth(x, y / tall) + push)
    half = lambda y: 0.31 * np.sqrt(np.clip(1 - (max(y - 0.95, 0) / 0.55) ** 2, 0, 1))
    rows = np.linspace(0.62, 1.5, 14)
    m.grid("gold cloth", [[spot(x, y, 0.012) for x in np.linspace(-half(y), half(y), 11)] for y in rows], np.zeros((14, 11, 2)), flip=True)
    star = [(0.23 * k * np.sin(a), 1.0 - 0.23 * k * np.cos(a)) for a, k in ((np.pi * i / 5, 1.0 if i % 2 == 0 else 0.42) for i in range(11))]
    m.grid(color, [[spot(x * t, 1.0 + (y - 1.0) * t, 0.024) for x, y in star] for t in (0.0, 0.33, 0.66, 1.0)], np.zeros((4, 11, 2)), normals=np.tile([0.0, 0, 1], (4, 11, 1)))
    return m


def dais(wide=5.0, deep=2.0, tall=0.3):
    """A low stage of stone slabs, its middle at the origin."""
    m = mesh(98)
    for i in range(5):
        for k in range(2):
            m.box("stone", (-wide / 2 + (i + 0.5) * wide / 5, tall / 2, -deep / 2 + (k + 0.5) * deep / 2), (wide / 5 - 0.008, tall, deep / 2 - 0.008), bevel=0.025, grain=0)
    return m


def disc(colors, r=0.9, rings=((0.0, 0.36), (0.40, 0.80), (0.84, 1.0))):
    """Slabs in a circle let into the ground, a finger's breadth above it;
    `colors` names the stone of each ring, from the middle."""
    m = mesh(99)
    y = 0.012
    for color, (inner, outer) in zip(colors, rings):
        n = max(1, int(round(2 * np.pi * r * outer / 0.5))) if inner else 1
        for i in range(n):
            a = 2 * np.pi * (np.array([i, i + 1]) / n) + (0.006 / max(inner * r, 0.2) * np.array([1, -1]) if n > 1 else 0)
            t = np.linspace(a[0], a[1], max(3, 48 // n + 1))
            circle = lambda k, h=y: np.column_stack([k * r * np.cos(t), np.full(len(t), h), -k * r * np.sin(t)])
            low, high = circle(max(inner, 1e-3)), circle(outer)
            up = np.tile(UP, (2, len(t), 1))
            m.grid(color, [high, low], [high[:, [0, 2]] + i * 0.37, low[:, [0, 2]] + i * 0.37], normals=up)
    return m


def slabs(low, high, inner, size=0.9):
    """A border of slabs around a court: from `low` to `high`, x and z, as wide
    as `inner`."""
    m = mesh(100)
    x0, z0, x1, z1 = *low, *high
    for a, b, along_x in (((x0, z0), (x1, z0 + inner), True), ((x0, z1 - inner), (x1, z1), True),
                          ((x0, z0 + inner), (x0 + inner, z1 - inner), False), ((x1 - inner, z0 + inner), (x1, z1 - inner), False)):
        long = (b[0] - a[0]) if along_x else (b[1] - a[1])
        n = int(round(long / size))
        cuts = np.linspace(0, long, n + 1)
        cuts[1:-1] += m.rng.uniform(-0.12, 0.12, n - 1)
        for c0, c1 in zip(cuts, cuts[1:]):
            wide = c1 - c0 - 0.012
            at, dims = ((a[0] + (c0 + c1) / 2, (a[1] + b[1]) / 2), (wide, inner - 0.012)) if along_x else (((a[0] + b[0]) / 2, a[1] + (c0 + c1) / 2), (inner - 0.012, wide))
            m.box("stone", (at[0], -0.05 + 0.014 + m.rng.uniform(0, 0.004), at[1]), (dims[0], 0.10, dims[1]), bevel=0.012, grain=0)
    return m


def torch():
    """An iron basket with embers on an arm, the wall behind it at z = 0.
    Returns the mesh and the place of the flame."""
    m = mesh(101)
    m.box("iron", (0, 0, 0.015), (0.10, 0.42, 0.03), bevel=0.008)
    m.tube("iron", [(0, -0.12, 0.02), (0, -0.10, 0.18), (0, 0.0, 0.30)], 0.016, 8)
    for y, r in ((0.0, 0.055), (0.12, 0.10), (0.24, 0.13)):
        m.tube("iron", [(r * np.cos(a), y, 0.30 + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 17)], 0.009, 6, False)
    for a in np.linspace(0, 2 * np.pi, 9)[:-1]:
        way = np.array([np.cos(a), 0, np.sin(a)])
        m.tube("iron", [np.array([0, y, 0.30]) + way * r for y, r in ((0.0, 0.055), (0.12, 0.10), (0.30, 0.14))], 0.008, 6)
    m.lathe("glow", [(0.0, 0.03), (0.075, 0.05), (0.10, 0.16), (0.05, 0.22), (0.0, 0.23)], (0, 0, 0.30), 10)
    m.lathe("glow", [(0.0, 0.18), (0.055, 0.24), (0.035, 0.36), (0.0, 0.50)], (0.01, 0, 0.30), 10)
    return m, np.array([0.0, 0.34, 0.30])


def spear_rack(wide=1.7):
    """Spears and shields on a wooden rack, before a wall at z = 0."""
    m, rng = mesh(102), np.random.default_rng(6)
    for x in (-wide / 2, wide / 2):
        m.beam("timber", (x, 0, 0.42), (x, 1.25, 0.16), 0.08, 0.08)
        m.beam("timber", (x, 0, 0.06), (x, 1.25, 0.12), 0.08, 0.08)
    for y, z in ((0.32, 0.38), (1.15, 0.22)):
        m.beam("timber", (-wide / 2 - 0.08, y, z), (wide / 2 + 0.08, y, z), 0.07, 0.07)
    for i in range(6):
        x = -wide / 2 + 0.17 + i * (wide - 0.34) / 5
        foot, head = np.array([x, 0.02, 0.50]), np.array([x + rng.normal(0, 0.03), 2.15 + rng.uniform(-0.05, 0.05), 0.06])
        m.tube("timber", [foot, head], 0.016, 8)
        way = unit(head - foot)
        tip = lambda t, w: head + way * t + np.array([w, 0, 0])
        m.lathe("alloy", [(0.022, -0.06), (0.024, 0.02), (0.045, 0.08), (0.022, 0.20), (0.0, 0.30)], head, 8, np.column_stack([np.cross(way, [0, 0, 1]), way, unit(np.cross(np.cross(way, [0, 0, 1]), way))]))
    return m


def shield(color, r=0.36):
    """A round one that leans: its back is at z = 0."""
    m = mesh(103)
    lie = turn(90, "x")
    m.lathe(color, [(r, 0.0), (r * 0.7, 0.045), (r * 0.3, 0.065), (0.0, 0.07)], (0, 0, 0), 32, lie)
    m.lathe("iron", [(r - 0.03, -0.01), (r + 0.012, -0.01), (r + 0.012, 0.02), (r - 0.03, 0.03)], (0, 0, 0), 32, lie)
    m.lathe("brass", [(0.10, 0.055), (0.095, 0.08), (0.05, 0.12), (0.0, 0.13)], (0, 0, 0), 20, lie)
    for a in np.arange(0, 360, 45):
        m.lathe("iron", [(0.018, 0.0), (0.0, 0.016)], turn(a, "z") @ [r * 0.78, 0, 0.036], 8, lie)
    return m


def ball(r=0.15):
    """Of leather, sewn from eight pieces."""
    m = mesh(104)
    for i in range(8):
        a = np.linspace(i, i + 1, 9) * np.pi / 4
        b = np.linspace(-np.pi / 2, np.pi / 2, 25)
        dent = 1 - 0.045 * np.exp(-((np.minimum(a - a[0], a[-1] - a) * np.cos(b)[:, None]) / 0.06) ** 2)
        points = np.stack([np.cos(b)[:, None] * np.cos(a) * dent, np.sin(b)[:, None] * dent, -np.cos(b)[:, None] * np.sin(a) * dent], -1) * r
        m.grid("ball light" if i % 2 else "ball dark", points, np.stack(np.broadcast_arrays(a * r, (b * r)[:, None]), -1))
    for s in (-1, 1):
        m.lathe("ball dark", [(0.032, 0.0), (0.026, 0.008), (0.0, 0.010)], (0, s * r * 0.975, 0), 16, turn(0 if s > 0 else 180, "x"))
    return m


def coin(r=0.23, thick=0.04):
    """Upright, a crown on both sides."""
    m = mesh(105)
    for s in (0, 180):
        half = mesh(106)
        half.lathe("gold", [(r, 0.0), (r, thick / 2 - 0.006), (r - 0.006, thick / 2), (r - 0.028, thick / 2), (r - 0.036, thick / 2 - 0.009), (0.0, thick / 2 - 0.009)], (0, 0, 0), 48, turn(90, "x"))
        crown = [(-0.11, -0.07), (0.11, -0.07), (0.125, 0.07), (0.065, 0.005), (0.0, 0.10), (-0.065, 0.005), (-0.125, 0.07)]
        z = thick / 2 - 0.001
        for piece in ((0, 1, 3, 5), (1, 2, 3), (3, 4, 5), (5, 6, 0)):
            half.polygon("gold", [(*crown[i], z) for i in piece], (0, 0, 1))
        for i in range(7):
            half.tube("gold", [(*crown[i], z - 0.002), (*crown[(i + 1) % 7], z - 0.002)], 0.006, 6)
        m.put(half, (0, 0, 0), turn(s))
    return m
