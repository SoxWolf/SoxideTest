"""Figures carved flat into a wall, seen from the side as they walk to the
right: guards, a bull, a horse, a ram, cypresses, rosettes. Everything is a
height in metres over the ground of the relief."""
import numpy as np

from .sculpt import bump, curls
from .surfaces import smooth


def melt(a, b, k):
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.maximum(a, b) + h * h * k / 4


def through(path, radius, steps=7):
    """A smooth line through the points, and its radius along it."""
    p = np.column_stack([np.asarray(path, float), np.broadcast_to(radius, len(path))])
    if len(p) > 2:
        q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
        u = np.linspace(0, 1, steps, endpoint=False)[:, None]
        p = np.concatenate([*(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
                              for a, b, c, d in zip(q, q[1:], q[2:], q[3:])), p[-1:]])
    return p


class Figure:
    """Pieces one over the other, those in front last. A piece is made of
    limbs that melt into each other."""

    def __init__(self, left, right):
        self.pieces, self.left, self.right = [], left, right

    def piece(self, *limbs, level=0.0, look=None, soft=0.05, keep=None, round_=0.022):
        """Limbs are `(points, radius)`. `level`: how much further out it is;
        `look(x, y)`: what is carved on it; `keep(x, y)`: cut off below 0."""
        self.pieces.append(([through(*limb) for limb in limbs], level, look, soft, keep, round_))
        return self

    def height(self, x, y):
        out = np.zeros(x.shape)
        near = (x > self.left) & (x < self.right)
        out[near] = self.over(x[near], y[near])
        return out

    def over(self, x, y):
        out = np.zeros(x.shape)
        for limbs, level, look, soft, keep, round_ in self.pieces:
            z = np.full(x.shape, -1.0)
            for line in limbs:
                mine = np.full(x.shape, -1.0)
                for a, b in zip(line, line[1:]):
                    way = b[:2] - a[:2]
                    t = np.clip(((x - a[0]) * way[0] + (y - a[1]) * way[1]) / max(way @ way, 1e-9), 0, 1)
                    r = a[2] + (b[2] - a[2]) * t
                    mine = np.maximum(mine, r - np.hypot(x - a[0] - t * way[0], y - a[1] - t * way[1]))
                z = melt(z, mine, soft)
            if keep is not None:
                z = np.minimum(z, keep(x, y))
            top = 0.034 + level + round_ * np.sqrt(np.clip(z / 0.16, 0, 1))
            if look is not None:
                top = top + look(x, y) * smooth(z, 0.002, 0.02)
            out = out + (top - out) * smooth(z, 0, 0.011)
        return out


# --- Who walks there ---------------------------------------------------------

