"""An old stone hall with a timber room beside it, and what stands in them."""
import numpy as np

from .shapes import UP, turn
from .village import gable_roof, mesh, smooth_line, tiles

WALL = 0.3


def tall_window(wide=1.0, tall=2.5):
    """Lead between small panes: daylight on the inner side (+Z), dark outside.
    The lower middle of the opening is at the origin."""
    m = mesh()
    m.polygon("daylight", [(-wide / 2, 0, 0.01), (wide / 2, 0, 0.01), (wide / 2, tall, 0.01), (-wide / 2, tall, 0.01)])
    m.polygon("window dark", [(wide / 2, 0, -0.01), (-wide / 2, 0, -0.01), (-wide / 2, tall, -0.01), (wide / 2, tall, -0.01)])
    for x in (-wide / 2 + 0.03, 0, wide / 2 - 0.03):
        m.box("stone", (x, tall / 2, 0), (0.09, tall, 0.12), bevel=0.015)
    for y in (0.03, tall * 0.72, tall - 0.03):
        m.box("stone", (0, y, 0), (wide, 0.09, 0.11), bevel=0.015)
    for x in np.arange(-wide / 2 + 0.03, wide / 2, (wide - 0.06) / 6):
        m.box("iron", (x, tall / 2, 0), (0.013, tall, 0.03), bevel=0.0)
    for y in np.arange(0.2, tall, 0.22):
        m.box("iron", (0, y, 0), (wide, 0.013, 0.03), bevel=0.0)
    return m


