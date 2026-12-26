"""What a siege needs: ramparts that can be shot to pieces, a gate, a bombard.

Everything that breaks is one closed skin without holes, so that the engine
can cut it: `solid` builds such a skin from the cells of a bent grid. The side
that faces the enemy looks along +Z; everything stands on y = 0."""
import numpy as np

from .shapes import turn, unit
from .village import mesh


def solid(m, spots, filled, material):
    """The skin of the filled cells of a grid. `spots[i, j, k]` are its
    corners; `material(axis, side, i, j, k)` names what a face is made of."""
    room = np.pad(filled, 1)
    for i, j, k in np.argwhere(filled):
        for axis in range(3):
            for side in (0, 1):
                beside = [i + 1, j + 1, k + 1]
                beside[axis] += 2 * side - 1
                if room[tuple(beside)]:
                    continue
                u, v = (axis + 1) % 3, (axis + 2) % 3
                ring = []
                for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    c = [i, j, k]
                    c[axis] += side
                    c[u] += du
                    c[v] += dv
                    ring.append(spots[tuple(c)])
                ring = np.array(ring if side else ring[::-1])
                n = np.cross(ring[2] - ring[0], ring[3] - ring[1])
                if np.linalg.norm(n) < 1e-9:
                    continue
                uv = {0: ring[:, [2, 1]], 1: ring[:, [0, 2]], 2: ring[:, [0, 1]]}[axis] * [1, -1]
                faces = [f for f in ((0, 1, 2), (0, 2, 3)) if np.linalg.norm(np.cross(ring[f[1]] - ring[f[0]], ring[f[2]] - ring[f[0]])) > 1e-9]
                m.add(material(axis, side, i, j, k), ring, np.tile(unit(n), (4, 1)), uv, faces)


def between(marks, step):
    """All of `marks`, and lines no further apart than `step` between them."""
    out = [marks[0]]
    for a, b in zip(marks, marks[1:]):
        n = max(1, int(np.ceil((b - a) / step - 1e-6)))
        out.extend(a + (b - a) * np.arange(1, n + 1) / n)
    return np.array(out)


def arch_over(x, half, spring):
    return spring + np.sqrt(np.maximum(half * half - x * x, 0))


GATE = (1.5, 2.1)  # half its width, and where its round head begins


