"""A temple of the old kings in a gorge: carved terrace, columns, winged
bulls, a gate cut into the rock. All of it is shape, down to the curls of a
beard, so every piece has hundreds of thousands of triangles."""
import numpy as np

from . import nature, relief, sculpt
from .creature import Flesh, Rig
from .sculpt import block, bump, carve, curls, edged, grain, worn, wrapped
from .shapes import Mesh, turn
from .skin import surface
from .surfaces import smooth
from .village import SIZES

PANEL = (4.0, 2.2, 0.6)
SLAB = (4.0, 0.35, 4.0)
COLUMN = 9.0  # metres to the top of the block it carries
RADIUS = 0.52
STONE = "sandstone"


def sheet(material, points, uvs, closed=False, flip=False):
    m = Mesh(SIZES)
    m.grid(material, points, uvs, closed=closed, flip=flip)
    return m


# --- The terrace -------------------------------------------------------------

PROCESSIONS = {
    "guards": lambda: [(0.42 + 0.64 * i, 1.0, relief.guard()) for i in range(6)],
    "gifts": lambda: [(0.20, 1.0, "cypress"), (1.32, 0.98, relief.bull()), (2.46, 1.0, "cypress"), (3.25, 1.12, relief.ram())],
    "horses": lambda: [(0.20, 1.0, "cypress"), (1.32, 0.98, relief.horse()), (2.46, 1.0, "cypress"), (2.98, 1.0, relief.guard()), (3.58, 1.0, relief.guard())],
}


def panel(name, step=0.0066, seed=1):
    """A block of the terrace, its picture towards +Z; its lower left front
    corner is the origin."""
    wide, tall, deep = PANEL
    nx, ny = int(wide / step), int(tall / step)
    x, y = np.meshgrid(np.linspace(0, wide, nx), np.linspace(0, tall, ny))
    h = relief.procession(x, y, wide, tall, PROCESSIONS[name]())
    p = np.stack([x, y, 0 * x], -1)
    gone = worn(p * (1, 1, 1) + seed * 7.7, seed, 0.050, 0.7) * (0.35 + 0.65 * smooth(grain(p, 1.6, 2, seed + 9), -0.1, 0.6))
    gone += 0.8 * edged(np.stack([x - wide / 2, y - tall / 2, 0 * x + 0.3], -1), (wide, tall, 0.6), 0.05, seed)
    # Rain wears down what stands out most.
    h = h * (1 - 0.35 * smooth(grain(p, 0.9, 3, seed + 4), 0.1, 0.7)) - gone
    front = np.stack([x, y, h], -1)
    m = sheet(STONE, front, np.stack([x + seed, -y], -1))
    rim = lambda line, out: np.stack([line, line * (1, 1, 0) - (0, 0, deep)])
    for line, flip in ((front[-1], False), (front[0], True), (front[:, 0], False), (front[:, -1], True)):
        rows = rim(line, None)
        along = np.linalg.norm(line - line[0], axis=1)
        uvs = np.stack([np.stack([along, 0 * along], -1), np.stack([along, 0 * along + deep], -1)])
        m.grid(STONE, rows, uvs, flip=flip)
    return m


def plain(size, step, seed, wear=0.05, rough=0.025):
    """A squared block that time has been at, around the origin."""
    m = block(STONE, size, step)
    return carve(m, lambda p, n: worn(p + seed * 3.1, seed, rough, 0.45) + edged(p, size, wear, seed + 5))