def guard():
    """A long pleated robe, a fluted cap, a curled beard, a spear."""
    pleats = lambda x, y: 0.0045 * np.sin(170 * (x + 0.42 * (0.85 - y) ** 2 * np.sign(x + 0.03) * (np.abs(x + 0.03) / 0.2)))
    folds = lambda x, y: 0.0045 * np.sin(150 * np.hypot(x - 0.17, y - 1.02))
    beard = lambda x, y: 0.007 * curls(x, y, 0.021)
    flutes = lambda x, y: 0.005 * np.sin(200 * x)
    f = Figure(-0.36, 0.34)
    f.piece(([(-0.16, 0.036), (-0.05, 0.032), (0.0, 0.026)], [0.036, 0.030, 0.018]), soft=0.01, level=-0.012)
    f.piece(([(0.04, 0.036), (0.15, 0.032), (0.21, 0.026)], [0.036, 0.030, 0.018]), soft=0.01)
    f.piece(([(-0.01, 0.10), (-0.005, 0.45), (0.0, 0.86)], [0.205, 0.165, 0.128]), look=pleats, keep=lambda x, y: y - 0.062 - 0.05 * np.abs(x))
    f.piece(([(0.0, 0.86), (0.0, 1.04)], [0.128, 0.128]), ([(0.0, 1.04), (0.01, 1.20)], [0.10, 0.055]), soft=0.04, level=0.002)
    f.piece(([(-0.128, 0.835), (0.128, 0.835)], 0.021), level=0.008, soft=0.005)
    f.piece(([(0.265, 0.0), (0.265, 1.52)], 0.0125), level=-0.006, soft=0.004)
    f.piece(([(0.265, 1.50), (0.265, 1.555), (0.265, 1.65)], [0.008, 0.028, 0.002]), soft=0.004)
    f.piece(([(0.10, 0.82), (0.20, 0.80), (0.262, 0.795)], [0.040, 0.030, 0.032]), soft=0.02, level=0.004)
    f.piece(([(-0.02, 1.07), (-0.055, 0.90), (0.03, 0.80)], [0.080, 0.085, 0.075]), ([(-0.05, 0.92), (0.13, 0.955)], [0.075, 0.105]), look=folds, soft=0.05, level=0.012)
    f.piece(([(0.15, 0.965), (0.22, 0.99)], [0.034, 0.026]), ([(0.225, 0.992), (0.268, 1.0)], [0.033, 0.030]), soft=0.02, level=0.016)
    f.piece(([(-0.050, 1.215), (-0.060, 1.270)], [0.058, 0.050]), look=beard, soft=0.008, level=0.004)
    f.piece(([(0.008, 1.300), (0.030, 1.255)], [0.086, 0.070]), ([(0.082, 1.310), (0.112, 1.274)], [0.012, 0.0145]), ([(0.080, 1.245), (0.096, 1.240)], 0.013), soft=0.018, level=0.006)
    f.piece(([(0.010, 1.225), (0.058, 1.200), (0.082, 1.14), (0.084, 1.085)], [0.030, 0.048, 0.042, 0.026]), look=beard, soft=0.006, level=0.010)
    f.piece(([(0.048, 1.309), (0.070, 1.306)], 0.0085), level=0.014, soft=0.004)
    f.piece(([(0.040, 1.330), (0.078, 1.328)], 0.0055), level=0.014, soft=0.004)
    f.piece(([(-0.012, 1.292), (-0.014, 1.268)], [0.014, 0.009]), level=0.014, soft=0.004)
    f.piece(([(-0.03, 1.42), (0.035, 1.42)], 0.075), ([(-0.05, 1.49), (0.055, 1.49)], 0.060), look=flutes, soft=0.02, level=0.006, keep=lambda x, y: np.minimum(1.515 - y, y - 1.345))
    f.piece(([(-0.085, 1.352), (0.092, 1.352)], 0.013), level=0.014, soft=0.004)
    return f


def leg_of(x, step, top, thick, hoof, hind):
    if hind:
        return ([(x - 0.02, top * 1.25), (x + 0.10 + step * 0.6, top * 0.92), (x - 0.05 + step, top * 0.60), (x + step * 1.1, 0.12), (x + 0.03 + step * 1.1, 0.045)],
                [thick * 2.6, thick * 1.75, thick * 0.80, thick * 0.56, hoof])
    return ([(x - 0.03, top * 1.25), (x + step * 0.5, top * 0.95), (x + 0.03 + step, top * 0.55), (x + step, 0.12), (x + 0.03 + step, 0.045)],
            [thick * 2.3, thick * 1.45, thick * 0.80, thick * 0.54, hoof])


def beast(left, right, body, fore, hind, top, thick, hoof, tail, more=(), look=None):
    """The far legs, the tail, then the body with the near legs."""
    f = Figure(left, right)
    ground = dict(keep=lambda x, y: y - 0.004)
    for x, step, back in ((fore, 0.11, False), (hind, 0.13, True)):
        f.piece(leg_of(x, step, top, thick, hoof, back), level=-0.016, **ground)
    f.piece(tail[:2], look=tail[2], level=-0.004, soft=0.01)
    limbs = [body, *more]
    near = [leg_of(x, -step, top, thick, hoof, back) for x, step, back in ((fore, 0.08, False), (hind, 0.12, True))]
    if look:
        f.piece(*near, soft=0.10, **ground)
        f.piece(*limbs, soft=0.10, look=look, level=0.006, round_=0.034)
    else:
        f.piece(*limbs, *near, soft=0.12, round_=0.034, **ground)
    return f


