"""An electric guitar, lying on its back: the neck runs along +Y, the strings
look along +Z, the bridge is at the origin."""
import numpy as np

from .shapes import UP, Mesh, unit
from .village import smooth_line

SCALE = 0.648  # bridge to nut, metres
FRONT = np.array([0.0, 0.0, 1.0])

# Right half first, from the neck clockwise seen from the front, millimetres.
BODY = [(30, 205), (52, 214), (74, 243), (96, 262), (116, 254), (124, 226), (117, 190), (107, 150), (106, 112),
        (120, 62), (146, 8), (160, -52), (153, -108), (120, -150), (66, -170), (0, -175), (-66, -171), (-122, -153),
        (-157, -112), (-167, -56), (-156, 2), (-134, 52), (-120, 100), (-122, 146), (-137, 194), (-148, 244),
        (-141, 288), (-120, 303), (-98, 288), (-78, 252), (-56, 222), (-31, 207)]
GUARD = [(29, 196), (50, 200), (74, 226), (92, 244), (106, 236), (111, 214), (104, 184), (92, 146), (92, 108), (104, 66), (126, 14),
         (138, -40), (124, -72), (84, -64), (52, -36), (46, -8), (-46, -8), (-52, 30), (-84, 60), (-104, 104), (-108, 148), (-118, 190), (-124, 226),
         (-104, 238), (-78, 222), (-52, 200), (-30, 196)]
HEAD = [(21, 0), (24, 22), (40, 34), (44, 52), (35, 62), (40, 84), (37, 130), (24, 176), (0, 192), (-22, 186), (-34, 166), (-26, 150),
        (-30, 120), (-30, 70), (-28, 30), (-21, 0)]


def outline(points, steps):
    p = np.array(points, float) / 1000
    n, out = len(p), []
    for i in range(n):
        a, b, c, d = (p[(i + k) % n] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, steps, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    out = np.array(out)
    area = 0.5 * np.sum(out[:, 0] * np.roll(out[:, 1], -1) - np.roll(out[:, 0], -1) * out[:, 1])
    return out if area > 0 else out[::-1]


def fill(line):
    """Triangles of a simple polygon given counter-clockwise (ear clipping)."""
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    left, faces = list(range(len(line))), []
    while len(left) > 3:
        best = None
        for k in range(len(left)):
            i, j, l = left[k - 1], left[k], left[(k + 1) % len(left)]
            a, b, c = line[i], line[j], line[l]
            if cross(a, b, c) <= 1e-12:
                continue
            rest = line[[m for m in left if m not in (i, j, l)]]
            inside = np.ones(len(rest), bool)
            for p, q in ((a, b), (b, c), (c, a)):
                inside &= (q[0] - p[0]) * (rest[:, 1] - p[1]) - (q[1] - p[1]) * (rest[:, 0] - p[0]) >= 0
            if not inside.any():
                size = np.linalg.norm(np.subtract(a, c))
                if best is None or size < best[0]:
                    best = (size, k, (i, j, l))
        if best is None:
            break
        faces.append(best[2])
        del left[best[1]]
    faces.append(tuple(left))
    return faces


def slab(m, material, line, back, front, edge, steps=6, dish=None):
    """`line` made solid between two depths, its edges rounded by `edge`.
    `dish(x, y)` lowers the front, for a carved top."""
    way = np.roll(line, -1, 0) - np.roll(line, 1, 0)
    out = unit(np.column_stack([way[:, 1], -way[:, 0]]))
    rows, normals = [], []
    angles = [*np.linspace(-np.pi / 2, 0, steps), *np.linspace(0, np.pi / 2, steps)]
    for k, a in enumerate(angles):
        depth = (back + edge if k < steps else front - edge) + edge * np.sin(a)
        ring = line - out * edge * (1 - np.cos(a))
        rows.append(np.column_stack([ring, np.full(len(line), depth)]))
        normals.append(np.column_stack([out * np.cos(a), np.full(len(line), np.sin(a))]))
    around = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(line, -1, 0) - line, axis=1))])
    close = lambda r: np.concatenate([r, r[:1]])
    uvs = [[(s, 0.01 * k) for s in around] for k in range(len(rows))]
    points = np.array([close(r) for r in rows])
    m.grid(material, points, uvs, normals=np.array([close(n) for n in normals]))
    faces = np.array(fill(line))
    for ring, side in ((rows[-1], 1), (rows[0], -1)):
        m.add(material, ring, np.tile(FRONT * side, (len(line), 1)), ring[:, :2], faces if side > 0 else faces[:, ::-1])