def paving(seed=1, step=0.017):
    """Flagstones on a slab: joints, cracks, corners that sank."""
    size = SLAB
    rng = np.random.default_rng(seed)
    rows = np.array([-2.0, -0.75, 0.55, 2.0])
    cuts = [np.array([-2.0, *np.sort(rng.uniform(-1.1, 1.1, 1)), 2.0]) for _ in range(3)]
    tilt = rng.normal(0, 0.010, (3, 3, 2))
    drop = rng.uniform(0, 0.022, (3, 3))

    def gone(p, n):
        x, z = p[:, 0], p[:, 2]
        out, top = 0.6 * edged(p, size, 0.05, seed), n[:, 1] > 0.5
        r = np.clip(np.searchsorted(rows, z) - 1, 0, 2)
        dz = np.minimum(z - rows[r], rows[r + 1] - z)
        joint = np.full(len(p), 9.0)
        for k in range(3):
            mine = r == k
            c = np.clip(np.searchsorted(cuts[k], x) - 1, 0, 1)
            dx = np.minimum(x - cuts[k][c], cuts[k][c + 1] - x)
            joint = np.where(mine, np.minimum(dx, dz), joint)
            sunk = drop[k][c] + tilt[k][c][:, 0] * (x - cuts[k][c]) + tilt[k][c][:, 1] * z
            out = np.where(mine & top, out + np.maximum(sunk, 0), out)
        crack = np.abs(grain(p * (1, 0, 1) + seed * 5, 1.3, 5, seed + 3))
        wide = smooth(grain(p * (1, 0, 1), 1.8, 2, seed + 4), 0.0, 0.5)
        out += top * (0.040 * np.exp(-(np.maximum(joint, 0) / 0.022) ** 2) + 0.030 * wide * np.exp(-(crack / 0.012) ** 2))
        return out + worn(p + seed, seed + 6, 0.022, 0.35)
    m = block(STONE, size, step)
    # Only its top is seen up close: the other sides are coarse.
    return carve(m, gone)


# --- Columns -------------------------------------------------------------------

def turned(profile, y0, y1, around, step, top=None):
    """Points of a round thing whose radius is `profile(angle, height)`."""
    a = np.linspace(0, 2 * np.pi, around + 1)
    y = np.linspace(y0, y1, int((y1 - y0) / step) + 1)
    a, y = np.meshgrid(a, y)
    if top is not None:
        # Broken: the rows end at another height all around.
        y = y0 + (y - y0) / (y1 - y0) * (np.minimum(top(a), y1) - y0)
    a[:, -1] = a[:, 0]
    r = profile(a, y)
    points = np.stack([r * np.cos(a), y, -r * np.sin(a)], -1)
    uvs = np.stack([np.linspace(0, 2 * np.pi * RADIUS, around + 1)[None] + 0 * y, -y], -1)
    return points, uvs


def cap(edge, height, rings=26):
    """Closes a ring of points towards its middle at `height(x, z)`."""
    t = np.linspace(1, 0.004, rings)[:, None, None]
    middle = edge.mean(0)
    p = middle + (edge[None] - middle) * t
    p[1:, :, 1] = height(p[1:, :, 0], p[1:, :, 2]) * smooth(1 - t[1:, :, 0], 0, 0.15) + edge[None, :, 1] * (1 - smooth(1 - t[1:, :, 0], 0, 0.15))
    p[:, -1] = p[:, 0]
    return p


def shaft(a, y, foot=0.95, head=6.4):
    """Bell with hanging leaves, a ring, the fluted shaft, a crown of palm."""
    t = np.clip((y - foot) / (head - foot), 0, 1)
    flute = np.abs(np.sin(a * 18)) ** 0.7
    r = RADIUS * (1 - 0.14 * t) * (1 - 0.055 * (1 - flute) * smooth(y, foot + 0.10, foot + 0.2) * smooth(-y, -head + 0.05, -head + 0.15))
    bell = np.clip(y / 0.78, 0, 1)
    leaf = np.abs(((a * 10 / np.pi) % 1) - 0.5) * 2
    leaves = 0.035 * bump(leaf, 1.0) * smooth(bell, 0.12, 0.2) * smooth(-bell, -0.98, -0.8) + 0.018 * bump(leaf, 0.2) * smooth(bell, 0.2, 0.5) * smooth(-bell, -0.95, -0.7)
    base = 0.86 - 0.28 * smooth(bell, 0.15, 1.0) + leaves
    base = np.where(y < 0.12, 0.90, base)
    ring = RADIUS + 0.085 * bump(y - 0.865, 0.075)
    r = np.where(y < 0.79, base, np.where(y < foot, np.maximum(ring, RADIUS), r))
    # The crown: two rows of fronds that lean out.
    c = np.clip((y - head) / 1.55, 0, 1)
    frond = np.abs(((a * 8 / np.pi) % 1) - 0.5) * 2
    ribs = 0.012 * np.sin(a * 96) * (frond < 0.8)
    low = 0.46 + 0.10 * smooth(c, 0, 0.42) ** 2 + 0.05 * bump(frond, 1.0) + ribs
    frond2 = np.abs(((a * 8 / np.pi + 0.5) % 1) - 0.5) * 2
    high = 0.45 + 0.42 * smooth(c, 0.30, 1.0) ** 1.6 + 0.07 * bump(frond2, 1.0) * smooth(c, 0.35, 0.8) + ribs
    crown = np.where(c < 0.43, low, high)
    collar = 0.47 + 0.06 * bump(y - head - 0.05, 0.06)
    return np.where(y < head, r, np.where(y < head + 0.12, collar, crown))


