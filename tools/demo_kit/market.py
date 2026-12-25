"""Market stalls and what is sold on them. Goods stand on y = 0 around the
origin and look along +Z; what hangs has its peg at the origin.
"""
import numpy as np

from .shapes import UP, along, turn, unit
from .skin import join, surface, without
from .village import leaf, mesh, smooth_line

SHELF, STEP = 0.90, 1.06  # the two levels of a stall's counter


def halves(m, r, at=(0, 0, 0), material="brass", sides=16, rotation=None):
    """A ball."""
    m.lathe(material, [(r * np.sin(t), -r * np.cos(t)) for t in np.linspace(0, np.pi, 11)], at, sides, rotation, crease=80)


# --- The stall ----------------------------------------------------------------

def stall(wide=4.0, stripes=11):
    """Counter with a step, boards at the back and an awning. The customer
    stands at z = 0.7, who sells at z = -1.2. The stripes of the awning are
    `awning` and `canvas`."""
    m, half = mesh(130), wide / 2
    for s in (-1, 1):
        m.beam("timber", (s * half, 0, 0.36), (s * half, 2.62, 0.36), 0.11, 0.11)
        m.beam("timber", (s * half, 0, -1.80), (s * half, 3.12, -1.80), 0.11, 0.11)
        m.beam("timber", (s * half, 3.14, -1.98), (s * half, 2.50, 1.02), 0.07, 0.09)
        m.beam("timber", (s * half, 2.05, 0.36), (s * (half - 0.5), 2.56, 0.36), 0.07, 0.07)
        for i in range(4):
            m.box("planks", (s * (half - 0.02), 0.12 + 0.2 * i, -0.18), (0.022, 0.19, 1.02), bevel=0.005, grain=2)
    m.beam("timber", (-half - 0.12, 2.62, 0.36), (half + 0.12, 2.62, 0.36), 0.10, 0.12)
    m.beam("timber", (-half - 0.12, 3.08, -1.80), (half + 0.12, 3.08, -1.80), 0.10, 0.12)
    m.beam("timber", (-half - 0.08, 2.47, 1.02), (half + 0.08, 2.47, 1.02), 0.05, 0.05)

    # The counter: upright boards in front, a board to stand things on, a step.
    n = int(wide / 0.17)
    for i in range(n):
        m.box("planks", (-half + (i + 0.5) * wide / n, SHELF / 2 - 0.02, 0.34), (wide / n - 0.006, SHELF - 0.05, 0.024), bevel=0.005, grain=1)
    for i, z in enumerate((0.36, 0.14, -0.08)):
        m.box("planks", (0, SHELF - 0.02, z), (wide + 0.16, 0.04, 0.214), bevel=0.008)
    m.box("planks", (0, (SHELF + STEP) / 2 - 0.02, -0.185), (wide - 0.06, STEP - SHELF, 0.02), bevel=0.004)
    for z in (-0.29, -0.48, -0.67):
        m.box("planks", (0, STEP - 0.02, z), (wide - 0.04, 0.04, 0.184), bevel=0.008)

    # Boards behind, with a rail of pegs.
    n = int(wide / 0.2)
    for i in range(n):
        m.box("planks", (-half + (i + 0.5) * wide / n, 1.16, -1.83), (wide / n - 0.006, 2.2, 0.03), bevel=0.006, grain=1)
    m.beam("timber", (-half, 2.18, -1.785), (half, 2.18, -1.785), 0.05, 0.10)
    m.beam("timber", (-half, 0.5, -1.785), (half, 0.5, -1.785), 0.05, 0.10)
    awning(m, half + 0.14, stripes)
    drape(m, half + 0.05)
    return m