def hall(low, high, tall, door, window_rows):
    """Four walls around the box `low`..`high` (x, z), the door (middle x,
    width, height) in the front (+Z) wall. `window_rows`: `(wall, along)`
    pairs, wall being "west", "back" or "front"."""
    (x0, z0), (x1, z1) = low, high
    m, t = mesh(61), WALL
    middle, wide, high_ = door
    walls = {"front": ((x0 - t, z1 + t), (1, 0, 0), x1 - x0 + 2 * t, 0), "back": ((x1 + t, z0 - t), (-1, 0, 0), x1 - x0 + 2 * t, 180),
             "west": ((x0 - t, z0 - t), (0, 0, 1), z1 - z0 + 2 * t, 270), "east": ((x1 + t, z1 + t), (0, 0, -1), z1 - z0 + 2 * t, 90)}
    w, h, sill = 1.0, 2.5, 2.55
    top = tall + 0.35
    for name, (corner, right, long, _) in walls.items():
        right, corner = np.array(right, float), np.array([corner[0], 0.0, corner[1]])
        out = np.cross(right, UP)
        places = [along_ for wall, along_ in window_rows if wall == name]
        holes = [(a - w / 2, sill, w, h) for a in places]
        inner = [(a - w / 2 - t, sill, w, h) for a in places]
        if name == "front":
            holes.append((middle - wide / 2 - corner[0], 0.0, wide, high_))
            inner.append((middle - wide / 2 - corner[0] - t, 0.0, wide, high_))
        m.wall("masonry", corner, right, long, top, holes, t / 2)
        # The inner skin runs the other way round.
        end = corner + right * (long - t) - out * t
        m.wall("masonry", end, -right, long - 2 * t, tall, [(long - 2 * t - a - ww, b, ww, hh) for a, b, ww, hh in inner], t / 2)
        for a in places:
            m.put(tall_window(w, h), corner + right * a + UP * sill - out * t / 2, turn(180) @ np.column_stack([right, UP, out]))
            m.box("stone", corner + right * a + UP * (sill - 0.06), np.abs(right) * (w + 0.3) + UP * 0.12 + np.abs(out) * 0.22, bevel=0.02)
            m.box("stone", corner + right * a + UP * (sill + h + 0.1), np.abs(right) * (w + 0.5) + UP * 0.24 + np.abs(out) * 0.12, bevel=0.02)
    # Corner stones, a doorway of dressed stone.
    for x in (x0 - t, x1 + t):
        for z in (z0 - t, z1 + t):
            for i in range(int(top / 0.42)):
                a, b = (0.62, 0.40) if i % 2 else (0.40, 0.62)
                m.box("stone", (x - np.sign(x - middle) * (a / 2 - 0.03), 0.21 + i * 0.42, z - np.sign(z - (z0 + z1) / 2) * (b / 2 - 0.03)), (a, 0.41, b), bevel=0.02)
    for side in (-1, 1):
        for i in range(6):
            a = 0.36 if i % 2 else 0.28
            m.box("stone", (middle + side * (wide / 2 + a / 2 - 0.02), (i + 0.5) * high_ / 6, z1 + t / 2), (a, high_ / 6 - 0.01, t + 0.10), bevel=0.02)
        # The door stands open against the wall.
        for i in range(5):
            m.box("shutter", (middle + side * (wide / 2 + 0.42 + i * 0.19), high_ / 2, z1 + t + 0.13), (0.184, high_ - 0.06, 0.06), bevel=0.008)
        for y in (0.5, high_ - 0.5):
            m.box("iron", (middle + side * (wide / 2 + 0.78), y, z1 + t + 0.168), (0.86, 0.07, 0.014), bevel=0.004)
    m.box("stone", (middle, high_ + 0.2, z1 + t / 2), (wide + 0.9, 0.4, t + 0.14), bevel=0.03)
    m.box("stone", (middle, 0.0, z1 + t + 0.25), (wide + 0.8, 0.08, 1.0), bevel=0.02)
    # Flagstones, a ceiling on beams.
    for i in range(12):
        for j in range(16):
            long, deep = (x1 - x0) / 12, (z1 - z0) / 16
            m.box("stone", (x0 + (i + 0.5) * long, 0.01, z0 + (j + 0.5) * deep), (long - 0.012, 0.06, deep - 0.012), bevel=0.008, grain=0)
    for i in range(40):
        long = (x1 - x0) / 40
        m.box("planks", (x0 + (i + 0.5) * long, tall + 0.02, (z0 + z1) / 2), (long - 0.006, 0.04, z1 - z0), bevel=0.004)
    for z in np.linspace(z0 + 0.95, z1 - 0.95, 6):
        m.box("timber", ((x0 + x1) / 2, tall - 0.16, z), (x1 - x0, 0.32, 0.26), bevel=0.02)
        for x, s in ((x0, 1), (x1, -1)):
            m.beam("timber", (x + s * 0.02, tall - 1.3, z), (x + s * 1.1, tall - 0.3, z), 0.2, 0.2)
            m.box("stone", (x + s * 0.12, tall - 1.38, z), (0.26, 0.2, 0.3), bevel=0.03)
    # Roof.
    across, back = x1 - x0 + 2 * t, z1 - z0 + 2 * t
    roof = mesh(62)
    rise = 4.6
    gable_roof(roof, across, back, 0.0, rise, seed=7)
    m.put(roof, ((x0 + x1) / 2, top, z1 + t))
    for z, s in ((z1 + t, 1), (z0 - t, -1)):
        corners = [(x0 - t, top, z), (x1 + t, top, z), ((x0 + x1) / 2, top + rise, z)]
        m.polygon("masonry", corners[::s])
    m.lathe("stone", [(0.62, 0.0), (0.74, 0.0), (0.74, 0.14), (0.62, 0.14)], ((x0 + x1) / 2, top + 1.6, z1 + t - 0.02), 36, turn(90, "x"))
    m.lathe("window dark", [(0.62, 0.05), (0.0, 0.05)], ((x0 + x1) / 2, top + 1.6, z1 + t - 0.02), 36, turn(90, "x"))
    for i in range(4):
        way = turn(45 * i, "z") @ np.array([0.62, 0, 0])
        at = np.array([(x0 + x1) / 2, top + 1.6, z1 + t + 0.05])
        m.beam("stone", at - way, at + way, 0.07, 0.07)
    return m