def drums(p, seed):
    """The joints between the stones a shaft is made of."""
    y = p[:, 1]
    out = np.zeros(len(p))
    for at in (0.95, 2.55, 4.05, 5.30, 6.40):
        out += 0.022 * np.exp(-((y - at - 0.012 * grain(p, 0.4, 2, seed)) / 0.011) ** 2) + 0.05 * np.exp(-np.abs(y - at) / 0.03) * smooth(grain(p, 0.35, 3, seed + 2), 0.2, 0.7)
    return out


def column(broken=None, seed=1, around=432, step=0.020):
    """Its foot around the origin. `broken`: the height where it ends."""
    end = broken + 0.5 if broken else 7.95
    uneven = lambda x, z: broken + 0.45 * grain(np.stack([x + seed, 0 * x, z], -1), 0.9, 4, seed + 7) + 0.35 * x
    rim = (lambda a: uneven(RADIUS * np.cos(a), -RADIUS * np.sin(a))) if broken else None
    points, uvs = turned(shaft, 0.0, end, around, step, rim)
    m = sheet(STONE, points, uvs, closed=True)
    top = cap(points[-1], uneven if broken else lambda x, z: 0 * x + end)
    m.grid(STONE, top, top[..., [0, 2]], closed=True)
    if not broken:
        m.put(block(STONE, (1.75, 0.42, 1.75), 0.022), (0, end + 0.21, 0))
        m.put(block(STONE, (1.35, 0.63, 1.35), 0.022), (0, end + 0.42 + 0.315, 0))

    def gone(p, n):
        out = worn(p + seed * 11, seed, 0.055, 0.55) + drums(p, seed)
        return out + 0.5 * edged(p - (0, end + 0.21, 0), (1.75, 0.42, 1.75), 0.05, seed) * (p[:, 1] > end - 0.02)
    return carve(m, gone)


def drum(seed=3, long=1.45, around=360, step=0.018):
    """A stone of a fallen shaft, lying along X, its middle the origin."""
    inside = lambda a, y: shaft(a, y + 2.4)
    points, uvs = turned(inside, 0.0, long, around, step)
    m = sheet(STONE, points, uvs, closed=True)
    for edge, height, flip in ((points[-1], long, False), (points[0], 0.0, True)):
        end = cap(edge, lambda x, z: 0 * x + height)
        m.grid(STONE, end, end[..., [0, 2]], closed=True, flip=flip)
    lying = Mesh()
    lying.put(m, turn(90, "z") @ np.array([0, -long / 2, 0]), turn(90, "z"))
    return carve(lying, lambda p, n: worn(p + seed * 9, seed, 0.075, 0.5) + 1.2 * edged(np.stack([p[:, 0], np.hypot(p[:, 1], p[:, 2]), 0 * p[:, 0]], 1), (long, 2 * RADIUS, 9), 0.06, seed))


# --- Winged bulls ----------------------------------------------------------------