def awning(m, half, stripes):
    """Cloth over the beams: it sags a little and ends in scallops."""
    back, front = np.array([0, 3.21, -2.02]), np.array([0, 2.555, 1.06])
    w = 2 * half / stripes
    down = np.linspace(0, 1, 13)
    for i in range(stripes):
        material = "canvas" if i % 2 else "awning"
        xs = np.linspace(-half + i * w, -half + (i + 1) * w, 7)
        sag = 0.05 * np.sin(np.pi * down) * 1.0
        rows = np.array([[back + (front - back) * t + [x, -d + 0.012 * np.sin(x * 9 + 5 * t), 0] for x in xs] for t, d in zip(down, sag)])
        m.grid(material, rows, [[(x, 3.2 * t) for x in xs] for t in down], flip=True)
        top = rows[-1]
        hang = []
        for v in np.linspace(0, 1, 5):
            u = np.linspace(-1, 1, 7)
            deep = 0.13 + 0.09 * np.sqrt(np.clip(1 - u * u, 0, 1))
            hang.append(top + np.stack([0 * u, -v * deep, 0.02 * v + 0.012 * v * np.sin(6 * u + i)], -1))
        m.grid(material, hang, [[(x, 0.2 * v) for x in xs] for v in np.linspace(0, 1, 5)], flip=True)


def drape(m, half):
    """A cloth over the edge of the counter, with folds."""
    x = np.linspace(-half, half, 160)
    folds = 0.012 * np.sin(x * 21) + 0.008 * np.sin(x * 37 + 1)
    ends = 0.30 + 0.035 * np.cos(x * np.pi / 0.42)
    rows, uvs = [], []
    for z, y in ((0.20, 0.004), (0.462, 0.004), (0.476, -0.006)):
        rows.append(np.stack([x, SHELF + y + 0 * x, z + 0 * x], -1))
    for t in np.linspace(0.15, 1, 7):
        rows.append(np.stack([x, SHELF - 0.006 - t * ends, 0.480 + folds * t + 0.012 * t], -1))
    uvs = [[(a, 0.07 * k) for a in x] for k in range(len(rows))]
    m.grid("awning", rows, uvs, flip=True)
    m.tube("gold cloth", rows[-1] + [0, 0, 0.002], 0.008, 6)


def sign_board(wide=3.4, tall=0.62):
    """A board with a gilded frame around its middle, an apple at each end."""
    m = mesh(131)
    for i in range(3):
        m.box("sign wood", (0, (i - 1) * tall / 3, 0), (wide, tall / 3 - 0.004, 0.05), bevel=0.006)
    w, t = wide / 2 - 0.045, tall / 2 - 0.045
    for a, b in (((-w, -t), (w, -t)), ((w, -t), (w, t)), ((w, t), (-w, t)), ((-w, t), (-w, -t))):
        m.tube("brass", [(*a, 0.028), (*b, 0.028)], 0.011, 8)
    for s in (-1, 1):
        m.beam("timber", (s * wide * 0.36, -tall / 2 - 0.22, -0.03), (s * wide * 0.36, tall / 2 - 0.1, -0.05), 0.07, 0.05)
        m.put(gilded_apple(0.15), (s * (wide / 2 + 0.02), tall / 2 - 0.02, 0.0))
    return m


def gilded_apple(r):
    m = mesh(132)
    m.lathe("gold", [(r * np.sin(t) * (1 + 0.10 * np.cos(t)), r * (1 - np.cos(t)) - 0.25 * r * np.exp(-((np.pi - t) * 2.6) ** 2)) for t in np.linspace(0.02, np.pi - 0.02, 21)], sides=32, crease=80)
    m.tube("brass", smooth_line([(0, 1.7 * r, 0), (0.05 * r, 2.05 * r, 0), (0.25 * r, 2.35 * r, 0)]), 0.06 * r, 8)
    blade = [[(0.1 * r + 0.95 * r * u, 2.0 * r + 0.55 * r * u + s * 0.24 * r * np.sin(np.pi * u) ** 0.8, 0.05 * r * np.sin(np.pi * u)) for u in np.linspace(0, 1, 9)] for s in (1, -1)]
    m.grid("gold", blade, np.zeros((2, 9, 2)))
    m.grid("gold", blade, np.zeros((2, 9, 2)), flip=True)
    return m


# --- Things to carry goods ------------------------------------------------------