def column(tall=6.0, r=0.27):
    m = mesh(63)
    m.box("stone", (0, 0.10, 0), (0.70, 0.22, 0.70), bevel=0.03)
    m.lathe("stone", [(0.35, 0.21), (0.355, 0.27), (0.31, 0.33), (0.31, 0.36), (r + 0.01, 0.42), (r, 0.5), (r * 0.93, tall - 0.95), (r * 0.93, tall - 0.9),
                      (r * 1.08, tall - 0.87), (r * 1.08, tall - 0.82), (r * 0.95, tall - 0.78), (0.34, tall - 0.55)], sides=32, crease=40)
    m.box("stone", (0, tall - 0.44, 0), (0.70, 0.22, 0.70), bevel=0.035)
    m.box("timber", (0, tall - 0.32, 0), (0.9, 0.12, 0.34), bevel=0.02)
    return m


def chandelier(r=0.85, chain=1.4, candles=10):
    """An iron ring with candles, its middle at the origin. Returns the mesh."""
    m = mesh(64)
    ring = lambda k, y: [(k * np.cos(a), y, k * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 49)]
    m.tube("iron", ring(r, 0.0), 0.022, 8, False)
    m.tube("iron", ring(r * 0.45, 0.0), 0.016, 8, False)
    for i in range(candles):
        a = 2 * np.pi * i / candles
        way = np.array([np.cos(a), 0, np.sin(a)])
        m.lathe("iron", [(0.0, 0.0), (0.055, 0.02), (0.05, 0.035), (0.0, 0.03)], way * r, 14)
        m.lathe("candle", [(0.022, 0.03), (0.022, 0.18), (0.0, 0.175)], way * r, 12)
        m.lathe("glow", [(0.0, 0.18), (0.012, 0.205), (0.0, 0.25)], way * r, 8, crease=80)
        if chain and i % 2 == 0:
            m.tube("iron", [way * r, way * 0.02 + UP * 0.75], 0.009, 6)
            m.tube("iron", [way * r * 0.45, way * r], 0.012, 6)
    if chain:
        m.tube("iron", [(0, 0.7, 0), (0, chain, 0)], 0.014, 8)
    return m


def banner(wide=1.1, tall=2.6, mark="glazed white"):
    """Hangs from a pole; the wall is behind it at z = 0."""
    m = mesh(65)
    m.tube("iron", [(-wide / 2 - 0.12, 0, 0.09), (wide / 2 + 0.12, 0, 0.09)], 0.016, 10)
    xs, ys = np.linspace(-wide / 2, wide / 2, 17), np.linspace(0, 1, 14)
    skin = [[(x, -y * (tall - 0.38 * abs(x) / (wide / 2)), 0.09 + 0.022 * np.sin(x * 14 + 0.6) * (0.2 + y)) for x in xs] for y in ys]
    m.grid("blanket", skin, [[(x, -y * tall) for x in xs] for y in ys], flip=True)
    for y, size in ((0.26, 0.20), (0.42, 0.34), (0.58, 0.20)):
        m.box(mark, (0, -tall * y, 0.122), (size, size, 0.012), turn(45, "z"), 0.003)
    return m


def carpet(wide, long):
    m = mesh(66)
    m.box("blanket", (0, 0.006, 0), (wide, 0.012, long), bevel=0.004)
    for x in (-wide / 2 + 0.09, wide / 2 - 0.09):
        m.box("rope", (x, 0.0085, 0), (0.05, 0.012, long), bevel=0.003)
    return m


def font(r=0.42, tall=0.95):
    """A round stone basin; the water stands at `tall` - 0.05."""
    m = mesh(67)
    m.lathe("stone", [(0.34, 0.0), (0.34, 0.12), (0.24, 0.18), (0.15, 0.26), (0.15, 0.48), (0.24, 0.56), (r - 0.02, 0.70), (r, 0.76), (r, tall), (r - 0.07, tall),
                      (r - 0.10, 0.80), (0.0, 0.74)], sides=40, crease=40)
    return m


