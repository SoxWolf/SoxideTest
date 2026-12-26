"""The machines of a scrapyard: a gantry crane with a magnet, conveyor belts,
a fan, a weightless separator; its fence, bays and containers."""
import numpy as np

from .junk import new
from .shapes import turn

CRANE_REACH = 9.0      # metres from the middle of the crane to a rail
BRIDGE = 7.6           # height of the trolley's rails
MAGNET_R = 0.72


def lattice(m, material, a, b, tall, wide, bays):
    """A girder of four bars with braces between them, from `a` to `b` along X."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    corner = lambda t, y, z: a + (b - a) * t + [0, y * tall / 2, z * wide / 2]
    for y in (-1, 1):
        for z in (-1, 1):
            m.beam(material, corner(0, y, z), corner(1, y, z), 0.11, 0.11, bevel=0.012)
    for i in range(bays):
        t, u = i / bays, (i + 1) / bays
        for z in (-1, 1):
            up = 1 if i % 2 else -1
            m.beam(material, corner(t, up, z), corner(u, -up, z), 0.05, 0.05, bevel=0.006)
        for y in (-1, 1):
            m.beam(material, corner(t, y, -1), corner(t, y, 1), 0.05, 0.05, bevel=0.006)


def gantry():
    """All that rolls along the rails, around their middle."""
    m, high = new(200), BRIDGE - 0.62
    for z in (-0.95, 0.95):
        lattice(m, "crane paint", (-CRANE_REACH - 0.5, high + 0.15, z), (CRANE_REACH + 0.5, high + 0.15, z), 0.7, 0.42, 18)
        m.box("iron dark", (0, BRIDGE - 0.05, z), (2 * CRANE_REACH + 0.6, 0.07, 0.06), bevel=0.01)
    for x in (-CRANE_REACH, CRANE_REACH):
        for z in (-1, 1):
            m.beam("crane paint", (x, 0.55, z * 2.1), (x, high - 0.15, z * 0.95), 0.30, 0.30, bevel=0.03)
            m.box("crane paint", (x, 0.42, z * 2.1), (0.42, 0.34, 1.0), bevel=0.04)
            for k in (-0.28, 0.28):
                m.lathe("iron dark", [(0, -0.09), (0.19, -0.09), (0.19, 0.05), (0.225, 0.055), (0.225, 0.09), (0, 0.09)], (x, 0.32, z * 2.1 + k), 24, turn(90, "z"))
        m.beam("crane paint", (x, 0.72, -2.1), (x, 0.72, 2.1), 0.22, 0.22, bevel=0.02)
        m.beam("crane paint", (x, 3.6, -1.55), (x, 3.6, 1.55), 0.18, 0.18, bevel=0.02)
        m.beam("crane paint", (x, 0.8, -2.0), (x, 3.55, 1.5), 0.10, 0.10, bevel=0.012)
        m.beam("crane paint", (x, high - 0.1, -1.3), (x, high - 0.1, 1.3), 0.26, 0.26, bevel=0.02)
    # The cabin, and the ladder up to it.
    x, z = -CRANE_REACH + 1.6, 0.0
    m.box("crane paint", (x, high - 2.15, z), (1.7, 0.12, 1.5), bevel=0.02)
    m.box("crane paint", (x, high - 0.35, z), (1.7, 0.12, 1.5), bevel=0.02)
    m.box("crane paint", (x, high - 1.80, z), (1.62, 0.62, 1.42), bevel=0.02)
    for a in (-0.78, 0.78):
        for b in (-0.68, 0.68):
            m.beam("crane paint", (x + a, high - 1.6, z + b), (x + a, high - 0.4, z + b), 0.08, 0.08, bevel=0.01)
    m.box("window", (x, high - 0.95, z), (1.50, 1.08, 1.30), bevel=0.02)
    for a in (-0.18, 0.18):
        m.beam("iron dark", (-CRANE_REACH + 0.25, 0.7, 0.5 + a), (-CRANE_REACH + 0.25, high, 0.5 + a), 0.035, 0.035, bevel=0.005)
    for i in range(18):
        m.beam("iron dark", (-CRANE_REACH + 0.25, 0.9 + 0.33 * i, 0.32), (-CRANE_REACH + 0.25, 0.9 + 0.33 * i, 0.68), 0.025, 0.025, bevel=0.004)
    # A lamp on each end of the bridge.
    for s in (-1, 1):
        m.box("iron dark", (s * 5.5, high - 0.28, 1.25), (0.42, 0.16, 0.24), turn(30, "x"), 0.02)
        m.box("floodlight", (s * 5.5, high - 0.37, 1.30), (0.36, 0.03, 0.18), turn(30, "x"), 0.005)
    return m


def rail(long=20.0):
    m = new(201)
    m.box("iron dark", (0, 0.04, 0), (0.18, 0.08, long), bevel=0.01, grain=2)
    m.box("steel", (0, 0.10, 0), (0.07, 0.05, long), bevel=0.01, grain=2)
    return m


def trolley():
    """The winch, on the rails of the bridge at 0."""
    m = new(202)
    for s in (-1, 1):
        m.box("crane paint", (s * 0.62, 0.16, 0), (0.14, 0.18, 2.1), bevel=0.02)
        for z in (-0.95, 0.95):
            m.lathe("iron dark", [(0, -0.04), (0.12, -0.04), (0.12, 0.04), (0, 0.04)], (s * 0.62, 0.10, z), 20, turn(90, "x"))
    m.box("crane paint", (0, 0.27, 0), (1.4, 0.06, 1.5), bevel=0.01)
    m.lathe("iron dark", [(0, -0.5), (0.30, -0.5), (0.30, -0.44), (0.20, -0.44), (0.20, 0.44), (0.30, 0.44), (0.30, 0.5), (0, 0.5)], (0, 0.60, 0), 32, turn(90, "x"))
    for i in range(16):
        m.lathe("steel", [(0.20, -0.02), (0.225, 0.0), (0.20, 0.02)], (0, 0.60, -0.36 + 0.048 * i), 24, turn(90, "x"))
    m.box("machine green", (0.52, 0.52, 0.0), (0.42, 0.44, 0.7), bevel=0.05)
    return m


def magnet(r=MAGNET_R):
    """The disc and its chains; its middle at 0, its hook 1.25 above."""
    m = new(203)
    m.lathe("rust blue", [(0, -0.17), (0.20, -0.17), (0.22, -0.15), (0.30, -0.15), (0.32, -0.17), (r - 0.14, -0.17), (r - 0.12, -0.15), (r - 0.08, -0.15), (r - 0.06, -0.17), (r, -0.17),
                          (r, 0.05), (r - 0.06, 0.12), (0.26, 0.17), (0.24, 0.28), (0, 0.28)], sides=48, crease=30)
    for i in range(12):
        spin = turn(30 * i)
        m.beam("rust blue", spin @ np.array([0.24, 0.20, 0]), spin @ np.array([r - 0.03, 0.08, 0]), 0.04, 0.10, bevel=0.008)
    hook = np.array([0, 1.25, 0])
    for i in range(3):
        foot = turn(120 * i + 30) @ np.array([0.50, 0.14, 0])
        links = 11
        for k in range(links):
            a, b = foot + (hook - foot) * k / links, foot + (hook - foot) * (k + 1) / links
            link(m, a, b, 90 * (k % 2))
    m.lathe("iron dark", [(0, 1.18), (0.07, 1.20), (0.09, 1.30), (0.06, 1.42), (0, 1.44)], sides=20)
    m.tube("rubber", [(0.10, 0.28, 0.05), (0.22, 0.7, 0.12), (0.12, 1.15, 0.07), (0.04, 1.42, 0.02)], 0.018, 8)
    return m


def link(m, a, b, roll, wide=0.028):
    way = np.asarray(b, float) - a
    long = np.linalg.norm(way)
    side = np.cross(way / long, [0, 0, 1])
    side /= np.linalg.norm(side)
    other = np.cross(way / long, side)
    side = side * np.cos(np.radians(roll)) + other * np.sin(np.radians(roll))
    middle, half = (np.asarray(a) + b) / 2, long / 2 + 0.008
    loop = [middle + way / long * half * np.sin(t) * 1.02 + side * wide * np.cos(t) for t in np.linspace(0, 2 * np.pi, 13)]
    m.tube("iron dark", loop, 0.009, 6, False)


def cable():
    """One metre, hanging from 0."""
    m = new(204)
    for z in (-0.05, 0.05):
        m.lathe("steel", [(0.011, -1.0), (0.011, 0.0)], (0, 0, z), 8)
    return m


# --- Belts ---------------------------------------------------------------------------

BELT_WIDE = 1.35


def belt_frame(long, tall, wide=BELT_WIDE):
    """Runs along X around 0; its belt is at `tall`."""
    m, h = new(205), long / 2
    for s in (-1, 1):
        z = s * (wide / 2 + 0.08)
        m.box("crane paint", (0, tall - 0.10, z), (long, 0.22, 0.07), bevel=0.015)
        m.box("sheet", (0, tall + 0.17, z + s * 0.02), (long, 0.34, 0.02), turn(s * -10, "x"), 0.004)
        for x in np.arange(-h + 0.5, h, 1.0):
            m.box("iron dark", (x, tall + 0.05, z + s * 0.045), (0.05, 0.40, 0.03), bevel=0.006)
    for x in np.linspace(-h + 0.5, h - 0.5, max(2, int(long / 2.6) + 1)):
        for s in (-1, 1):
            m.beam("crane paint", (x, 0, s * (wide / 2 + 0.12)), (x, tall - 0.2, s * (wide / 2 + 0.08)), 0.09, 0.09, bevel=0.012)
            m.box("iron dark", (x, 0.015, s * (wide / 2 + 0.12)), (0.24, 0.03, 0.24), bevel=0.006)
        m.beam("crane paint", (x, tall * 0.35, -wide / 2 - 0.1), (x, tall * 0.35, wide / 2 + 0.1), 0.06, 0.06, bevel=0.008)
    for x in np.arange(-h + 0.6, h - 0.3, 0.6):
        m.lathe("steel", [(0, -wide / 2), (0.045, -wide / 2), (0.045, wide / 2), (0, wide / 2)], (x, tall - 0.075, 0), 14, turn(90, "x"))
    m.box("machine green", (h - 0.45, tall - 0.35, wide / 2 + 0.38), (0.55, 0.36, 0.42), bevel=0.05)
    return m


def belt(long, wide=BELT_WIDE, r=0.13, thick=0.022):
    """The band itself, its upper side at 0. V counts the metres along it, so
    that a shader can make it run."""
    m, h = new(206), long / 2 - r
    a = np.linspace(-np.pi / 2, np.pi / 2, 9)
    ends = [(h + np.cos(t) * r, -r - thick / 2 + np.sin(t) * r) for t in a[::-1]] + [(-h - np.cos(t) * r, -r - thick / 2 + np.sin(t) * r) for t in a]
    line = np.array([(0.0, ends[0][1]), *ends, (0.0, ends[0][1])])
    line[:, 1] += thick / 2
    far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    rows = [[(x, y, wide / 2), (x, y, -wide / 2)] for x, y in line]
    uvs = [[(0, d), (wide, d)] for d in far]
    m.grid("belt", rows, uvs)
    outward = m.parts["belt"].normals[0]
    if outward[0][1] < 0:
        m = new(206)
        m.grid("belt", rows, uvs, flip=True)
    for s in (-1, 1):
        m.lathe("iron dark", [(0, -wide / 2), (r - 0.02, -wide / 2), (r - 0.02, wide / 2), (0, wide / 2)], (s * h, -r, 0), 20, turn(90, "x"))
    return m


def chute(wide=1.9, deep=2.0, tall=0.9):
    """A funnel of sheet metal; its lower edge at 0."""
    m = new(207)
    low, high = np.array([0.62, 0.62]), np.array([wide / 2, deep / 2])
    ring = lambda half, y, off=0.0: [(-half[0] - off, y, -half[1] - off), (half[0] + off, y, -half[1] - off), (half[0] + off, y, half[1] + off), (-half[0] - off, y, half[1] + off)]
    a, b = ring(low, 0), ring(high, tall)
    c, d = ring(low, 0, 0.03), ring(high, tall, 0.03)
    for i in range(4):
        j = (i + 1) % 4
        m.polygon("sheet", [a[i], a[j], b[j], b[i]])
        m.polygon("sheet", [c[j], c[i], d[i], d[j]])
        m.beam("crane paint", d[i], d[j], 0.09, 0.09, bevel=0.012)
        m.beam("crane paint", c[i], d[i], 0.05, 0.05, bevel=0.008)
    return m


# --- The fan ----------------------------------------------------------------------------

def fan_frame(r=1.15):
    """Blows along +X; its axle at 0, its feet at -1.55."""
    m, long = new(208), 0.34
    m.lathe("crane paint", [(r + 0.12, -long), (r + 0.16, -long), (r + 0.16, long), (r + 0.12, long), (r + 0.03, long * 0.3), (r + 0.03, -long * 0.3), (r + 0.12, -long)], (0, 0, 0), 48, turn(-90, "z"), crease=30)
    for k in range(1, 6):
        c = r * k / 5.2
        m.tube("frame metal", [(long, np.cos(t) * c, np.sin(t) * c) for t in np.linspace(0, 2 * np.pi, 41)], 0.007, 5, False)
    for i in range(12):
        t = np.pi * i / 6
        m.beam("frame metal", (long, 0, 0), (long, np.cos(t) * (r + 0.13), np.sin(t) * (r + 0.13)), 0.014, 0.014, bevel=0.002)
    m.beam("iron dark", (-long * 0.6, -r - 0.1, 0), (-long * 0.6, r + 0.1, 0), 0.14, 0.05, bevel=0.01)
    m.lathe("machine green", [(0, -0.24), (0.20, -0.24), (0.22, -0.2), (0.22, 0.1), (0, 0.1)], (-long * 0.8, 0, 0), 24, turn(-90, "z"))
    for s in (-1, 1):
        for x in (-0.55, 0.55):
            m.beam("crane paint", (x, -1.53, s * 0.95), (0, -0.55, s * (r + 0.10)), 0.09, 0.09, bevel=0.01)
        m.beam("crane paint", (-0.75, -1.5, s * 0.95), (0.75, -1.5, s * 0.95), 0.12, 0.10, bevel=0.015)
    return m


def fan_blades(r=1.15, count=6):
    m = new(209)
    for i in range(count):
        t = np.linspace(0.16, r - 0.04, 9)
        lead, pitch = 0.16 + 0.10 * t, np.radians(52 - 26 * t / r)
        rows = np.array([[(np.sin(p) * w * s, q, np.cos(p) * w * s) for s in np.linspace(-1, 1, 5)] for q, w, p in zip(t, lead, pitch)])
        spin = turn(360 * i / count, "x")
        for flip, off in ((False, 0.006), (True, -0.006)):
            m.grid("alloy", rows @ spin.T + [off, 0, 0], np.zeros((9, 5, 2)), flip=flip)
    m.lathe("rust red", [(0, -0.12), (0.17, -0.12), (0.18, 0.0), (0.14, 0.10), (0.05, 0.15), (0, 0.155)], (0, 0, 0), 28, turn(-90, "z"))
    return m


# --- The separator without weight ---------------------------------------------------------

def separator(r=2.7, tall=6.2):
    """A round floor, three bent masts, a ring on top. Things float inside."""
    m = new(210)
    m.lathe("machine grey", [(r + 0.55, 0.0), (r + 0.50, 0.22), (r + 0.25, 0.34), (r + 0.10, 0.34), (r + 0.04, 0.26), (0.0, 0.26)], sides=72, crease=25)
    for q in (0.9, 1.7, 2.45):
        m.lathe("coil glow", [(q - 0.035, 0.262), (q - 0.03, 0.275), (q + 0.03, 0.275), (q + 0.035, 0.262)], sides=72)
    for i in range(24):
        spin = turn(15 * i + 7.5)
        m.box("iron dark", spin @ np.array([r + 0.37, 0.30, 0]), (0.16, 0.07, 0.22), spin, 0.015)
    for i in range(3):
        spin = turn(120 * i + 30)
        line = np.array([(r + 0.35, 0.2, 0), (r + 0.75, 1.6, 0), (r + 0.85, 3.1, 0), (r + 0.75, 4.6, 0), (r + 0.18, tall, 0)])
        t = np.linspace(0, 4, 25)
        bow = np.column_stack([np.polyval(np.polyfit(range(5), line[:, k], 4), t) for k in range(3)])
        m.tube("machine grey", bow @ spin.T, [0.20 - 0.05 * abs(k - 12) / 12 for k in range(25)], 14)
        inner = bow - [0.17, 0, 0]
        m.tube("coil glow", inner[3:-3] @ spin.T, 0.035, 8)
        for k in (5, 12, 19):
            m.tube("iron dark", [bow[k - 1] @ spin.T, bow[k + 1] @ spin.T], 0.225, 14)
    around = np.linspace(0, 2 * np.pi, 73)
    ring = lambda q, y: [(np.cos(t) * q, y, np.sin(t) * q) for t in around]
    m.tube("machine grey", ring(r + 0.15, tall), 0.22, 14, False)
    m.tube("coil glow", ring(r - 0.09, tall), 0.05, 8, False)
    for i in range(18):
        spin = turn(20 * i)
        m.lathe("copper", [(0.225, -0.13), (0.27, -0.10), (0.27, 0.10), (0.225, 0.13)], spin @ np.array([r + 0.15, tall, 0]), 20, spin @ turn(90, "x"))
    return m


# --- Around it -------------------------------------------------------------------------------

def sheet_fence(long=4.0, tall=2.6, seed=0):
    """Corrugated sheets of different age on posts; stands on 0, faces +Z."""
    m, rng = new(211 + seed), np.random.default_rng(seed)
    x, colors = -long / 2, ["sheet", "rust blue", "rust green", "sheet", "rust cream"]
    while x < long / 2 - 0.01:
        wide = min(1.0, long / 2 - x)
        waves = np.linspace(0, wide, int(round(wide / 0.0192)) + 1)
        z = 0.018 * np.sin(waves / 0.0769 * 2 * np.pi)
        top, lean = tall + rng.uniform(-0.12, 0.12), rng.uniform(-0.02, 0.02)
        rows = np.array([[(x + w + lean * y, y, d + 0.02 * (k % 2)) for w, d in zip(waves, z)] for k, y in enumerate((0.03, top))])
        uvs = [[(w, y) for w in waves] for y in (0.0, top)]
        slope = np.cos(waves / 0.0769 * 2 * np.pi) * 0.018 / 0.0769 * 2 * np.pi
        normals = np.tile(np.column_stack([-slope, 0 * slope, 1 + 0 * slope]), (2, 1, 1))
        name = colors[rng.integers(len(colors))]
        m.grid(name, rows, uvs, normals=normals)
        m.grid(name, rows - [0, 0, 0.004], uvs, normals=-normals, flip=True)
        x += wide
    for y in (0.5, tall - 0.5):
        m.box("timber", (0, y, -0.07), (long, 0.09, 0.06), bevel=0.008)
    for e in (-1, 1):
        m.box("timber", (e * (long / 2 - 0.06), tall / 2, -0.15), (0.12, tall, 0.12), bevel=0.012)
    return m


def block_wall(columns, rows, seed=0):
    """Big blocks of concrete with studs, 0.8 x 0.4 m each, along X from 0."""
    m, rng = new(220 + seed), np.random.default_rng(seed)
    for r in range(rows):
        for c in range(columns):
            shift = 0.4 * (r % 2)
            at = np.array([0.4 + 0.8 * c + shift * 0, 0.2 + 0.4 * r, 0]) + [rng.normal(0, 0.006), 0, rng.normal(0, 0.008)]
            m.box("floor concrete", at, (0.79, 0.395, 0.62), bevel=0.022)
            if r == rows - 1:
                for x in (-0.2, 0.2):
                    m.lathe("floor concrete", [(0.11, 0.0), (0.095, 0.075), (0.0, 0.08)], at + [x, 0.195, 0], 20)
    return m


def container(long=6.06, wide=2.44, tall=2.59, material="rust green"):
    """A shipping container; stands on 0, its doors at +X."""
    m, h = new(230), long / 2
    deep = lambda t: np.clip(1.9 * np.abs(((t / 0.278) % 1) * 4 - 2) - 1.4, -1, 1) * 0.018
    for side in (-1, 1):
        t = np.arange(0.12, long - 0.12, 0.0174)
        rows = np.array([[(x - h, y, side * (wide / 2 - 0.035 + deep(x))) for x in t] for y in (0.15, tall - 0.12)])
        slope = np.gradient(deep(t), t)
        normals = np.tile(np.column_stack([-slope, 0 * t, 0 * t + 1]) * [1, 1, 1], (2, 1, 1)) * [1, 1, side]
        m.grid(material, rows, [[(x, y) for x in t] for y in (0.15, tall)], normals=normals, flip=side < 0)
        for y in (0.08, tall - 0.06):
            m.box(material, (0, y, side * (wide / 2 - 0.05)), (long, 0.15, 0.10), bevel=0.01)
        for x in (-h + 0.07, h - 0.07):
            m.box(material, (x, tall / 2, side * (wide / 2 - 0.07)), (0.14, tall, 0.14), bevel=0.012)
    m.box(material, (0, tall - 0.05, 0), (long - 0.1, 0.05, wide - 0.1), bevel=0.0)
    m.box(material, (-h + 0.05, tall / 2, 0), (0.05, tall - 0.1, wide - 0.1), bevel=0.0)
    for z in (-0.59, 0.59):
        m.box(material, (h - 0.05, tall / 2, z), (0.06, tall - 0.25, 1.13), bevel=0.012)
        for k in (-0.3, 0.3):
            m.tube("alloy", [(h + 0.01, 0.12, z + k), (h + 0.01, tall - 0.1, z + k)], 0.018, 8)
            m.box("alloy", (h + 0.02, 1.15, z + k + 0.1), (0.02, 0.05, 0.26), bevel=0.005)
    return m


def scaffold(wide=2.8, tall=3.3, deep=0.9):
    """A frame of tubes that holds a sheet at its top bar."""
    m, h = new(240), wide / 2
    for s in (-1, 1):
        m.tube("frame metal", [(s * h, 0, 0), (s * h, tall, 0)], 0.028, 12)
        for z in (-deep, deep):
            m.tube("frame metal", [(s * h, 1.5, 0), (s * h, 0.02, z)], 0.024, 10)
        m.tube("frame metal", [(s * h, 0.03, -deep), (s * h, 0.03, deep)], 0.024, 10)
        for y in (0.1, 1.5, tall - 0.05):
            m.box("iron dark", (s * h, y, 0), (0.09, 0.09, 0.09), bevel=0.012)
    m.tube("frame metal", [(-h - 0.12, tall - 0.05, 0), (h + 0.12, tall - 0.05, 0)], 0.028, 12)
    return m