def basket(r=0.24, tall=0.13, rings=9):
    """Of willow, wider at the top."""
    m, n = mesh(133), 28
    at = lambda k: r * (0.80 + 0.20 * k / (rings - 1))
    angle = np.linspace(0, 2 * np.pi, n * 4 + 1)
    for k in range(rings):
        weave = at(k) + 0.0055 * np.cos(angle * n / 2 + np.pi * k)
        m.tube("wicker", np.stack([weave * np.cos(angle), 0 * angle + 0.01 + k * (tall - 0.02) / (rings - 1), weave * np.sin(angle)], -1), 0.0078, 6, False)
    for a in np.arange(n) * 2 * np.pi / n:
        m.tube("wicker", [(at(0) * np.cos(a), 0, at(0) * np.sin(a)), (at(rings - 1) * np.cos(a), tall, at(rings - 1) * np.sin(a))], 0.005, 5)
    m.tube("wicker", np.stack([at(rings) * np.cos(angle), 0 * angle + tall, at(rings) * np.sin(angle)], -1), 0.013, 8, False)
    m.lathe("wicker", [(at(0), 0.008), (0.0, 0.012)], sides=24)
    return m


def sack(tall=0.62, r=0.24, full="grain"):
    """Open, its rim rolled down."""
    m, rng = mesh(134), np.random.default_rng(134)
    angle = np.linspace(0, 2 * np.pi, 41)
    levels = [(0.0, 0.80), (0.05, 0.97), (0.35, 1.06), (0.7, 0.98), (0.92, 0.90), (1.0, 0.96), (0.98, 1.05), (0.90, 1.07)]
    bumps = [rng.uniform(0, 6, 3) for _ in range(3)]
    fold = lambda y, a: 1 + 0.030 * np.sin(5 * a + bumps[0][0] + 2 * y) + 0.018 * np.sin(11 * a + bumps[1][0] - 3 * y)
    rows = [np.stack([r * w * fold(y, angle) * np.cos(angle), 0 * angle + y * tall, -r * w * fold(y, angle) * np.sin(angle)], -1) for y, w in levels]
    m.grid("canvas", rows, [[(a * r, y * tall) for a in angle] for y, _ in levels], closed=True)
    m.lathe(full, [(r * 0.90, tall * 0.90), (r * 0.5, tall * 0.965), (0.0, tall)], sides=24, crease=80)
    return m


# --- The goods --------------------------------------------------------------------

def loaf(m, at, long=0.30, wide=0.085, yaw=0.0, cuts=4):
    """Bread, flat below, with pale cuts in the crust."""
    r = turn(yaw)

    def skin(u, a, more=0.0):
        """`u` -1 to 1 along the loaf, `a` around it, 0 on top."""
        thick = np.sqrt(np.clip(1 - np.abs(u) ** 2.6, 0, 1)) + more
        y = np.cos(a) * thick * wide * 0.82
        return np.stack([u * long / 2, np.where(y < 0, y * 0.45, y) + wide * 0.36, np.sin(a) * thick * wide], -1)

    u, a = np.meshgrid(np.sin(np.linspace(-1, 1, 19) * np.pi / 2), np.linspace(0, 2 * np.pi, 25), indexing="ij")
    m.grid("crust", skin(u, a) @ r.T + at, np.stack([a * wide, u * long / 2], -1), closed=True)
    for k in range(cuts):
        middle = (k - (cuts - 1) / 2) * 1.35 / cuts
        t, across = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 5), indexing="ij")
        patch = skin(middle + 0.10 * t + across * 0.055 * (1 - t * t), 0.75 * t, 0.050 * (1 - across**2) * (1 - t * t))
        m.grid("crumb", patch @ r.T + at, np.stack([t, across], -1) * 0.05, flip=True)