def horn(long=0.55, r=0.24):
    """A loudspeaker on a wall, blowing along +Z and a little down."""
    m = mesh(68)
    lean = turn(8, "x")
    t = np.linspace(0, 1, 14)
    bell = [(0.045 + (r - 0.045) * k**2.2, 0.12 + long * k) for k in t]
    m.lathe("machine grey", bell, (0, 0, 0), 32, lean @ turn(90, "x"), crease=60)
    m.lathe("machine grey", [(a - 0.006, b) for a, b in bell[::-1]], (0, 0, 0), 32, lean @ turn(90, "x"), crease=60)
    m.lathe("iron", [(0.0, -0.06), (0.085, -0.05), (0.085, 0.09), (0.05, 0.13), (0.0, 0.13)], (0, 0, 0), 24, lean @ turn(90, "x"))
    m.tube("iron", smooth_line([(0, -0.08, 0.0), (0, -0.20, -0.02), (0, -0.24, -0.16)]), 0.016, 8)
    m.box("iron", (0, -0.24, -0.15), (0.12, 0.16, 0.02), bevel=0.004)
    return m


# --- The timber room --------------------------------------------------------

def timber_room(low, high, tall, window):
    """Boards inside and out around `low`..`high` (x, z), its west side open to
    the hall's wall. `window`: (x0, x1, y0, y1) in the front, without glass."""
    (x0, z0), (x1, z1) = low, high
    m, rng, t = mesh(71), np.random.default_rng(71), WALL
    a0, a1, y0, y1 = window

    def boards(corner, right, long, height, inside):
        """Lying boards inside, upright ones with battens outside."""
        corner, right = np.array(corner, float), np.array(right, float)
        out = np.cross(right, UP)
        hole = lambda x, y: abs(right[0]) > 0.5 and corner[2] > z1 - 0.01 and a0 < (corner + right * x)[0] < a1 and y0 < y < y1
        if inside:
            step = 0.2
            for y in np.arange(0, height - 0.01, step):
                cuts = [0.0, long]
                if abs(right[0]) > 0.5 and corner[2] > z1 - 0.01 and y0 - 0.02 <= y < y1 - 0.02:
                    cuts = [0.0, *sorted(abs(e - corner[0]) for e in (a0, a1)), long]
                for a, b in zip(cuts[::2], cuts[1::2]):
                    m.box("planks", corner + right * (a + b) / 2 + UP * (y + step / 2) - out * 0.02,
                          np.abs(right) * (b - a) + UP * (step - 0.006) + np.abs(out) * 0.04, bevel=0.006, grain=0 if abs(right[0]) > 0.5 else 2)
        else:
            step = 0.21
            for x in np.arange(0, long - 0.05, step):
                spans = [(0, y0), (y1, height)] if hole(x + step / 2, (y0 + y1) / 2) else [(0, height)]
                for a, b in spans:
                    m.box("grey boards", corner + right * (x + step / 2) + UP * (a + b) / 2 - out * 0.02,
                          np.abs(right) * (step - 0.006) + UP * (b - a) + np.abs(out) * 0.04, bevel=0.005, grain=1)
                    m.box("grey boards", corner + right * x + UP * (a + b) / 2 + out * 0.012,
                          np.abs(right) * 0.05 + UP * (b - a) + np.abs(out) * 0.028, bevel=0.005, grain=1)

    wide, deep = x1 - x0, z1 - z0
    boards((x0, 0, z1), (0, 0, -1), deep, 0.0, True)
    boards((x1, 0, z0), (0, 0, 1), deep, tall, True)
    boards((x0, 0, z0), (1, 0, 0), wide, tall, True)
    boards((x1, 0, z1), (-1, 0, 0), wide, tall, True)
    boards((x0, 0, z1 + t), (1, 0, 0), wide + t, tall + 0.2, False)
    boards((x1 + t, 0, z1 + t), (0, 0, -1), deep + 2 * t, tall + 0.2, False)
    boards((x1 + t, 0, z0 - t), (-1, 0, 0), wide + t, tall + 0.2, False)
    # Window frame, shutters, a sill.
    mx, w, h = (a0 + a1) / 2, a1 - a0, y1 - y0
    for x in (a0 - 0.01, a1 + 0.01):
        m.box("timber", (x, (y0 + y1) / 2, z1 + t / 2), (0.10, h + 0.1, t + 0.12), bevel=0.01, grain=1)
    m.box("timber", (mx, y1 + 0.02, z1 + t / 2), (w + 0.3, 0.12, t + 0.14), bevel=0.01, grain=0)
    m.box("timber", (mx, y0 - 0.02, z1 + t / 2 + 0.03), (w + 0.3, 0.09, t + 0.24), bevel=0.01, grain=0)
    for side in (-1, 1):
        for i in range(4):
            m.box("shutter", (mx + side * (w / 2 + 0.17 + i * 0.19), (y0 + y1) / 2, z1 + t + 0.07), (0.184, h, 0.03), bevel=0.006)
        for y in (y0 + 0.2, y1 - 0.2):
            m.box("shutter", (mx + side * (w / 2 + 0.455), y, z1 + t + 0.095), (0.72, 0.09, 0.025), bevel=0.006)
    # Floor, ceiling, beams.
    for i in range(27):
        step = deep / 27
        m.box("planks", ((x0 + x1) / 2, 0.02, z0 + (i + 0.5) * step), (wide, 0.06, step - 0.006), bevel=0.005, grain=0)
    for i in range(20):
        step = wide / 20
        m.box("planks", (x0 + (i + 0.5) * step, tall + 0.02, (z0 + z1) / 2), (step - 0.006, 0.04, deep), bevel=0.004)
    for z in np.linspace(z0 + 0.7, z1 - 0.7, 4):
        m.box("timber", ((x0 + x1) / 2, tall - 0.09, z), (wide, 0.18, 0.16), bevel=0.015)
    # A roof that leans on the hall.
    rise, over = 1.5, 0.45
    run = wide + t
    way = np.array([-run, rise, 0]) / np.hypot(run, rise)
    long = np.hypot(run, rise) + over
    eaves = np.array([x1 + t, tall + 0.24, 0]) - way * over
    out = np.array([rise, run, 0]) / np.hypot(run, rise)
    front, back = z1 + t + 0.45, z0 - t - 0.35
    m.box("planks", eaves + way * long / 2 + out * 0.06 + [0, 0, (front + back) / 2], (long, 0.035, front - back), np.column_stack([way, out, np.cross(way, out)]), 0.004, grain=0)
    for z in np.arange(back + 0.1, front, 0.62):
        m.beam("timber", eaves + [0, 0, z], eaves + way * long + [0, 0, z], 0.10, 0.12)
    tiles(m, eaves + out * 0.085 + [0, 0, front], np.array([0, 0, -1.0]), way, front - back, long - 0.02, 72)
    for z, s in ((z1 + t, 1), (z0 - t, -1)):
        corners = [(x0, tall + 0.15, z), (x1 + t, tall + 0.15, z), (x0, tall + 0.24 + rise, z)]
        m.polygon("grey boards", corners[::s])
    return m