def bull():
    mane = lambda x, y: 0.010 * curls(x, y, 0.046)
    f = beast(-0.98, 1.06, ([(-0.52, 0.99), (-0.12, 0.93), (0.30, 0.97)], [0.225, 0.235, 0.285]), 0.38, -0.55, 0.60, 0.072, 0.050,
              ([(-0.72, 1.12), (-0.84, 0.98), (-0.86, 0.66), (-0.84, 0.36)], [0.026, 0.024, 0.026, 0.050], lambda x, y: 0.004 * np.sin(260 * x) * (y < 0.55)),
              [([(0.30, 1.06), (0.62, 1.22)], [0.26, 0.17])])
    f.piece(([(0.30, 1.16), (0.52, 1.24), (0.66, 1.30)], [0.16, 0.15, 0.10]), ([(0.42, 0.98), (0.58, 1.06)], [0.18, 0.13]), ([(0.40, 0.74), (0.45, 0.90)], [0.05, 0.12]), look=mane, soft=0.05, level=0.012)
    f.piece(([(0.64, 1.40), (0.76, 1.44), (0.84, 1.52), (0.82, 1.63)], [0.034, 0.034, 0.024, 0.004]), level=0.010, soft=0.01)
    f.piece(([(0.68, 1.29), (0.80, 1.14), (0.89, 1.00)], [0.128, 0.092, 0.070]), soft=0.03, level=0.016)
    f.piece(([(0.62, 1.34), (0.50, 1.40)], [0.040, 0.010]), level=0.024, soft=0.01)
    f.piece(([(0.745, 1.265), (0.775, 1.255)], 0.020), level=0.030, soft=0.004)
    f.piece(([(0.735, 1.310), (0.800, 1.290)], 0.009), level=0.032, soft=0.004)
    f.piece(([(0.925, 1.000), (0.935, 0.985)], 0.012), level=0.028, soft=0.004)
    f.piece(([(0.85, 0.955), (0.92, 0.945)], 0.005), level=0.005, soft=0.004)
    return f


def horse():
    f = beast(-1.0, 1.02, ([(-0.48, 1.03), (-0.10, 0.985), (0.28, 1.00)], [0.215, 0.190, 0.235]), 0.36, -0.50, 0.64, 0.062, 0.044,
              ([(-0.64, 1.14), (-0.78, 1.08), (-0.86, 0.80), (-0.83, 0.42)], [0.030, 0.050, 0.062, 0.018], lambda x, y: 0.005 * np.sin(190 * (x + 0.12 * y))),
              [([(0.30, 1.08), (0.46, 1.26), (0.60, 1.42)], [0.20, 0.145, 0.105])])
    f.piece(([(0.20, 1.22), (0.34, 1.42), (0.55, 1.55)], [0.020, 0.052, 0.042]), look=lambda x, y: 0.005 * np.sin(170 * (x * 0.8 - y * 0.75)), soft=0.006, level=0.010)
    f.piece(([(0.62, 1.44), (0.76, 1.30), (0.87, 1.16)], [0.112, 0.078, 0.056]), ([(0.62, 1.34), (0.68, 1.34)], 0.085), soft=0.03, level=0.012)
    f.piece(([(0.56, 1.53), (0.585, 1.63)], [0.030, 0.004]), level=0.014, soft=0.008)
    f.piece(([(0.70, 1.425), (0.726, 1.410)], 0.0165), level=0.026, soft=0.004)
    f.piece(([(0.900, 1.165), (0.910, 1.150)], 0.010), level=0.024, soft=0.004)
    strap = dict(level=0.024, soft=0.004)
    f.piece(([(0.545, 1.33), (0.63, 1.38), (0.735, 1.47)], 0.0095), **strap)
    f.piece(([(0.735, 1.235), (0.80, 1.275), (0.855, 1.33)], 0.0095), **strap)
    f.piece(([(0.63, 1.38), (0.735, 1.235)], 0.0095), **strap)
    f.piece(([(0.735, 1.235), (0.50, 1.10), (0.20, 1.18)], 0.0095), **strap)
    f.piece(([(0.03, 0.82), (0.05, 1.00), (0.03, 1.19)], 0.017), level=0.016, soft=0.004)
    f.piece(([(0.12, 1.175), (0.02, 1.185), (-0.24, 1.180)], [0.03, 0.045, 0.03]), ([(-0.24, 1.10), (0.10, 1.09)], 0.09), look=lambda x, y: 0.006 * np.sign(np.sin(105 * x) * np.sin(105 * y)), soft=0.03, level=0.012)
    return f