def bread():
    m, rng = mesh(135), np.random.default_rng(3)
    m.put(basket(0.27, 0.11))
    for i, (x, y, z, yaw) in enumerate(((-0.10, 0.07, 0.10, 12), (0.09, 0.07, -0.02, -10), (-0.09, 0.075, -0.11, 25), (0.0, 0.155, 0.04, -28), (0.02, 0.15, -0.09, 8))):
        loaf(m, (x, y, z), rng.uniform(0.27, 0.32), rng.uniform(0.066, 0.076), yaw)
    return m


def cheese():
    """A cut wheel on a board, a wedge before it, and a small one on top."""
    m = mesh(136)
    m.box("cut wood", (0, 0.012, 0), (0.56, 0.024, 0.40), bevel=0.006)

    def wheel(at, r, tall, start, end):
        a = np.radians(np.linspace(start, end, max(3, int((end - start) / 7))))
        side = [(0.0, 0.0), (r - 0.012, 0.0), (r, 0.012), (r, tall - 0.012), (r - 0.012, tall), (0.0, tall)]
        ring = lambda q, y: np.stack([q * np.cos(a), 0 * a + y, -q * np.sin(a)], -1) + at
        for (q0, y0), (q1, y1) in zip(side, side[1:]):
            out = np.array([y1 - y0, q0 - q1])
            normals = np.stack([out[0] * np.cos(a), 0 * a + out[1], -out[0] * np.sin(a)], -1)
            m.grid("cheese rind", [ring(q0, y0), ring(q1, y1)], [[(b * r, q0 + y0) for b in a], [(b * r, q1 + y1) for b in a]], normals=[normals, normals])
        if end - start < 360:
            for b, s in ((a[0], 1), (a[-1], -1)):
                flat = [np.array([q * np.cos(b), y, -q * np.sin(b)]) + at for q, y in side[:-1] + [(0.0, tall)]]
                out = np.array([np.sin(b), 0, np.cos(b)]) * s
                m.polygon("cheese", flat if s > 0 else flat[::-1], out)
                rng = np.random.default_rng(int(b * 9) + 40)
                for _ in range(9):
                    q, y, size = rng.uniform(0.15, 0.85) * r, rng.uniform(0.2, 0.8) * tall, rng.uniform(0.005, 0.012)
                    spot = np.array([q * np.cos(b), y, -q * np.sin(b)]) + at + out * 0.0008
                    m.lathe("cheese hole", [(size, 0.0), (0.0, 0.0003)], spot, 12, np.column_stack([np.cross(out, UP), out, UP]))

    wheel(np.array([-0.06, 0.024, -0.02]), 0.165, 0.10, -28, 268)
    wheel(np.array([-0.08, 0.124, -0.04]), 0.105, 0.07, 0, 360)
    wheel(np.array([0.10, 0.024, 0.06]), 0.150, 0.095, -78, -38)
    return m


def honey():
    m = mesh(137)
    for x, z, size in ((-0.11, 0.02, 1.0), (0.10, 0.05, 1.0), (0.0, -0.12, 1.15)):
        r, tall = 0.066 * size, 0.135 * size
        m.lathe("honey", smooth_line([(0.0, 0.0, 0), (r * 0.9, 0.0, 0), (r, 0.02, 0), (r, tall * 0.72, 0), (r * 0.80, tall * 0.90, 0), (r * 0.78, tall, 0)], 4)[:, :2], (x, 0, z), 28, crease=60)
        cap = tall - 0.012
        a = np.linspace(0, 2 * np.pi, 65)
        frill = lambda q, y, wave: np.stack([(q + wave * np.cos(16 * a)) * np.cos(a) + x, 0 * a + y, -(q + wave * np.cos(16 * a)) * np.sin(a) + z], -1)
        rows = [frill(r * 1.12, cap - 0.030, 0.006), frill(r * 0.88, cap, 0.0), frill(r * 0.86, cap + 0.016, 0.0), frill(r * 0.5, cap + 0.026, 0.0), frill(0.001, cap + 0.028, 0.0)]
        m.grid("cloth red", rows, [[(b * r, 0.02 * k) for b in a] for k in range(5)], closed=True)
        m.tube("rope", frill(r * 0.89, cap, 0.0), 0.004, 6, False)
        b = np.linspace(-0.62, 0.62, 13)
        m.grid("label paper", [np.stack([(r + 0.0012) * np.sin(b) + x, 0 * b + y, (r + 0.0012) * np.cos(b) + z], -1) for y in (tall * 0.62, tall * 0.24)], [[(c, 0) for c in b], [(c, 1) for c in b]], flip=True)
    return m