def tilt_up():
    """Turns a lathe's axis from +Y to +Z."""
    return np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])


def guitar(sizes=None):
    m = Mesh(sizes, 5)
    face = 0.0
    slab(m, "body", outline(BODY, 8), face - 0.044, face, 0.011)
    slab(m, "guard", outline(GUARD, 8), face - 0.0005, face + 0.0024, 0.0011, 3)
    up = tilt_up()

    # Neck: round behind, a flat board of dark wood in front.
    nut, start = SCALE, 0.150
    half = lambda y: np.interp(y, [start, nut], [0.0285, 0.0212])
    ys = np.linspace(start, nut + 0.004, 30)
    rows, angle = [], np.linspace(0, np.pi, 15)
    for y in ys:
        deep = np.interp(y, [start, 0.24, nut], [0.024, 0.021, 0.019])
        rows.append([(half(y) * np.cos(a), y, face + 0.0045 - deep * np.sin(a) ** 0.85) for a in angle])
    m.grid("maple", rows, [[(a * 0.02, y) for a in angle] for y in ys], flip=True)
    rows = [[(half(y) * np.sin(a) / np.sin(0.24), y, face + 0.0088 + 0.10 * (np.cos(a) - 1) * 0.5) for a in np.linspace(-0.24, 0.24, 7)] for y in ys]
    m.grid("board", rows, [[(x[0], y) for x in row] for row, y in zip(rows, ys)])
    for side in (-1, 1):
        m.grid("board", [[(side * half(y), y, face + 0.0045), (side * half(y), y, face + 0.0075)] for y in ys],
               [[(0, y), (0.004, y)] for y in ys], flip=side < 0, normals=np.tile([side, 0, 0], (len(ys), 2, 1)).astype(float))
    frets = [nut - (nut * (1 - 2 ** (-n / 12))) for n in range(1, 22)]
    for y in frets:
        w = half(y)
        m.tube("chrome", [(w * k, y, face + 0.0091 - 0.0012 * k * k) for k in np.linspace(-0.98, 0.98, 7)], 0.0011, 6)
    lines = [nut, *frets]
    for n in (3, 5, 7, 9, 12, 15, 17, 19, 21):
        y = (lines[n] + lines[n - 1]) / 2
        for x in ((-0.011, 0.011) if n == 12 else (0.0,)):
            m.lathe("pearl", [(0.0032, 0.0), (0.0, 0.0002)], (x, y, face + 0.0089 - 0.6 * x * x), 14, up)
    m.box("pearl", (0, nut + 0.0018, face + 0.0085), (0.0425, 0.0036, 0.0075), bevel=0.0008)

    # Head with six tuners in a row.
    top = outline(HEAD, 8) + [0, nut + 0.002]
    slab(m, "maple", top, face - 0.011, face + 0.0035, 0.002, 3)
    pegs = []
    for i in range(6):
        y = nut + 0.040 + i * 0.0235
        x = np.interp(i, [0, 5], [0.028, 0.004]) - 0.029 + 0.004
        x = -0.018 + 0.0035 * i * 0.4
        pegs.append((x, y))
        m.lathe("chrome", [(0.0052, 0.0), (0.0052, 0.0015), (0.0033, 0.003), (0.0028, 0.008), (0.0034, 0.011), (0.0034, 0.015), (0.0, 0.0155)],
                (x, y, face + 0.0035), 16, up)
        m.tube("chrome", [(-0.028, y, face - 0.006), (-0.045, y, face - 0.006)], 0.0024, 10)
        m.lathe("chrome", [(0.0, -0.0035), (0.006, -0.003), (0.0085, 0.0), (0.006, 0.003), (0.0, 0.0035)], (-0.051, y, face - 0.006), 18,
                np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]) @ np.eye(3))

    # Three pickups, the bridge, the knobs, the switch, the jack.
    for y, lean in ((0.147, 0.0), (0.094, 0.0), (0.036, 0.13)):
        spin = np.array([[np.cos(lean), -np.sin(lean), 0], [np.sin(lean), np.cos(lean), 0], [0, 0, 1]])
        shape = np.array([(0.028 * np.sign(np.cos(a)) + 0.008 * np.cos(a), 0.0085 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 49)[:-1]])
        cover = Mesh(sizes)
        slab(cover, "pearl", shape, 0.0, 0.0062, 0.0012, 4)
        for k in range(6):
            cover.lathe("chrome", [(0.0025, 0.006), (0.0025, 0.0068), (0.0, 0.007)], ((k - 2.5) * 0.0104, 0, 0), 14, up)
        m.put(cover, (0, y, face + 0.0022), spin)
    m.box("chrome", (0, -0.012, face + 0.0045), (0.080, 0.040, 0.006), bevel=0.0018)
    for k in range(6):
        x = (k - 2.5) * 0.0105
        m.box("chrome", (x, -0.006, face + 0.0095), (0.0098, 0.024, 0.0055), bevel=0.0014)
        m.lathe("iron", [(0.0012, 0), (0.0012, 0.0035), (0.0, 0.0036)], (x, 0.0015, face + 0.0115), 8, up)
    for x, y in ((0.086, 0.030), (0.104, -0.006), (0.119, -0.043)):
        m.lathe("pearl", [(0.0128, 0.0), (0.0124, 0.003), (0.0095, 0.005), (0.0088, 0.0125), (0.0078, 0.0138), (0.0, 0.0140)], (x, y, face + 0.0024), 30, up)
        for a in np.linspace(0, 2 * np.pi, 30, endpoint=False):
            at = np.array([x + 0.0091 * np.cos(a), y + 0.0091 * np.sin(a), face + 0.0110])
            m.box("pearl", at, (0.0009, 0.0009, 0.0068), bevel=0.0003)
    m.box("iron", (0.083, 0.062, face + 0.0027), (0.004, 0.022, 0.0008), np.array([[0.8, 0.6, 0], [-0.6, 0.8, 0], [0, 0, 1.0]]), 0.0003)
    m.lathe("pearl", [(0.0016, 0.0), (0.0024, 0.009), (0.0034, 0.013), (0.0, 0.016)], (0.084, 0.064, face + 0.0025), 14, up)
    m.lathe("chrome", [(0.019, 0.0), (0.018, 0.0022), (0.011, 0.001), (0.0085, -0.004), (0.0, -0.005)], (0.118, -0.098, face + 0.0003), 30, up)
    arm = smooth_line([(0.027, -0.008, face + 0.010), (0.030, -0.006, face + 0.026), (0.052, 0.020, face + 0.034), (0.090, 0.070, face + 0.036), (0.112, 0.105, face + 0.036)])
    m.tube("chrome", arm, 0.0026, 10)
    m.lathe("pearl", [(0.0, -0.011), (0.0036, -0.010), (0.0043, 0.0), (0.0034, 0.012), (0.0, 0.0135)], arm[-1], 14)
    for px, py in ((0.040, 0.192), (-0.042, 0.194), (-0.110, 0.226), (-0.098, 0.12), (0.104, 0.232), (0.098, 0.13), (0.130, -0.05), (0.085, -0.055), (-0.080, 0.066)):
        m.lathe("chrome", [(0.0030, 0.0), (0.0024, 0.0010), (0.0, 0.0014)], (px, py, face + 0.0023), 12, up)

    # Strings, thick to thin.
    for k in range(6):
        low, high = (k - 2.5) * 0.0105, (k - 2.5) * 0.0071
        px, py = pegs[k]
        m.tube("string", [(low, -0.010, face + 0.0108), (low, 0.0, face + 0.0128), (high, nut, face + 0.0120), (px + 0.003, py, face + 0.0112)],
               [0.00068, 0.00060, 0.00052, 0.00042, 0.00033, 0.00028][k], 6)
    for y, z in ((0.303, -0.022), (-0.1755, -0.022)):
        x = -0.120 if y > 0 else 0.0
        m.lathe("chrome", [(0.0075, 0.0), (0.0045, 0.003), (0.0036, 0.008), (0.0062, 0.013), (0.0062, 0.015), (0.0, 0.0165)], (x, y - (0.001 if y > 0 else -0.001), face + z), 16,
                None if y > 0 else np.diag([1.0, -1.0, -1.0]))
    return m