def ram():
    wool = lambda x, y: 0.011 * curls(x, y, 0.042)
    f = beast(-0.68, 0.80, ([(-0.30, 0.68), (0.0, 0.66), (0.26, 0.70)], [0.20, 0.20, 0.205]), 0.24, -0.33, 0.40, 0.048, 0.034,
              ([(-0.46, 0.76), (-0.55, 0.66), (-0.55, 0.46)], [0.06, 0.07, 0.045], wool), [([(0.28, 0.78), (0.42, 0.96)], [0.17, 0.12])], wool)
    f.piece(([(0.44, 1.00), (0.55, 0.92), (0.635, 0.83)], [0.092, 0.066, 0.046]), soft=0.02, level=0.014)
    f.piece(([(0.520, 0.985), (0.540, 0.975)], 0.0125), level=0.028, soft=0.004)
    f.piece(([(0.662, 0.838), (0.670, 0.826)], 0.008), level=0.026, soft=0.004)
    turn = np.linspace(-0.3, 5.4, 26)
    horn = [(0.40 + (0.125 - 0.015 * a) * np.sin(a), 0.985 + (0.125 - 0.015 * a) * np.cos(a)) for a in turn]
    f.piece((horn, np.linspace(0.042, 0.009, 26)), look=lambda x, y: 0.004 * np.sin(40 * np.arctan2(y - 0.985, x - 0.40)), soft=0.004, level=0.024)
    return f


def cypress(x, y, tall=1.56):
    """Its height; the trunk stands at x = 0."""
    t = np.clip((y - 0.14) / (tall - 0.14), 0, 1)
    wide = 0.185 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.62) ** 0.8 + 1e-3
    body = bump(np.abs(x), wide) * (y > 0.14) * (y < tall)
    bough = np.abs((np.abs(x) * 1.1 + y) / 0.062 % 1 - 0.5) * 2
    trunk = bump(np.abs(x), 0.035) * (y < 0.2) * (y > 0)
    return np.maximum(0.055 * smooth(body, 0, 0.35) * (0.62 + 0.38 * bough ** 0.6), 0.035 * trunk)


def rosette(x, y, r):
    """Twelve petals around a button."""
    d, a = np.hypot(x, y) / r, np.arctan2(y, x)
    across = np.abs((a * 12 / (2 * np.pi)) % 1 - 0.5) * 2
    petal = bump(across, 0.92) * bump(np.abs(d - 0.62), 0.38) ** 0.5 * (0.72 + 0.28 * smooth(across, 0.05, 0.3))
    return np.maximum(petal * (d > 0.26), bump(d, 0.25) * 1.05) * (d < 1)


# --- A panel of them -----------------------------------------------------------

def band(x, y, wide, tall):
    """Rosettes one next to the other between two ledges, `y` from its middle."""
    each = tall * 0.92
    count = max(int(round(wide / each)), 1)
    along = (x / wide * count) % 1 - 0.5
    out = 0.040 * rosette(along * wide / count, y, tall * 0.40)
    return np.maximum(out, 0.045 * smooth(np.abs(y), tall * 0.43, tall * 0.45))


def procession(x, y, wide, tall, who, border=0.24):
    """The height of a panel `wide` by `tall` metres from its lower left
    corner. `who`: `(x, scale, figure or "cypress")`."""
    out = np.zeros(x.shape)
    floor = border + 0.015
    for at, scale, kind in who:
        u, v = (x - at) / scale, (y - floor) / scale
        mine = cypress(u, v) if kind == "cypress" else kind.height(u, v)
        out = np.maximum(out, mine * scale)
    middle = (y > border) & (y < tall - border)
    return np.where(middle, out, np.maximum(band(x, y - border / 2, wide, border), 0) * (y <= border)
                    + band(x, y - tall + border / 2, wide, border) * (y >= tall - border))