def rope_coil(r=0.17, turns=7, thick=0.013):
    """Hangs from a peg, bound at the top."""
    m, rng = mesh(138), np.random.default_rng(8)
    a = np.linspace(0, 2 * np.pi * turns, turns * 40)
    wobble = 0.012 * np.sin(a * 0.37 + 1) + 0.010 * np.sin(a * 1.21)
    path = np.stack([(r + wobble) * np.sin(a) * 0.88, -r + (r + wobble) * np.cos(a) - 0.05 * np.cos(a / 2) ** 2 * 0, 0.045 + 0.030 * np.sin(a * 0.143 * 3)], -1)
    m.tube("rope", path, thick, 8)
    b = np.linspace(0, 2 * np.pi * 4, 60)
    m.tube("rope", np.stack([0.02 * (b / b[-1] - 0.5) + rng.normal(0, 0.0004, 60), -0.005 + 0.042 * np.cos(b), 0.045 + 0.055 * np.sin(b)], -1), 0.008, 6)
    m.tube("rope", smooth_line([(0.09, -0.32, 0.06), (0.12, -0.42, 0.06), (0.10, -0.52, 0.05)]), thick, 8)
    return m


def map_sheet(wide=0.56, tall=0.40):
    """Parchment that leans on a small stand, its edges curling."""
    m = mesh(139)
    lean = turn(-28, "x")
    u, v = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(1, -1, 17))
    curl = 0.050 * np.abs(u) ** 7 + 0.018 * np.abs(v) ** 9
    sheet = np.stack([u * wide / 2 * (1 - 0.05 * np.abs(u) ** 7), v * tall / 2, curl], -1) @ lean.T + [0, tall / 2 * 0.90 + 0.02, 0]
    m.grid("map", sheet, np.stack([(u + 1) / 2, (1 - v) / 2], -1), flip=True)
    m.box("cut wood", lean @ [0, 0, -0.016] + [0, tall / 2 * 0.90 + 0.02, 0], (wide * 0.8, tall * 0.95, 0.014), lean, 0.004)
    m.box("timber", (0, 0.016, tall * 0.24), (wide * 0.8, 0.032, 0.030), bevel=0.005)
    m.beam("timber", (0, 0.0, -0.17), (0, tall * 0.70, -0.09), 0.03, 0.02)
    return m


def potions():
    """Three flasks on a small stand."""
    m = mesh(140)
    m.box("timber", (0, 0.015, 0), (0.44, 0.03, 0.15), bevel=0.006)
    for x, r, neck, material in ((-0.135, 0.052, 0.075, "potion green"), (0.0, 0.064, 0.085, "potion purple"), (0.140, 0.050, 0.070, "potion blue")):
        shape = smooth_line([(0.0, 0.0, 0), (r * 0.62, 0.002, 0), (r, r * 0.85, 0), (r * 0.72, r * 1.62, 0), (0.017, r * 1.95, 0), (0.0155, r * 1.95 + neck, 0), (0.022, r * 1.95 + neck + 0.005, 0), (0.015, r * 1.95 + neck + 0.012, 0)], 5)[:, :2]
        m.lathe(material, shape, (x, 0.03, 0), 32, crease=70)
        m.lathe("cork", [(0.013, 0.0), (0.0145, 0.030), (0.0, 0.032)], (x, 0.03 + r * 1.95 + neck, 0), 16)
        m.tube("rope", [(x + 0.0175 * np.cos(a), 0.03 + r * 1.95 + 0.02, 0.0175 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 17)], 0.0032, 6, False)
        m.box("label paper", (x + 0.004, 0.03 + r * 1.35, r * 0.98), (0.036, 0.046, 0.002), turn(-18, "x") @ turn(6, "z"), 0.0006)
    return m