def stand(sizes=None):
    """Holds a guitar whose lowest point is 0.34 m under the top fork."""
    m = Mesh(sizes, 6)
    tube = lambda *p, r=0.011: m.tube("iron", smooth_line(p), r, 12)
    tube((0, 0.12, -0.10), (0, 0.45, -0.115), (0, 0.80, -0.13), r=0.012)
    for x in (-1, 1):
        tube((0, 0.30, -0.105), (0.13 * x, 0.12, 0.0), (0.21 * x, 0.012, 0.10))
        tube((0, 0.17, -0.10), (0.09 * x, 0.165, -0.06), (0.10 * x, 0.165, 0.045), (0.10 * x, 0.195, 0.055), r=0.008)
        m.tube("rubber", [(0.10 * x, 0.167, -0.045), (0.10 * x, 0.167, 0.04), ], 0.0125, 12)
        m.tube("rubber", [(0.21 * x, 0.014, 0.10), (0.225 * x, 0.012, 0.12)], 0.016, 12)
        tube((0, 0.80, -0.13), (0.028 * x, 0.815, -0.115), (0.036 * x, 0.82, -0.06), r=0.007)
    tube((0, 0.42, -0.11), (0, 0.20, -0.20), (0, 0.014, -0.29))
    m.tube("rubber", [(0, 0.016, -0.285), (0, 0.012, -0.31)], 0.016, 12)
    return m