def rampart(long, tall=4.2, thick=1.4, gate=False, teeth=4, seed=1):
    """A piece of the wall with its walk and teeth, its outer face at z = 0.
    With a gate there is a way through its middle."""
    m, rng = mesh(110 + seed), np.random.default_rng(seed)
    half, spring = GATE
    gap = long / teeth
    marks = {-long / 2, long / 2}
    for t in range(teeth):
        marks |= {round(-long / 2 + (t + 0.19) * gap, 4), round(-long / 2 + (t + 0.81) * gap, 4)}
    if gate:
        marks = {x for x in marks if min(abs(x - half), abs(x + half)) > 0.12}
        marks |= {*np.linspace(-half, half, 11).round(4)}
    xs = between(sorted(marks), 0.75)
    levels = [0.0, 0.8, 1.45, spring, 3.2, tall, tall + 0.65, tall + 1.45]
    foot = [0.34, 0.06, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    zs = [-thick, -0.95, -0.48, 0.0]
    spots = np.zeros((len(xs), len(levels), len(zs), 3))
    for j, y in enumerate(levels):
        for k, z in enumerate(zs):
            high = np.full(len(xs), y)
            if gate and j == 4:
                inside = np.abs(xs) <= half + 1e-6
                high[inside] = arch_over(xs[inside], half, spring)
            spots[:, j, k] = np.stack([xs, high, np.full(len(xs), z + (foot[j] if k == 3 else 0.0))], 1)
    # Old walls are not straight; their ends meet the next piece.
    loose = (np.abs(xs) < long / 2 - 0.01) & (np.abs(xs) > (half + 0.01 if gate else -1.0))
    spots[loose, 1:, 0, 2] += rng.normal(0, 0.018, (loose.sum(), len(levels) - 1))
    spots[loose, 1:, 3, 2] += rng.normal(0, 0.022, (loose.sum(), len(levels) - 1))
    spots[loose, 6:, :, 1] += rng.normal(0, 0.025, (loose.sum(), 2))[..., None]

    middle = (xs[1:] + xs[:-1]) / 2
    tooth = np.abs(((middle + long / 2) / gap) % 1 - 0.5) < 0.31
    filled = np.ones((len(xs) - 1, len(levels) - 1, len(zs) - 1), bool)
    filled[:, 5:, :2] = False
    filled[~tooth, 6] = False
    if gate:
        filled[np.abs(middle) < half, :4] = False

    def material(axis, side, i, j, k):
        if axis == 1 and side:
            return "stone" if j >= 5 else "cobbles"
        under = gate and j <= 3 and (axis == 0 or axis == 1) and abs(middle[i]) < half + 0.8
        return "stone" if under else "masonry"

    solid(m, spots, filled, material)
    return m


def gate_leaves(thick=0.14):
    """Both leaves of the gate as one, of oak with iron bands."""
    m = mesh(121)
    half, spring = GATE[0] - 0.02, GATE[1]
    bands = (0.42, 1.25, 2.02)
    levels = [0.02, *(b + d for b in bands for d in (0.0, 0.1)), 2.3, 3.4]
    xs = np.linspace(-half, half, 13)
    spots = np.zeros((len(xs), len(levels), 2, 3))
    for j, y in enumerate(levels):
        high = np.minimum(np.full(len(xs), y), arch_over(xs, half, spring) - 0.02)
        if j == len(levels) - 1:
            high = arch_over(xs, half, spring) - 0.02
        for k, z in enumerate((-thick, 0.0)):
            spots[:, j, k] = np.stack([xs, high, np.full(len(xs), z)], 1)
    iron = {1, 3, 5}
    solid(m, spots, np.ones((len(xs) - 1, len(levels) - 1, 1), bool), lambda axis, side, i, j, k: "iron" if j in iron and axis == 2 else "timber")
    return m


def panel(wide, tall, thick=0.07, material="planks"):
    """Boards nailed together, one closed piece."""
    m = mesh(122)
    xs, ys = np.linspace(-wide / 2, wide / 2, 5), np.linspace(0, tall, 3)
    spots = np.stack(np.meshgrid(xs, ys, [-thick / 2, thick / 2], indexing="ij"), -1)
    solid(m, spots, np.ones((4, 2, 1), bool), lambda *_: material)
    return m


def keg(tall=0.92, r=0.34):
    """A barrel without gaps between its staves, around its middle."""
    m = mesh(123)
    ring = lambda y: r * (0.80 + 0.20 * np.sin(np.pi * np.clip(y / tall, 0, 1)) ** 0.8)
    levels = [0.0, 0.07, 0.12, 0.25, 0.30, 0.46, 0.62, 0.67, 0.80, 0.85, tall]
    bands = {1, 3, 6, 8}
    m.lathe("planks", [(0.0, 0.0), (ring(0), 0.0)], (0, -tall / 2, 0), 20)
    for i, (a, b) in enumerate(zip(levels, levels[1:])):
        m.lathe("iron" if i in bands else "planks", [(ring(a), a), (ring(b), b)], (0, -tall / 2, 0), 20)
    m.lathe("planks", [(ring(tall), tall), (0.0, tall)], (0, -tall / 2, 0), 20)
    return m


def bombard():
    """The barrel of a great gun around its pins, its mouth towards -Z."""
    m, lie = mesh(124), turn(-90, "x")
    profile = [(0.0, -0.95), (0.07, -0.95), (0.10, -0.88), (0.06, -0.80), (0.22, -0.78), (0.30, -0.72), (0.31, -0.55), (0.34, -0.55), (0.34, -0.47), (0.30, -0.47),
               (0.285, 0.05), (0.32, 0.05), (0.32, 0.13), (0.275, 0.13), (0.255, 0.75), (0.285, 0.75), (0.285, 0.82), (0.25, 0.82), (0.24, 1.35), (0.27, 1.40),
               (0.315, 1.50), (0.325, 1.58), (0.30, 1.62), (0.20, 1.62), (0.185, 1.58), (0.18, 0.95), (0.0, 0.93)]
    m.lathe("gun bronze", profile[:-3], (0, 0, 0), 40, lie)
    m.lathe("gap", profile[-4:], (0, 0, 0), 32, lie)
    m.tube("gun bronze", [(-0.50, 0, 0), (0.50, 0, 0)], 0.075, 16)
    for z in (-0.30, 0.42):  # handles
        m.tube("gun bronze", [(-0.10, 0.27, z), (-0.10, 0.40, z), (0.10, 0.40, z), (0.10, 0.27, z)], 0.026, 8)
    return m


def wheel(m, at, r=0.72, wide=0.11, spokes=12):
    side = turn(90, "z")
    rim = [(r - 0.11, -wide / 2), (r, -wide / 2), (r, wide / 2), (r - 0.11, wide / 2), (r - 0.11, -wide / 2)]
    m.lathe("timber", rim, at, 40, side)
    m.lathe("iron", [(r, -wide / 2 - 0.004), (r + 0.018, -wide / 2 - 0.004), (r + 0.018, wide / 2 + 0.004), (r, wide / 2 + 0.004)], at, 40, side)
    m.lathe("timber", [(0.0, -0.15), (0.11, -0.15), (0.14, -0.05), (0.14, 0.05), (0.11, 0.15), (0.0, 0.15)], at, 20, side)
    for s in (-1, 1):
        m.lathe("iron", [(0.12, s * 0.10 - 0.02), (0.135, s * 0.10 - 0.02), (0.135, s * 0.10 + 0.02), (0.12, s * 0.10 + 0.02)], at, 20, side)
    for i in range(spokes):
        a = 2 * np.pi * i / spokes
        way = np.array([0, np.cos(a), np.sin(a)])
        m.beam("timber", np.add(at, way * 0.12), np.add(at, way * (r - 0.08)), 0.055, 0.075)


PINS = 1.02  # height of the barrel's pins


def carriage():
    """Two cheeks of oak on two wheels, its trail on the ground behind."""
    m = mesh(125)
    for s in (-1, 1):
        x = s * 0.42
        m.beam("timber", (x, PINS - 0.10, -0.62), (x, PINS - 0.10, 0.55), 0.13, 0.36, bevel=0.025)
        m.beam("timber", (x, PINS - 0.12, 0.35), (x * 0.86, 0.13, 2.25), 0.13, 0.30, bevel=0.025)
        for z in (-0.45, 0.30):
            m.box("iron", (x, PINS - 0.10, z), (0.145, 0.37, 0.06), bevel=0.006)
        m.box("iron", (x, PINS + 0.095, 0), (0.15, 0.03, 0.26), bevel=0.006)
        wheel(m, (s * 0.70, 0.74, 0.0))
    m.tube("iron", [(-0.88, 0.74, 0), (0.88, 0.74, 0)], 0.045, 12)
    for y, z, w in ((0.62, 0.95, 0.72), (0.36, 1.55, 0.72), (0.14, 2.15, 0.74), (0.76, -0.5, 0.80)):
        m.box("timber", (0, y, z), (w, 0.16, 0.18), bevel=0.02)
    m.tube("iron", [(0.09 * np.cos(a), 0.18, 2.42 + 0.09 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 17)], 0.02, 8, False)
    return m


def shot(r=0.17):
    """A ball of stone, around its middle."""
    m = mesh(126)
    a = np.linspace(-np.pi / 2, np.pi / 2, 15)
    m.lathe("shot", np.column_stack([r * np.cos(a), r * np.sin(a)]).round(6), sides=24, crease=60)
    return m


def shots(r=0.17, base=4):
    """A pyramid of them on the ground, in one piece."""
    m, one = mesh(127), shot(r)
    for level in range(base):
        n = base - level
        for i in range(n):
            for k in range(n):
                at = ((i - (n - 1) / 2) * 2 * r, r * (0.97 + level * np.sqrt(2)), (k - (n - 1) / 2) * 2 * r)
                m.put(one, at, turn(37 * (i + 3 * k + 7 * level)) @ turn(50 * i + 80 * k, "x"))
    return m


def gabion(r=0.42, tall=1.05, seed=0):
    """A basket of wickerwork filled with earth, cover for the gunners."""
    m, rng = mesh(128 + seed), np.random.default_rng(seed)
    posts = 13
    for i in range(posts):
        a = 2 * np.pi * i / posts
        m.tube("cut wood", [(r * np.cos(a), 0, r * np.sin(a)), (r * np.cos(a), tall + rng.uniform(0.04, 0.12), r * np.sin(a))], 0.017, 6)
    t = np.linspace(0, 2 * np.pi, posts * 2 + 1)
    for row in range(int(tall / 0.055)):
        y = 0.03 + row * 0.055
        out = r + 0.022 * np.cos(posts * t / 1.0 + np.pi * (row % 2)) + rng.normal(0, 0.002, len(t))
        out[-1] = out[0]
        m.tube("wicker", np.column_stack([out * np.cos(t), y + rng.normal(0, 0.003, len(t)), out * np.sin(t)]), 0.026, 6, False)
    m.lathe("earth", [(r - 0.02, tall - 0.12), (r * 0.6, tall - 0.02), (0.0, tall + 0.05)], sides=20)
    return m