def sword(long=0.98):
    """Hangs point down; its guard is at the origin, the blade lies in XY."""
    m = mesh(141)
    y = np.array([0, -0.62, -0.90, -1.0]) * (long - 0.2)
    w = np.array([0.026, 0.020, 0.016, 0.0])
    for s in (-1, 1):
        for side in (-1, 1):
            edge = np.stack([side * w, y, 0 * y], -1)
            ridge = np.stack([0 * w, y, s * np.array([0.0055, 0.0045, 0.004, 0.0])], -1)
            m.grid("steel", np.stack([edge, ridge], 1), np.zeros((4, 2, 2)), flip=side * s < 0, normals=np.tile([side * 0.28, 0, s], (4, 2, 1)))
    arc = smooth_line([(-0.105, -0.022, 0), (-0.06, 0.002, 0), (0, 0.006, 0), (0.06, 0.002, 0), (0.105, -0.022, 0)])
    m.tube("brass", arc, 0.010 + 0.005 * np.abs(np.linspace(-1, 1, len(arc))), 10)
    grip = np.linspace(0, 1, 23)
    m.lathe("boot leather", np.column_stack([0.0135 + 0.002 * np.sin(np.pi * grip) + 0.0012 * (np.arange(23) % 2), 0.012 + 0.125 * grip]), sides=16, crease=80)
    halves(m, 0.022, (0, 0.155, 0))
    return m


def capsule(p, a, b, ra, rb, wide=1.0):
    a, b = np.array(a, float), np.array(b, float)
    squeeze = np.array([1 / wide, 1, 1])
    p, a, b = p * squeeze, a * squeeze, b * squeeze
    way = b - a
    t = np.clip(((p - a) @ way) / (way @ way), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * way, axis=-1) - (ra + (rb - ra) * t)


def boots():
    """A pair of high ones, their tops turned down."""
    def field(p, grow=0.0):
        shaft = capsule(p, (0, 0.10, -0.02), (0, 0.33, -0.03), 0.044 + grow, 0.062 + grow, 0.92)
        foot = join(capsule(p, (0, 0.050, -0.03), (0, 0.040, 0.055), 0.045 + grow, 0.046 + grow, 0.95), capsule(p, (0.003, 0.034, 0.06), (0.006, 0.026, 0.150), 0.044 + grow, 0.034 + grow, 1.12), 0.03)
        return join(shaft, foot, 0.05)

    def leather(p):
        wrinkle = 0.0018 * np.sin(p[..., 1] * 150 + 14 * p[..., 2]) * np.exp(-((p[..., 1] - 0.13) / 0.05) ** 2)
        body = np.maximum(np.maximum(field(p) + wrinkle, 0.018 - p[..., 1]), p[..., 1] - 0.30)
        return without(body, np.maximum(field(p, -0.012), 0.24 - p[..., 1]), 0.003)

    def cuff(p):
        ring = np.maximum(np.maximum(field(p, 0.008), p[..., 1] - 0.305), 0.225 + 0.02 * np.abs(p[..., 2] + 0.03) / 0.06 - p[..., 1])
        return without(ring, field(p, -0.012), 0.003)

    m, one = mesh(142), mesh(143)
    for material, shape, low, high in (("boot leather", leather, (-0.09, 0.0, -0.12), (0.09, 0.33, 0.21)), ("boot cuff", cuff, (-0.10, 0.2, -0.13), (0.10, 0.33, 0.08))):
        points, normals, faces = surface(shape, low, high, 0.006)
        one.add(material, points, normals, points[:, [2, 1]], faces)
    outline = [(0.040, -0.075), (0.046, -0.02), (0.042, 0.04), (0.055, 0.10), (0.046, 0.165), (0.006, 0.190), (-0.036, 0.165), (-0.047, 0.10), (-0.040, 0.04), (-0.046, -0.02), (-0.040, -0.075)]
    line = smooth_line([(x, 0, z) for x, z in outline], 3)
    one.polygon("resin", [p + [0, 0.018, 0] for p in line], (0, 1, 0))
    one.grid("resin", np.stack([np.vstack([line, line[:1]]) + [0, 0.018, 0], np.vstack([line, line[:1]])]), np.zeros((2, len(line) + 1, 2)))
    one.grid("resin", np.stack([np.vstack([line, line[:1]]) + [0, 0.018, 0], np.vstack([line, line[:1]])]), np.zeros((2, len(line) + 1, 2)), flip=True)
    m.put(one, (-0.085, 0, 0.01), turn(-14))
    m.put(one, (0.085, 0, -0.01), turn(22))
    return m