def guardian(cell=0.0125, seed=5):
    """A bull that stands, 2.9 m to the crown, looking along +Z, on a base of
    2.9 by 1.1 m around the origin."""
    rig = Rig("bull")
    rig.bone("root", None, (0, 0, 0), (0, 1, 0))
    f = Flesh(rig, 0.16)
    limb = lambda *a, **k: f.limb("root", *a, **k)
    limb((0, 1.52, 0.42), (0, 1.48, -0.10), 0.44, 0.39, 0.86)
    limb((0, 1.48, -0.10), (0, 1.52, -0.68), 0.39, 0.40, 0.88)
    limb((0, 1.62, 0.50), (0, 2.12, 0.74), 0.38, 0.27, 0.86)
    limb((0, 2.22, 0.74), (0, 2.16, 0.98), 0.235, 0.185, 0.92, melt=0.06)
    limb((0, 2.12, 1.00), (0, 1.99, 1.21), 0.165, 0.125, 1.05, melt=0.06)
    limb((0, 1.96, 1.24), (0, 1.94, 1.27), 0.120, 0.105, 1.15, melt=0.04)
    for s in (-1, 1):
        limb((0.23 * s, 1.30, 0.58), (0.24 * s, 0.80, 0.60), 0.215, 0.125, melt=0.12)
        limb((0.24 * s, 0.80, 0.60), (0.24 * s, 0.24, 0.58), 0.118, 0.080, melt=0.04)
        limb((0.24 * s, 0.24, 0.58), (0.24 * s, 0.06, 0.64), 0.090, 0.125, melt=0.03)
        limb((0.22 * s, 1.36, -0.74), (0.24 * s, 0.92, -0.62), 0.30, 0.165, melt=0.12)
        limb((0.24 * s, 0.92, -0.62), (0.24 * s, 0.66, -0.88), 0.140, 0.100, melt=0.05)
        limb((0.24 * s, 0.66, -0.88), (0.24 * s, 0.24, -0.82), 0.098, 0.080, melt=0.04)
        limb((0.24 * s, 0.24, -0.82), (0.24 * s, 0.06, -0.76), 0.090, 0.125, melt=0.03)
        limb((0.20 * s, 2.30, 0.80), (0.42 * s, 2.34, 0.76), 0.060, 0.030, melt=0.03)
        horn = [(0.12, 2.38, 0.88), (0.25, 2.46, 0.92), (0.33, 2.60, 0.97), (0.29, 2.78, 0.99)]
        for a, b, ra, rb in zip(horn, horn[1:], (0.066, 0.058, 0.042), (0.058, 0.042, 0.012)):
            limb(np.multiply(a, (s, 1, 1)), np.multiply(b, (s, 1, 1)), ra, rb, melt=0.015)
        limb((0.135 * s, 2.225, 1.045), (0.137 * s, 2.222, 1.055), 0.036, 0.034, melt=0.012)
        limb((0.125 * s, 2.275, 1.01), (0.12 * s, 2.268, 1.09), 0.022, 0.018, melt=0.015)
        limb((0.055 * s, 2.02, 1.335), (0.07 * s, 1.99, 1.325), 0.022, 0.018, melt=0.02)
    limb((0, 1.76, -1.02), (0, 1.50, -1.16), 0.055, 0.050, melt=0.05)
    limb((0, 1.50, -1.16), (0, 0.70, -1.17), 0.050, 0.050, melt=0.03)
    limb((0, 0.70, -1.17), (0, 0.45, -1.14), 0.085, 0.045, melt=0.03)
    base = lambda p: np.max(np.abs(p - (0, -0.14, 0.02)) - (0.52, 0.16, 1.40), axis=-1)

    def wing(p):
        """Where on the wing: along the feathers, across them, and how far in."""
        y, z = p[..., 1] - 1.52, 0.55 - p[..., 2]
        a = 0.52
        u, v = z * np.cos(a) + y * np.sin(a), y * np.cos(a) - z * np.sin(a)
        curve = 0.30 * (u / 1.9) ** 2
        v = v - curve
        half = 0.40 * np.sin(np.pi * np.clip(0.16 + 0.80 * u / 2.0, 0, 1)) ** 0.7
        return u, v, np.minimum(np.minimum(half - np.abs(v), u + 0.15), 2.0 - u + 0.4 * v)

    def field(p):
        d = f.field(p)
        _, _, inside = wing(p)
        out = np.abs(np.abs(p[..., 0]) - (0.42 - 0.05 * np.clip(p[..., 1] - 1.6, 0, 2))) - 0.055
        w = np.maximum(out, -inside * 0.8)
        h = np.clip(0.06 - np.abs(d - w), 0, None) / 0.06
        return np.minimum(np.minimum(d, w) - h * h * 0.015, base(p))
    points, _, faces = surface(field, (-0.62, -0.32, -1.46), (0.62, 3.40, 1.50), cell)

    def gone(p, n):
        x, y, z = p.T
        d = f.field(p)
        u, v, inside = wing(p)
        feather = (inside > 0.01) & (np.abs(x) > 0.33) & (np.abs(n[:, 0]) > 0.4)
        # Three rows: scales at the shoulder, then longer and longer ones.
        scales = 0.016 * curls(u, v, 0.105)
        row = np.abs(((v * 9.5) % 1) - 0.5) * 2
        long = 0.022 * bump(row, 1.0) + 0.006 * np.sin(260 * (u + 0.5 * row * 0.1)) * (row > 0.12)
        steps = 0.018 * (smooth(u, 0.78, 0.80) - smooth(u, 1.28, 1.30))
        out = np.where(feather, -np.where(u < 0.55, scales, long + steps), 0.0)
        mane = (y > 1.18 + 0.55 * np.clip(0.75 - z, 0, 1)) & (z > 0.36) & (z < 0.93) & (y < 2.46) & (d < 0.05) & ~feather
        around = np.arctan2(x, z - 0.35) * 0.55
        out = np.where(mane & (y - 2.02 < 1.3 * (0.93 - z)), -0.030 * curls(around, y, 0.098), out)
        poll = (z >= 0.86) & (z < 1.12) & (y > 2.30) & (np.abs(x) < 0.12)
        out = np.where(poll, -0.022 * curls(x, z, 0.065), out)
        tuft = (z < -1.05) & (y < 0.80) & (y > 0.2)
        out = np.where(tuft, -0.012 * np.sin(np.arctan2(x, z + 1.16) * 9 + 14 * y), out)
        return out + worn(p + seed, seed, 0.034, 0.5) + 0.8 * edged(p - (0, -0.14, 0.02), (1.04, 0.32, 2.80), 0.05, seed) * (y < 0.03)
    return carve(wrapped(STONE, points, faces), gone)