def amplifier(sizes=None):
    """A valve combo, 0.62 m wide, its front at z = 0."""
    m = Mesh(sizes, 7)
    wide, tall, deep, t = 0.62, 0.52, 0.27, 0.022
    for x in (-1, 1):
        m.box("leather", (x * (wide - t) / 2, tall / 2, -deep / 2), (t, tall, deep), bevel=0.007)
    for y in (t / 2, tall - t / 2):
        m.box("leather", (0, y, -deep / 2), (wide, t, deep), bevel=0.007)
    m.box("grille", (0, 0.205, -0.022), (wide - 2 * t, 0.36, 0.02), bevel=0.004)
    m.box("leather", (0, 0.205, -deep + 0.03), (wide - 2 * t, 0.38, 0.03))
    m.box("iron", (0, 0.443, -0.025), (wide - 2 * t, 0.085, 0.02), bevel=0.003)
    for i in range(7):
        m.lathe("pearl", [(0.0135, 0), (0.0125, 0.004), (0.0088, 0.006), (0.0082, 0.016), (0.0, 0.0165)], (-0.22 + i * 0.058, 0.443, -0.014), 24, tilt_up())
    m.lathe("glow red", [(0.008, 0), (0.0075, 0.005), (0.0, 0.009)], (0.235, 0.443, -0.014), 16, tilt_up())
    m.tube("leather", smooth_line([(-0.12, tall + 0.002, -deep / 2), (-0.10, tall + 0.024, -deep / 2), (0.10, tall + 0.024, -deep / 2), (0.12, tall + 0.002, -deep / 2)]), 0.009, 10)
    for x in (-1, 1):
        for z in (-0.02, -deep + 0.02):
            m.box("chrome", (x * (wide / 2 - 0.012), tall - 0.012, z), (0.032, 0.032, 0.032), bevel=0.009)
            m.box("rubber", (x * (wide / 2 - 0.05), -0.0, z * 0.9 - 0.01), (0.04, 0.03, 0.04))
    m.box("chrome", (-0.19, 0.335, -0.010), (0.12, 0.022, 0.003), bevel=0.001)
    return m