def cloak(tall=1.12, material="cloak"):
    """Hangs from a peg by its hood, in deep folds."""
    m = mesh(144)
    x = np.linspace(-1, 1, 81)
    rows, uvs = [], []
    for t in np.linspace(0, 1, 26):
        half = 0.045 + 0.20 * np.sqrt(min(t / 0.24, 1.0)) + 0.095 * t
        fold = (0.012 + 0.040 * min(t / 0.3, 1.0))
        z = 0.075 * np.sqrt(np.clip(1 - x * x, 0, 1)) * min(1, t / 0.12 + 0.25) + fold * (0.6 * np.sin(x * 17 + 0.6 * t) + 0.4 * np.sin(x * 29 + 2 - t))
        droop = 0.05 * x * x * (1 - t) + 0.012 * np.sin(x * 17)
        rows.append(np.stack([x * half + 0.010 * np.cos(x * 17), -t * tall - droop + 0.02, 0.055 + z], -1))
        uvs.append(np.stack([x * 0.5, 0 * x + t * tall], -1))
    m.grid(material, rows, uvs, flip=True)
    m.tube("gold cloth", np.array(rows[-1]) + [0, 0.004, 0.002], 0.006, 6)
    m.lathe("brass", [(0.030, 0.0), (0.028, 0.008), (0.016, 0.012), (0.0, 0.016)], (0, -0.30, 0.155), 20, turn(78, "x"))
    m.tube("brass", [(-0.07, -0.285, 0.14), (0, -0.312, 0.160), (0.07, -0.285, 0.14)], 0.005, 6)
    return m


# --- For the other stalls ------------------------------------------------------

def pumpkin(r=0.17, material="pumpkin", seed=0):
    m = mesh(145 + seed)
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, 73), np.linspace(0, np.pi, 17))
    ribs = 1 - 0.10 * np.abs(np.cos(a * 5)) ** 6 * np.sin(b)
    dent = 1 - 0.30 * np.exp(-(((np.pi - b) / 0.45) ** 2))
    points = np.stack([r * np.sin(b) * ribs * np.cos(a), r * 0.74 * (1 - np.cos(b) * dent), -r * np.sin(b) * ribs * np.sin(a)], -1)
    m.grid(material, points, np.stack([a * r, b * r], -1), closed=True)
    m.tube("straw", smooth_line([(0, 1.18 * r, 0), (0.02, 1.38 * r, 0.01), (0.07 * (1 - 2 * (seed % 2)), 1.62 * r, 0.02)]), np.linspace(0.024, 0.014, 13), 7)
    return m


def cabbage(r=0.12, seed=0):
    m, rng = mesh(150 + seed), np.random.default_rng(seed)
    halves(m, r * 0.80, (0, r * 0.82, 0), "cabbage", 20)
    for i in range(16):
        yaw, up = i * 137.5, 12 + 62 * (i / 16)
        u, w = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 7))
        bend = np.radians(-75 + 150 * w)
        wave = 0.05 * np.sin(9 * u + i) * w
        q = r * (0.92 + 0.12 * (1 - i / 16) + wave)
        sheet = np.stack([q * np.sin(u * 0.75) * np.cos(bend * 0.62), q * np.sin(bend * 0.62), q * np.cos(u * 0.75) * np.cos(bend * 0.62)], -1)
        m.grid("cabbage", sheet @ (turn(yaw) @ turn(-up * 0.4 + rng.uniform(-6, 6), "x")).T + [0, r * 0.84, 0], np.stack([u, w], -1) * 0.1, flip=False)
    return m