def radio(wide=0.6, tall=0.35, deep=0.3):
    """An old wooden set around its middle, looking along +Z."""
    m, f = mesh(72), deep / 2
    m.box("varnish", (0, 0, 0), (wide, tall - 0.02, deep), bevel=0.045, grain=0)
    m.box("canvas", (-wide * 0.17, 0.015, f), (wide * 0.52, tall * 0.68, 0.008), bevel=0.003)
    for i in range(5):
        m.box("varnish", (-wide * 0.17 - 0.12 + i * 0.06, 0.015, f + 0.006), (0.012, tall * 0.68, 0.012), bevel=0.004)
    m.box("dial", (wide * 0.29, 0.07, f), (wide * 0.27, 0.10, 0.010), bevel=0.003)
    m.box("brass", (wide * 0.27, 0.07, f + 0.008), (0.004, 0.09, 0.004), bevel=0.001)
    for x in (0.20, 0.36):
        m.lathe("brass", [(0.026, 0.0), (0.026, 0.02), (0.022, 0.026), (0.0, 0.026)], (wide * x + 0.01, -0.07, f), 24, turn(90, "x"))
    m.tube("brass", [(wide * 0.42, tall / 2 - 0.02, -0.08), (wide * 0.62, tall / 2 + 0.55, -0.10)], 0.0035, 6)
    for x in (-wide / 2 + 0.07, wide / 2 - 0.07):
        m.box("varnish", (x, -tall / 2 + 0.005, 0), (0.05, 0.02, deep - 0.06), bevel=0.004)
    return m