# --- The gate --------------------------------------------------------------------

def gate(step=0.030, seed=8):
    """A door 2.6 by 5.6 m with stepped jambs under a flaring cornice, its sill
    at the origin, to stand against the rock; looks along +Z."""
    m = Mesh(SIZES)
    for s in (-1, 1):
        block(STONE, (1.05, 6.4, 1.3), step, m, (s * 1.95, 3.2, 0))
        block(STONE, (0.28, 5.85, 0.9), step, m, (s * 1.32, 2.925, -0.1))
    block(STONE, (2.9, 0.8, 1.3), step, m, (0, 6.0, 0))
    block(STONE, (2.4, 0.3, 0.9), step, m, (0, 5.72, -0.1))
    block(STONE, (5.4, 1.35, 1.7), step, m, (0, 7.05, 0))
    block(STONE, (5.9, 0.28, 2.1), step, m, (0, 7.86, 0.05))

    def gone(p, n):
        x, y, z = p.T
        front = n[:, 2] > 0.6
        # Rosettes down the jambs and over the door.
        out = np.zeros(len(p))
        jamb = front & (y < 6.4) & (np.abs(x) > 1.46) & (z > 0.5)
        out -= jamb * 0.05 * relief.rosette((np.abs(x) - 1.95), ((y / 0.64) % 1 - 0.5) * 0.64, 0.27)
        rail = np.abs(np.abs(x) - 1.95)
        out -= jamb * 0.045 * smooth(rail, 0.36, 0.375) * smooth(-rail, -0.48, -0.465)
        lintel = front & (y > 5.6) & (y < 6.4) & (np.abs(x) < 1.45) & (z > 0.5)
        out -= lintel * 0.05 * relief.rosette(((x / 0.58) % 1 - 0.5) * 0.58, y - 6.02, 0.26)
        # Upright leaves that lean out, over a round bar.
        cornice = (y > 6.40) & (y < 7.72) & (np.abs(n[:, 1]) < 0.6)
        t = np.clip((y - 6.62) / 1.08, 0, 1)
        along = np.where(np.abs(n[:, 2]) > np.abs(n[:, 0]), x, z)
        leaf = np.abs((along / 0.245) % 1 - 0.5) * 2
        out += cornice * np.where(y < 6.62, 0.13 - 0.13 * bump(y - 6.51, 0.11), 0.26 * (1 - t ** 1.8) - 0.045 * bump(leaf, 0.9) * smooth(t, 0.02, 0.1))
        return out + worn(p + seed, seed, 0.06, 0.8)
    return carve(m, gone)


