"""An old lorry with a round cab and a wooden bed, and the trailer it pulls.

They look along -Z; their wheels are apart, as the entity files place them.
"""
import numpy as np

from . import village as v
from .bodywork import (Shell, around_wheel, below, bent, curve, facing, grown, lamp, oval, outline, rim, stroke, tyre)
from .shapes import turn
from .skin import join, meet, without

FRONT, REAR = -2.35, 1.90  # axles of the lorry


def cab_field(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    # Seen from the side the face is upright below the glass and leans above.
    face = curve((-0.60, -3.26), (-0.2, -3.32), (0.5, -3.32), (0.95, -3.27), (1.5, -3.10), (1.95, -2.93))
    steep = np.sqrt(1.08)
    cab = meet((face(y) - z) / steep + 0.09 * x * x, x + 0.06 * (y - 0.4) ** 2 - 1.13, 0.42)
    cab = meet(cab, z + 1.42, 0.10)
    cab = meet(cab, below(curve((-3.3, 1.72), (-2.8, 1.84), (-2.2, 1.90), (-1.4, 1.88)), z, y + 0.07 * x * x), 0.40)
    cab = meet(cab, -0.55 - y, 0.05)
    near = around_wheel(p, FRONT, -0.46, 0.60)
    cab = join(cab, np.maximum(np.maximum(near - 0.06, x - 1.20), np.maximum(0.8 - x, -0.52 - y)), 0.08)
    return without(cab, np.maximum(near, 0.62 - x), 0.035)


def lorry(load=True):
    shell = Shell(cab_field, (-1.35, -0.7, -3.5), (1.35, 2.05, -1.3), 0.026)
    # Cream above a line that dips on the face, colour below, chrome between.
    line = lambda z, y: 0.72 - 0.30 * np.clip((-2.95 - z) / 0.35, 0, 1) ** 2 - y
    shell.paint("paint stripe", "side", line, "top", -2)
    for material, by in (("chrome", 0.020), ("paint stripe", 0.0)):
        shell.paint(material, "side", lambda z, y, by=by: line(z, y) - by, "top", -2, lambda p: p[:, 1] > 0.35)
    ahead, outer = lambda p: p[:, 2] < -2.6, lambda p: np.abs(p[:, 0]) > 0.7
    panes = [outline((s * 0.04, 0.98), (s * 0.04, 1.52), (s * 0.78, 1.47), (s * 0.90, 0.98), round=0.07) for s in (-1, 1)]
    side = outline((-2.78, 0.93), (-2.60, 1.50), (-1.92, 1.52), (-1.92, 0.93), round=0.06)
    for material, by in (("trim", 0.022), ("window", 0.0)):
        for pane in panes:
            shell.paint(material, "front", grown(pane, by), "front", 0.3, ahead)
        shell.paint(material, "side", grown(side, by), "sides", 0.6, outer)
        shell.paint(material, "front", grown(outline((-0.55, 1.0), (-0.55, 1.45), (0.55, 1.45), (0.55, 1.0), round=0.06), by), "back", 0.6)
    door = outline((-2.90, 0.90), (-2.66, 1.62), (-1.80, 1.64), (-1.80, 0.10), (-1.88, -0.02), (-2.75, 0.22), (-2.90, 0.42), round=0.05)
    shell.line("gap", "side", door, "sides", 0.4, outer, 0.006)
    mouth = outline((-0.42, -0.30), (-0.50, 0.12), (-0.36, 0.40), (0.36, 0.40), (0.50, 0.12), (0.42, -0.30), round=0.10)
    shell.paint("chrome", "front", grown(mouth, 0.028), "front", 0.4)
    shell.paint("gap", "front", mouth, "front", 0.4)
    m = v.mesh(90)
    shell.into(m)

    front = lambda x, y: shell.touch((x, y, -3.7), (0, 0, 1))
    for y in np.arange(-0.26, 0.38, 0.075):
        half = 0.47 - 0.35 * max(0, y - 0.14)
        m.tube("chrome", [front(x, y) + [0, 0, 0.004] for x in np.linspace(-half, half, 9)], 0.011, 8)
    m.tube("chrome", [front(0, y) + [0, 0, -0.004] for y in np.linspace(-0.32, 0.42, 7)], 0.013, 8)
    m.lathe("chrome", [(0.0, -0.03), (0.095, -0.03), (0.105, 0.0), (0.095, 0.02), (0.0, 0.028)], front(0, 0.60), 36, facing((0, 0, -1)))
    m.lathe("paint", [(0.075, 0.024), (0.07, 0.032), (0.0, 0.034)], front(0, 0.60), 36, facing((0, 0, -1)))
    # Bumper with its corners bent back, plate, lamps.
    rail = bent([(-1.18, -0.48, -2.98), (-1.10, -0.48, -3.34), (-0.6, -0.48, -3.44), (0, -0.48, -3.46), (0.6, -0.48, -3.44), (1.10, -0.48, -3.34), (1.18, -0.48, -2.98)])
    rows = [[p + [0, y, 0] + d * np.array([np.sign(p[0]) * 0.02 if abs(p[0]) > 1.05 else 0, 0, -0.02]) for p in rail] for y, d in ((-0.09, 0), (-0.07, 1), (0.07, 1), (0.09, 0))]
    m.grid("chrome", rows, [[(i * 0.1, r * 0.1) for i in range(len(rail))] for r in range(4)], flip=True)
    m.grid("iron dark", [[q + [0, 0, 0.012] for q in r] for r in rows], [[(i * 0.1, r * 0.1) for i in range(len(rail))] for r in range(4)])
    m.box("paint board", (0, -0.47, -3.49), (0.42, 0.11, 0.012), bevel=0.004)
    for s in (-1, 1):
        lamp(m, front(s * 0.78, 0.0) + [0, 0, -0.02], (0, 0, -1), 0.125, deep=0.10)
        lamp(m, front(s * 0.78, 0.235) + [0, 0, -0.005], (s * 0.1, 0, -1), 0.05, "amber", 0.04)
        lamp(m, front(s * 0.50, -0.30) + [0, 0, -0.10], (0, 0, -1), 0.075, "lamp yellow", 0.10)
        # Mirrors on long arms, handles, steps, wipers.
        foot = shell.touch((s * 1.6, 1.34, -2.62), (-s, 0, 0))
        low = shell.touch((s * 1.6, 0.86, -2.76), (-s, 0, 0))
        arm = np.array([s * 1.34, 1.30, -2.86])
        m.tube("chrome", bent([foot, (foot + arm) / 2 + [0, 0.05, 0], arm]), 0.010, 8)
        m.tube("chrome", bent([low, arm + [0, -0.35, 0], arm]), 0.010, 8)
        m.box("iron dark", arm + [0, -0.12, 0.01], (0.17, 0.27, 0.035), bevel=0.015)
        m.box("mirror", arm + [0, -0.12, 0.030], (0.145, 0.245, 0.006), bevel=0.002)
        a, b = (shell.touch((s * 1.6, 0.62, z), (-s, 0, 0)) for z in (-2.04, -1.90))
        m.tube("chrome", bent([a, a + [s * 0.03, 0, 0.01], b + [s * 0.03, 0, -0.01], b]), 0.010, 8)
        m.box("iron dark", (s * 1.02, -0.50, -1.60), (0.26, 0.04, 0.26), bevel=0.01)
        a, b = front(s * 0.30, 0.90) + [0, 0, -0.012], front(s * 0.58, 1.30) + [0, 0, -0.012]
        m.tube("trim", [a, b], 0.008, 6)
        # Horns and marker lamps on the roof.
        top = shell.touch((s * 0.42, 2.4, -2.62), (0, -1, 0))
        m.lathe("chrome", [(0.012, -0.02), (0.018, 0.02), (0.022, 0.20), (0.04, 0.30), (0.075, 0.35), (0.07, 0.35), (0.0, 0.26)], top + [0, 0.065, 0.12], 24, facing((0, 0.04, -1)), crease=60)
        m.tube("chrome", [top, top + [0, 0.065, 0]], 0.012, 8)
        lamp(m, shell.touch((s * 0.85, 2.4, -2.80), (0, -1, 0)) + [0, 0.02, 0], (0, 0.5, -1), 0.032, "amber", 0.04)
    chassis(m)
    bed(m, -1.26, 3.32, 2.36, 0.10)
    if load:
        cargo(m)
    return m


def chassis(m):
    for s in (-1, 1):
        m.box("iron dark", (s * 0.42, -0.16, 0.35), (0.09, 0.22, 5.9), bevel=0.012)
        # Leaf springs over the axle behind, mudguards.
        for i in range(5):
            long = 1.30 - 0.20 * i
            arc = [(s * 0.55, -0.40 - 0.022 * i + 0.10 * (t / 0.65) ** 2, REAR + t) for t in np.linspace(-long / 2, long / 2, 9)]
            m.tube("iron dark", arc, 0.014, 6)
        ring = [(REAR + 0.62 * np.sin(a), -0.46 + 0.62 * np.cos(a)) for a in np.linspace(-1.15, 1.15, 17)]
        ring = [(z, min(y, -0.01)) for z, y in ring]
        rows = [[(s * x, y, z) for z, y in ring] for x in (0.84, 1.17)]
        uvs = [[(i * 0.08, k * 0.33) for i in range(17)] for k in range(2)]
        m.grid("trim", rows, uvs, flip=s > 0)
        m.grid("trim", np.array(rows) + [0, -0.012, 0], uvs, flip=s < 0)
        m.lathe("iron dark", [(0.0, 0.0), (0.05, 0.0), (0.05, 0.40), (0.0, 0.40)], (s * 0.50, -0.50, REAR), 16, turn(-90 * s, "z"))
        lamp(m, (s * 0.92, -0.14, 3.42), (0, 0, 1), 0.06, "tail lamp", 0.08)
        lamp(m, (s * 0.77, -0.14, 3.42), (0, 0, 1), 0.045, "amber", 0.08)
    for z in (-1.0, 0.0, 1.0, 2.6, 3.28):
        m.box("iron dark", (0, -0.16, z), (0.8, 0.16, 0.08), bevel=0.01)
    m.box("iron dark", (0, -0.14, 3.36), (2.1, 0.16, 0.06), bevel=0.012)
    m.lathe("iron dark", [(0.0, -0.17), (0.17, -0.17), (0.185, 0.0), (0.17, 0.17), (0.0, 0.17)], (0, -0.46, REAR), 24, turn(90, "z"))
    # Hitch, tank on the left, spare wheel on the right.
    m.beam("iron dark", (0, -0.18, 3.36), (0, -0.20, 3.66), 0.10, 0.10)
    m.lathe("chrome", [(0.0, -0.05), (0.035, -0.05), (0.035, 0.0), (0.045, 0.03), (0.03, 0.065), (0.0, 0.075)], (0, -0.17, 3.68), 20)
    m.lathe("alloy", [(0.0, -0.55), (0.20, -0.55), (0.235, -0.52), (0.235, 0.52), (0.20, 0.55), (0.0, 0.55)], (-0.86, -0.38, -0.55), 36, facing((0, 0, 1)), crease=50)
    for z in (-0.85, -0.25):
        m.lathe("iron dark", [(0.237, -0.025), (0.245, -0.02), (0.245, 0.02), (0.237, 0.025)], (-0.86, -0.38, z), 36, facing((0, 0, 1)))
    m.lathe("chrome", [(0.0, 0.0), (0.045, 0.0), (0.045, 0.03), (0.0, 0.035)], (-0.86, -0.15, -0.75), 20)
    m.put(lorry_wheel(), (0.90, -0.42, -0.62), turn(90, "z") @ turn(4), 0.80)
    m.tube("chrome", bent([(0.40, -0.40, -1.5), (0.44, -0.42, 0.6), (0.62, -0.42, 0.95), (1.12, -0.42, 1.0)]), 0.045, 14)


def boards(m, a, b, low, rows, tall=0.155, thick=0.035):
    """A side of planks from `a` to `b`, `(x, z)`, starting at `low`."""
    a, b = np.array([a[0], 0, a[1]]), np.array([b[0], 0, b[1]])
    for i in range(rows):
        y = low + tall * (i + 0.5)
        m.beam("planks", a + [0, y, 0], b + [0, y, 0], thick, tall - 0.008, bevel=0.006)


def bed(m, front, back, wide, floor, rows=3, headboard=6):
    """Floor, sides that fold down, and a higher board behind the cab."""
    half, count = wide / 2, 13
    for i in range(count):
        m.box("planks", (-half + (i + 0.5) * wide / count, floor - 0.03, (front + back) / 2), (wide / count - 0.006, 0.045, back - front), bevel=0.004)
    for z in np.linspace(front + 0.2, back - 0.2, 6):
        m.box("timber", (0, floor - 0.095, z), (wide, 0.085, 0.09), bevel=0.01)
    x = half - 0.02
    boards(m, (-x, front + 0.03), (x, front + 0.03), floor, headboard)
    boards(m, (-x, back - 0.02), (x, back - 0.02), floor, rows)
    for s in (-1, 1):
        boards(m, (s * x, front + 0.05), (s * x, back - 0.05), floor, rows)
        for z in np.linspace(front + 0.06, back - 0.05, 5):
            m.box("iron dark", (s * (x + 0.026), floor + rows * 0.0775, z), (0.018, rows * 0.155 + 0.06, 0.07), bevel=0.004)
            m.lathe("iron dark", [(0.0, 0.0), (0.014, 0.0), (0.012, 0.010), (0.0, 0.012)], (s * (x + 0.035), floor + rows * 0.155 - 0.06, z), 8, facing((s, 0, 0)))
        for z in (back - 0.02, front + 0.03):
            m.box("iron dark", (s * (x - 0.10), floor + rows * 0.0775, z + (0.026 if z > 0 else -0.026)), (0.07, rows * 0.155 + 0.05, 0.018), bevel=0.004)
        m.box("timber", (s * (x - 0.02), floor + headboard * 0.0775, front - 0.02), (0.09, headboard * 0.155 + 0.1, 0.07), bevel=0.01)


def cargo(m):
    """Barrels standing at the front, crates of apples behind them."""
    rng = np.random.default_rng(3)
    for i, (x, z) in enumerate([(-0.76, -0.82), (-0.04, -0.80), (0.70, -0.83), (-0.74, -0.10), (0.02, -0.06), (0.75, -0.11)]):
        m.put(v.barrel(i), (x, 0.10, z), turn(rng.uniform(0, 360)))
    for level in range(2):
        for i in range(3 if level == 0 else 2):
            for k in range(4 if level == 0 else 3):
                kind = "apples red" if (i + k + level) % 2 else "apples green"
                box = v.crate(0.66, 0.36, 0.50, seed=i * 5 + k, apples=kind)
                m.put(box, (-0.72 + 0.72 * i + 0.36 * level + rng.normal(0, 0.01), 0.10 + 0.37 * level, 0.90 + 0.56 * k + 0.1 * level + rng.normal(0, 0.01)), turn(rng.normal(0, 2)))


def lorry_wheel():
    m = v.mesh(91)
    tyre(m, 0.50, 0.30, 0.285, 0.16)
    rim(m, 0.27, 0.29, 8, "paint wheel", dish=0.55, hub=0.42)
    return m


def bale(long=0.95, tall=0.40, deep=0.48, seed=0, size=1.0):
    """Hay tied with two strings; its underside is at y = 0."""
    m, rng = v.mesh(200 + seed), np.random.default_rng(seed)
    long, tall, deep = long * size, tall * size, deep * size
    n = (13, 6, 7)
    for axis in range(3):
        u, w = (axis + 1) % 3, (axis + 2) % 3
        for side in (-1, 1):
            a, b = np.meshgrid(np.linspace(-1, 1, 2 * n[u] + 1), np.linspace(-1, 1, 2 * n[w] + 1), indexing="ij")
            p = np.zeros((*a.shape, 3))
            p[..., axis], p[..., u], p[..., w] = side, a, b
            # Rounded, pulled in under the strings, and a little uneven.
            q = p / np.maximum(np.linalg.norm(p, ord=7, axis=-1, keepdims=True), 1e-9)
            q = q * np.array([long, tall, deep]) / 2
            waist = sum(np.exp(-((q[..., 0] - s * long * 0.24) / (0.03 * size)) ** 2) for s in (-1, 1))
            q[..., 1:] *= (1 - 0.055 * waist)[..., None]
            k = 23 / size + seed
            q += 0.006 * size * np.stack([np.sin(q @ np.array(f) * k + seed) for f in ((1, 2, 3), (3, 1, 2), (2, 3, 1))], -1)
            uv = [np.stack([q[..., i], q[..., j]], -1) + rng.uniform(0, 5, 2) for i, j in ((2, 1), (0, 2), (0, 1))][axis]
            m.grid("hay", q + [0, tall / 2, 0], uv, flip=side < 0)
    for s in (-1, 1):
        x, h, d = s * long * 0.24, tall / 2 * 0.955, deep / 2 * 0.955
        loop = [(x, tall / 2 + h * np.sign(np.sin(t)) * abs(np.sin(t)) ** 0.28, d * np.sign(np.cos(t)) * abs(np.cos(t)) ** 0.28) for t in np.linspace(0, 2 * np.pi, 41)]
        m.tube("rope", loop, 0.006, 6, False)
    return m


def trailer():
    m = v.mesh(92)
    bed(m, -1.90, 1.90, 2.16, 0.08, rows=2, headboard=3)
    for s in (-1, 1):
        m.box("iron dark", (s * 0.40, -0.09, 0), (0.07, 0.12, 3.8), bevel=0.01)
        m.beam("iron dark", (s * 0.40, -0.07, -1.85), (0, -0.06, -2.82), 0.07, 0.08)
        lamp(m, (s * 0.86, -0.03, 1.95), (0, 0, 1), 0.05, "tail lamp", 0.06)
        ring = [(0.35 + 0.45 * np.sin(a), -0.24 + 0.42 * np.cos(a)) for a in np.linspace(-1.2, 1.2, 15)]
        rows = [[(s * x, min(y, 0.02), z) for z, y in ring] for x in (0.86, 1.14)]
        uvs = [[(i * 0.08, k * 0.33) for i in range(15)] for k in range(2)]
        m.grid("trim", rows, uvs, flip=s > 0)
        m.grid("trim", np.array(rows) + [0, -0.01, 0], uvs, flip=s < 0)
    m.tube("iron dark", [(-0.95, -0.24, 0.35), (0.95, -0.24, 0.35)], 0.035, 12)
    m.box("iron dark", (0, -0.03, 1.93), (2.0, 0.12, 0.04), bevel=0.01)
    m.lathe("iron dark", [(0.02, -0.03), (0.055, -0.03), (0.06, 0.02), (0.02, 0.05)], (0, -0.06, -2.88), 20)
    m.tube("iron dark", [(0.12, -0.30, -2.35), (0.12, 0.12, -2.35)], 0.022, 12)
    m.lathe("rubber", [(0.0, -0.03), (0.10, -0.03), (0.11, 0.0), (0.10, 0.03), (0.0, 0.03)], (0.12, -0.36, -2.35), 24, turn(90, "z"))
    rng = np.random.default_rng(6)
    for level, (nx, nz) in enumerate(((2, 7), (2, 6), (1, 5))):
        for i in range(nx):
            for k in range(nz):
                at = ((i - (nx - 1) / 2) * 0.99 + rng.normal(0, 0.015), 0.085 + 0.385 * level, (k - (nz - 1) / 2) * 0.505 + rng.normal(0, 0.012))
                m.put(bale(seed=(i * 7 + k * 3 + level) % 5), at, turn(rng.normal(0, 2) + 180 * (k % 2)))
    return m