def generator():
    """An engine and a dynamo on a sledge, 1.2 x 1.0 x 1.0 m around its middle."""
    m = mesh(73)
    for z in (-0.32, 0.32):
        m.box("iron", (0, -0.45, z), (1.2, 0.09, 0.08), bevel=0.01)
        m.tube("iron", smooth_line([(-0.58, -0.42, z), (-0.58, 0.25, z), (-0.48, 0.36, z), (0.48, 0.36, z), (0.58, 0.25, z), (0.58, -0.42, z)]), 0.022, 10)
    for x in (-0.4, 0.4):
        m.box("iron", (x, -0.42, 0), (0.08, 0.07, 0.72), bevel=0.01)
    lie = turn(90, "z")
    m.box("machine green", (-0.22, -0.18, 0), (0.42, 0.44, 0.40), bevel=0.03)
    for i in range(7):
        m.box("machine grey", (-0.22, 0.07 + i * 0.028, 0), (0.30, 0.012, 0.32), bevel=0.003)
    m.box("machine green", (-0.22, 0.28, 0), (0.24, 0.05, 0.26), bevel=0.015)
    m.lathe("machine green", [(0.0, -0.55), (0.19, -0.54), (0.23, -0.50), (0.23, -0.14), (0.19, -0.08), (0.10, -0.05), (0.10, 0.02)], (0, -0.17, 0), 32, lie)
    for i in range(12):
        a = 2 * np.pi * i / 12
        m.box("machine grey", (0.32, -0.17 + 0.232 * np.cos(a), 0.232 * np.sin(a)), (0.30, 0.02, 0.018), turn(np.degrees(a), "x"), bevel=0.004)
    m.lathe("machine grey", [(0.0, 0.42), (0.20, 0.42), (0.20, 0.48), (0.05, 0.50), (0.0, 0.50)], (0, -0.17, 0), 30, lie)
    m.lathe("rocket red", [(0.0, -0.34), (0.11, -0.33), (0.13, -0.30), (0.13, 0.14), (0.11, 0.17), (0.0, 0.18)], (0.12, 0.24, 0.0), 28, lie)
    m.lathe("brass", [(0.03, 0.0), (0.03, 0.03), (0.0, 0.035)], (0.2, 0.365, 0), 18)
    m.tube("iron", smooth_line([(-0.22, 0.16, -0.18), (-0.22, 0.18, -0.30), (-0.22, 0.30, -0.34), (-0.22, 0.46, -0.34)]), 0.028, 12)
    m.box("machine grey", (0.3, 0.05, 0.26), (0.30, 0.20, 0.10), bevel=0.012)
    for x in (0.23, 0.37):
        m.lathe("glazed white", [(0.0, 0.0), (0.045, 0.0), (0.045, 0.012), (0.0, 0.012)], (x, 0.08, 0.31), 24, turn(90, "x"))
        m.lathe("brass", [(0.045, 0.0), (0.052, 0.0), (0.052, 0.018), (0.045, 0.018)], (x, 0.08, 0.31), 24, turn(90, "x"))
        m.box("iron", (x + 0.008, 0.088, 0.325), (0.004, 0.04, 0.003), turn(-30, "z"), 0.0)
    return m