def jug(tall=0.34, material="glazed blue", seed=0):
    m, r = mesh(170 + seed), tall * 0.33
    m.lathe(material, smooth_line([(0.0, 0.0, 0), (r * 0.62, 0.0, 0), (r, tall * 0.36, 0), (r * 0.72, tall * 0.68, 0), (r * 0.42, tall * 0.82, 0), (r * 0.56, tall, 0), (r * 0.48, tall, 0), (r * 0.34, tall * 0.82, 0), (0.0, tall * 0.70, 0)], 5)[:, :2], sides=32, crease=70)
    m.tube(material, smooth_line([(r * 0.48, tall * 0.94, 0), (r * 1.10, tall * 0.92, 0), (r * 1.22, tall * 0.66, 0), (r * 0.90, tall * 0.48, 0)]), 0.012, 8)
    return m


def bowls(material="glazed white", count=4, r=0.13):
    """A stack of them."""
    m = mesh(180)
    for i in range(count):
        m.lathe(material, smooth_line([(0.0, 0.0, 0), (r * 0.4, 0.0, 0), (r * 0.8, 0.028, 0), (r, 0.075, 0), (r * 0.95, 0.076, 0), (r * 0.74, 0.034, 0), (0.0, 0.012, 0)], 4)[:, :2], (0.003 * (i % 2), 0.028 * i, 0), 36, turn(i * 40), crease=70)
    return m


def cloth_rolls(colors, long=0.95, r=0.065):
    """Bolts of cloth in a heap, their ends to the customer."""
    m, rows, row = mesh(181), list(colors), 0
    wide = 3
    while rows:
        here, rows = rows[:wide], rows[wide:]
        for i, color in enumerate(here):
            x, y = (i - (len(here) - 1) / 2) * 2.05 * r, r + row * 1.76 * r
            lie = turn(90, "x")
            m.lathe(color, [(0.0, -long / 2), (r, -long / 2), (r, long / 2)], (x, y, 0), 28, lie)
            t = np.linspace(0, 2 * np.pi * 4, 97)
            q = np.linspace(0.18 * r, 0.985 * r, 97)
            m.tube(color, np.stack([x + q * np.cos(t), y + q * np.sin(t), 0 * t + long / 2], -1), 0.0042, 5)
            m.lathe(color, [(r, 0.0), (0.0, 0.001)], (x, y, long / 2), 28, lie)
        wide, row = wide - 1, row + 1
    return m


def flower_pot(seed=0, petals="petals", r=0.11):
    """A pot of clay full of flowers."""
    m, rng = mesh(190 + seed), np.random.default_rng(seed)
    m.lathe("floor tiles", [(0.0, 0.0), (r * 0.68, 0.0), (r * 0.92, 0.15), (r * 1.04, 0.15), (r * 1.06, 0.19), (r * 0.94, 0.19), (r * 0.9, 0.165), (0.0, 0.165)], sides=28)
    for _ in range(170):
        way = unit(rng.normal(size=3) * [1, 0.8, 1] + UP * 0.6)
        leaf(m, "leaves", np.array([0, 0.20, 0]) + way * r * rng.uniform(0.7, 1.45), 0.055, rng)
    for _ in range(26):
        way = unit(rng.normal(size=3) * [1, 0.7, 1] + UP * 0.8)
        at, frame = np.array([0, 0.21, 0]) + way * r * rng.uniform(1.35, 1.6), along(way)
        for k in range(6):
            a = k * np.pi / 3
            out, side = frame @ [0.25, np.cos(a), np.sin(a)], frame @ [0, -np.sin(a), np.cos(a)]
            m.polygon(petals, [at, at + 0.020 * out - 0.010 * side, at + 0.034 * out, at + 0.020 * out + 0.010 * side])
        halves(m, 0.007, at + way * 0.004, "straw", 6)
    return m