# --- The gorge ---------------------------------------------------------------------

def cliff(wide=46.0, tall=30.0, columns=540, rows=370, seed=11):
    """A wall of layered rock along X that looks along +Z, its foot at y = -2;
    its top leans back."""
    u = np.linspace(-0.5, 0.5, columns) * wide
    v = np.linspace(0, 1, rows)
    u, v = np.meshgrid(u, v)
    over = np.clip((v - 0.84) / 0.16, 0, 1)
    y = -2 + tall * np.minimum(v / 0.84, 1) + 2.2 * np.sin(over * np.pi / 2)
    z = -2.5 * v - 16 * over ** 1.5
    p = np.stack([u, y, z], -1)
    flat_ = p * (1, 1, 0)
    # Layers: each stands out as far as it is hard.
    warp = y + 0.05 * u + 1.1 * grain(flat_, 14, 3, seed)
    rng = np.random.default_rng(seed)
    edges = np.cumsum(rng.uniform(0.35, 2.3, 60)) - 6
    hard = rng.uniform(-1, 1, 61)
    k = np.searchsorted(edges, warp)
    low = np.where(k > 0, edges[np.clip(k - 1, 0, 59)], -99)
    t = smooth(warp - low, 0, 0.30)
    ledge = hard[np.clip(k - 1, 0, 60)] * (1 - t) + hard[np.clip(k, 0, 60)] * t
    fine = np.sin(warp * 9.0 + 2.0 * grain(flat_, 5, 2, seed + 1)) * smooth(grain(flat_, 7, 2, seed + 2), -0.3, 0.4)
    # Upright cracks that split it into towers.
    crack = np.abs(grain(p * (1, 0.16, 0), 9, 4, seed + 3))
    split = np.exp(-(crack / 0.06) ** 2) * 1.9 + np.exp(-(np.abs(grain(p * (1, 0.3, 0), 3.4, 3, seed + 4)) / 0.05) ** 2) * 0.5
    towers = 3.4 * grain(p * (1, 0.22, 0), 15, 3, seed + 5)
    push = (0.75 * ledge + 0.10 * fine + towers - split + 0.55 * grain(p, 2.6, 5, seed + 6)) * (1 - 0.75 * over)
    p = p + push[..., None] * np.stack([0 * u, 0.8 * over, 1 - 0.8 * over], -1)
    return sheet("cliff", p, np.stack([u, -y + z * over], -1))


def boulder(seed=1, steps=6):
    """About a metre and a half across, around the origin."""
    rough = nature.rock((1.6, 1.15, 1.35), seed, "cliff", steps)
    return carve(rough, lambda p, n: worn(p * 1.0 + seed, seed, 0.10, 0.6) + 0.06 * grain(p, 0.5, 5, seed + 3) + 0.012 * np.sin(p[:, 1] * 42 + 4 * grain(p, 0.8, 2, seed)))


def dunes(xs, zs, height):
    """The sand of the gorge over the lines `xs`, `zs`."""
    x, z = np.meshgrid(xs, zs)
    return sheet("sand", np.stack([x, height(x, z), z], -1), np.stack([x, z], -1), flip=True)
