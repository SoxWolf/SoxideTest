"""What stands around the level: the mill, the tower, trees, the river."""

import math

import numpy as np

from .canvas import Canvas, blurred, curve, mix, rgb, smooth
from .noise import noise
from .plants import blades, fir, leaves
from .things import DARK_OAK, IRON, OAK, PALE, board, grain, nail

STRAW = rgb("cdb27c")
GLOW = rgb("ffcf6e")


def _stonework(c, seed, high, long, light, dark, moss=0.5):
    """Walls of rough stone over the whole canvas."""
    x, y = c.grid()
    shape = c.alpha.shape
    per = lambda n: (max(1, int(shape[0] / c.scale * n)), max(1, int(shape[1] / c.scale * n)))
    wobble, lump, fine = noise(seed, shape, per(3), 3), noise(seed + 1, shape, per(1.5), 4), noise(seed + 2, shape, per(14), 3)
    v = y / high + wobble * 0.12
    row = np.floor(v)
    u = (x + wobble * 0.05) / long + row * 0.5 + 0.23 * np.sin(row * 2.4 + seed)
    block = np.floor(u)
    a, b = u - block, v - row
    seam = np.minimum(np.minimum(a, 1 - a) * long, np.minimum(b, 1 - b) * high) + fine * 0.006
    pick = np.sin(block * 12.99 + row * 78.23 + seed) * 43758.5
    pick -= np.floor(pick)
    paint = mix(dark, light, pick) * (1 + lump * 0.14 + fine * 0.09)[..., None]
    rim = high * 0.13
    paint = mix(paint, rgb("f0cfa0"), smooth(rim, rim * 0.4, seam) * smooth(0.55, 0.95, b) * 0.45)
    paint = mix(paint, dark * 0.35, smooth(rim * 0.55, rim * 0.2, seam) * 0.9)
    return mix(paint, rgb("66803f"), smooth(0.25, 0.7, lump + moss - 0.5) * smooth(rim * 1.4, rim * 0.3, seam) * 0.7)


def _ivy(c, strands, seed):
    random = np.random.default_rng(seed)
    dark, light = [], []
    for x, y, length in strands:
        points, side = [(x, y)], random.uniform(0, 6)
        for k in range(1, int(length / 0.12)):
            points.append((x + 0.10 * math.sin(k * 0.55 + side), y - k * 0.12))
        c.put(c.line(points, 0.03, 0.012), rgb("3a2f28"))
        for px, py in points:
            for _ in range(7):
                lx, ly, r = px + random.uniform(-0.16, 0.16), py + random.uniform(-0.08, 0.08), random.uniform(0.03, 0.055)
                (light if random.uniform(0, 1) < 0.45 else dark).append([(lx, ly + r), (lx - r, ly), (lx, ly - r * 1.3), (lx + r, ly)])
    for group, color in ((dark, "3c6238"), (light, "7fa048")):
        c.put(c.mask(lambda d: [d.polygon(c.pixels(p), 255) for p in group]), rgb(color))


def ivy():
    """Hangs down a wall, from the upper edge of the picture."""
    c = Canvas(1.6, 4.4, (-0.8, -4.2))
    _ivy(c, [(-0.45, 0.0, 2.2), (-0.15, 0.05, 3.9), (0.15, 0.0, 3.0), (0.42, 0.05, 1.6)], 505)
    return c


def _window(c, x, y, w, h):
    """A window with a light behind it."""
    far = np.hypot((c.grid()[0] - x) / w, (c.grid()[1] - y) / h)
    c.tint(np.exp(-(far / 1.1) ** 2), GLOW, 0.4)
    c.solid(c.box(x - w / 2 - 0.07, y - h / 2 - 0.07, w + 0.14, h + 0.14, 0.03), DARK_OAK, 0.03)
    pane = c.box(x - w / 2, y - h / 2, w, h)
    c.put(pane, mix(rgb("ffb84e"), rgb("fff2bd"), smooth(0.9, 0.0, far)))
    c.put(c.line([(x, y - h / 2), (x, y + h / 2)], 0.035), DARK_OAK)
    for k in (-0.17, 0.17):
        c.put(c.line([(x - w / 2, y + h * k), (x + w / 2, y + h * k)], 0.03), DARK_OAK)
    c.solid(c.box(x - w / 2 - 0.13, y - h / 2 - 0.12, w + 0.26, 0.07, 0.02), OAK, 0.02)


def _roof(c, outline, seed):
    """Rows of wooden shingles."""
    x, y = c.grid()
    mask = c.polygon(outline)
    high, long = 0.17, 0.19
    row = np.floor(y / high)
    u = x / long + (row % 2) * 0.5 + 0.12 * np.sin(row * 3.1)
    b, a = y / high - row, u - np.floor(u)
    pick = np.sin(np.floor(u) * 12.99 + row * 78.23) * 43758.5
    pick -= np.floor(pick)
    paint = mix(rgb("8c4a38"), rgb("b8674a"), pick)
    paint = paint * (1 + noise(seed, x.shape, (20, 26), 4) * 0.12)[..., None]
    paint = mix(paint, rgb("3a1f2a"), smooth(0.62, 1.0, b) * 0.65 + smooth(0.10, 0.03, np.minimum(a, 1 - a)) * 0.5)
    paint = mix(paint, rgb("ffc58a"), smooth(0.24, 0.06, b) * 0.35)
    paint = mix(paint, rgb("6f7f3e"), smooth(0.35, 0.8, noise(seed + 1, x.shape, (5, 6), 4)) * 0.6)
    c.put(mask, paint)
    return mask


def mill():
    """The house of the mill; the wheel is a picture of its own."""
    c = Canvas(9.0, 8.4, (-4.5, -0.6))
    x, y = c.grid()
    # The chimney, behind the roof.
    stack = c.box(1.35, 5.2, 0.62, 2.0)
    c.solid(stack, rgb("9a857a"), 0.06, texture=grain(c, 510, (20, 20), 0.2))
    c.tint(stack, _stonework(c, 511, 0.17, 0.3, rgb("b09a88"), rgb("7c6c6c"), 0.2), 0.9)
    c.solid(c.box(1.27, 7.1, 0.78, 0.14, 0.02), rgb("7c6c6c"), 0.04)
    # The ground floor of stone, the upper one of timber and plaster.
    base = c.box(-2.7, -0.6, 5.4, 2.9)
    c.put(base, _stonework(c, 520, 0.30, 0.52, rgb("ab998b"), rgb("7b6f74"), 0.45))
    upper = c.box(-2.85, 2.2, 5.7, 2.2)
    plaster = noise(530, x.shape, (12, 14), 5)
    c.put(upper, mix(rgb("dcc4a0"), rgb("b99a80"), smooth(-0.3, 0.7, plaster)))
    gable = c.polygon([(-2.85, 4.3), (2.85, 4.3), (2.85, 4.75), (0.0, 7.1), (-2.85, 4.75)])
    c.put(gable, mix(rgb("dcc4a0"), rgb("b99a80"), smooth(-0.3, 0.7, plaster)))
    c.tint(np.maximum(upper, gable), rgb("4a3444"), smooth(-1.0, 3.2, x) * 0.45)
    c.tint(base, rgb("2c2438"), smooth(-1.0, 3.2, x) * 0.40)
    beams = [((-2.78, 2.2), (-2.78, 4.4)), ((2.78, 2.2), (2.78, 4.4)), ((-0.95, 2.2), (-0.95, 4.4)), ((0.95, 2.2), (0.95, 4.4)),
             ((-2.7, 2.3), (-1.0, 4.3)), ((2.7, 2.3), (1.0, 4.3)), ((-1.75, 4.4), (-1.75, 5.2)), ((1.75, 4.4), (1.75, 5.2)),
             ((0.0, 5.5), (0.0, 6.7)), ((-2.85, 4.38), (2.85, 4.38)), ((-1.45, 5.45), (1.45, 5.45))]
    timber = c.lines([(b, 0.15, 0.15) for b in beams])
    c.shadow(timber * np.maximum(upper, gable), (0.03, -0.04), 0.04, 0.5)
    c.solid(timber, DARK_OAK, 0.04, texture=grain(c, 540, (30, 30), 0.2))
    board(c, -3.0, 2.12, 6.0, 0.2, mix(DARK_OAK, OAK, 0.4), 541)
    _window(c, -0.02, 3.35, 0.95, 1.05)
    _window(c, 0.0, 4.95, 0.5, 0.55)
    _window(c, 1.75, 1.15, 0.62, 0.72)
    # The roof: two slopes seen from the front, over the gable.
    for side in (-1, 1):
        eave = [(side * 3.45, 3.98), (side * 3.62, 4.16), (0.0, 7.42), (0.0, 7.02)]
        shade = c.polygon(eave)
        c.shadow(shade, (0.02, -0.16), 0.10, 0.6)
        _roof(c, eave, 550)
        c.solid(c.line([(side * 3.52, 3.98), (0.0, 7.05)], 0.12), mix(DARK_OAK, OAK, 0.5), 0.04)
        c.solid(c.line([(side * 3.62, 4.18), (0.0, 7.45)], 0.10), rgb("a55b44"), 0.04)
    # A small roof over the door.
    door = np.maximum(c.box(0.05, -0.6, 0.95, 1.9), c.ellipse(0.525, 1.3, 0.475, 0.32))
    c.solid(door, DARK_OAK, 0.05, texture=grain(c, 560, (8, 60), 0.3))
    for px in (0.28, 0.52, 0.76):
        c.tint(c.line([(px, -0.6), (px, 1.5)], 0.014), rgb("2c1b1c"), 0.8)
    _ivy(c, [(-2.55, 2.2, 1.6), (-2.2, 2.15, 1.0), (2.5, 4.3, 2.4), (2.3, 4.2, 1.3), (2.62, 2.2, 1.8)], 570)
    # The dusk lies a little on all of it: it stands across the river.
    c.tint(np.ones_like(c.alpha), rgb("e8b98a"), 0.14)
    return c


def wheel():
    """The wheel of the mill, 4.4 across."""
    c = Canvas(4.6, 4.6, (-2.3, -2.3))
    wood = grain(c, 580, (30, 30), 0.22)
    spokes = [([(0, 0), (math.cos(a) * 1.9, math.sin(a) * 1.9)], 0.15, 0.13) for a in np.arange(8) * math.tau / 8]
    c.solid(c.lines(spokes), OAK, 0.04, texture=wood)
    for k in range(16):
        a = k * math.tau / 16 + 0.1
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        at = lambda r, s: (u[0] * r + v[0] * s, u[1] * r + v[1] * s)
        c.solid(c.polygon([at(1.62, -0.05), at(2.2, -0.26), at(2.22, -0.17), at(1.62, 0.05)]), mix(DARK_OAK, OAK, 0.35), 0.03, texture=wood)
    for r, thick in ((2.0, 0.17), (1.58, 0.13)):
        ring = np.clip(c.ellipse(0, 0, r) - c.ellipse(0, 0, r - thick), 0, 1)
        c.shadow(ring, (0.02, -0.04), 0.04, 0.45)
        c.solid(ring, mix(OAK, PALE, 0.2), 0.05, texture=wood)
        for k in range(16):
            a = k * math.tau / 16
            nail(c, math.cos(a) * (r - thick / 2), math.sin(a) * (r - thick / 2), 0.03)
    c.solid(c.ellipse(0, 0, 0.30), DARK_OAK, 0.07, texture=wood)
    c.solid(c.ellipse(0, 0, 0.13), IRON, 0.05)
    # Wet and mossy at the rim.
    x, y = c.grid()
    c.tint(smooth(1.5, 2.1, np.hypot(x, y)) * smooth(-0.1, 0.5, noise(581, x.shape, (7, 7), 4)), rgb("5d7a45"), 0.6)
    return c


def tower():
    """The old gate: a wall behind the door, broken at the top."""
    c = Canvas(6.4, 11.6, (-3.2, -0.2))
    x, y = c.grid()
    crumble = noise(600, x.shape, (24, 14), 4)
    steps = np.where(x < -1.75, 5.6, np.where(x < -1.0, 8.6, np.where(x > 1.9, 7.0, 12.0)))
    left, right = -2.55, 2.55
    mask = smooth(0.0, 0.06, steps - y + crumble * 0.30) * smooth(0.0, 0.05, x - left + crumble * 0.09) * smooth(0.0, 0.05, right - x + crumble * 0.09)
    stone = _stonework(c, 610, 0.40, 0.78, rgb("a39083"), rgb("6d6470"), 0.55)
    c.put(mask, stone)
    c.tint(mask, rgb("2b2540"), 0.30 + 0.25 * smooth(-1.0, 2.6, x))
    # The passage: the vault, and the dark under it.
    arch = np.maximum(c.box(-1.45, -0.2, 2.9, 2.25), c.ellipse(0, 2.05, 1.45, 1.10))
    rim = np.maximum(c.box(-1.75, -0.2, 3.5, 2.25), c.ellipse(0, 2.05, 1.75, 1.40))
    a = np.arctan2(y - 2.05, x)
    ribs = np.where(y > 2.05, np.abs((a / math.pi * 11) % 1 - 0.5) * 0.45, np.abs((y / 0.42) % 1 - 0.5) * 0.42)
    border = mix(rgb("b8a592"), rgb("8b7d78"), smooth(-0.4, 0.5, noise(620, x.shape, (20, 12), 4)))
    border = mix(border, rgb("2e2836"), smooth(0.19, 0.215, ribs))
    c.put(rim, border)
    c.tint(rim, rgb("2b2540"), 0.15 + 0.25 * smooth(-1.0, 2.0, x))
    c.tint(blurred(arch, 6), rgb("1c1828"), 0.8)
    c.put(arch, mix(rgb("2c2636"), rgb("54454a"), smooth(1.8, 0.0, np.hypot(x * 0.8, y - 0.2))))
    # Slits for the archers.
    for wx, wy in ((-1.95, 3.9), (1.98, 4.9)):
        c.tint(c.box(wx - 0.17, wy - 0.55, 0.34, 1.1, 0.03), rgb("c4b09a"), 0.6)
        c.put(c.box(wx - 0.09, wy - 0.46, 0.18, 0.92, 0.04), rgb("1b1624"))
    for wx in (-2.05, 2.05):
        _torch(c, wx, 1.7)
    _ivy(c, [(-2.4, 5.4, 2.6), (-2.1, 5.5, 1.5), (-1.8, 5.5, 1.0), (2.45, 6.8, 3.0), (2.15, 6.9, 1.8), (1.75, 5.4, 1.0), (-1.3, 8.4, 2.0)], 630)
    random = np.random.default_rng(640)
    for px, py in ((-2.2, 5.6), (-1.4, 8.6), (2.2, 7.0)):
        c.put(c.lines(blades(random, px, py - 0.12, 26, 0.36, (0.12, 0.34), 0.1, 0.03)), rgb("6f9340"))
    return c


def _torch(c, x, y):
    gx, gy = c.grid()
    c.tint(np.exp(-(np.hypot(gx - x, gy - y - 0.35) / 0.75) ** 2), GLOW, 0.6)
    c.solid(c.line([(x, y - 0.35), (x, y + 0.12)], 0.06, 0.09), DARK_OAK, 0.02)
    c.solid(c.box(x - 0.08, y + 0.04, 0.16, 0.08, 0.02), IRON, 0.02)
    for color, size in (("ff8a2e", 1.0), ("ffc04a", 0.72), ("fff3c0", 0.4)):
        c.put(blurred(c.blob([(x - 0.10 * size, y + 0.16), (x - 0.09 * size, y + 0.16 + 0.16 * size), (x + 0.01, y + 0.16 + 0.42 * size),
                              (x + 0.10 * size, y + 0.16 + 0.15 * size), (x + 0.08 * size, y + 0.14), (x, y + 0.11)]), 2), rgb(color))


def _trunk(c, seed, base, top, foot, thin, boughs):
    bark = grain(c, seed, (10, 90), 0.34)
    lines = [([(top[0] + (base[0] - top[0]) * 0.25, base[1] + (top[1] - base[1]) * at), (px, py)], w, w * 0.4) for at, px, py, w in boughs]
    c.solid(c.lines(lines), DARK_OAK, 0.07, texture=bark)
    x, y = base
    bole = curve([(x - foot * 1.0, y), (x - foot * 0.55, y + 0.35), (x - foot * 0.42, y + 1.2), (top[0] - thin, top[1])]) \
        + curve([(top[0] + thin, top[1]), (x + foot * 0.40, y + 1.2), (x + foot * 0.55, y + 0.35), (x + foot * 1.05, y)])
    c.solid(c.polygon(bole), mix(DARK_OAK, OAK, 0.25), 0.16, texture=bark)


def oak():
    c = Canvas(8.6, 8.4, (-4.3, -0.2))
    random = np.random.default_rng(700)
    _trunk(c, 701, (0, 0), (0.15, 4.0), 0.62, 0.20,
           [(0.55, -2.0, 4.4, 0.30), (0.62, 2.1, 4.6, 0.28), (0.8, -0.9, 6.0, 0.24), (0.85, 1.2, 6.2, 0.22)])
    back = [(-2.4, 4.6, 1.3), (2.5, 4.8, 1.3), (0.0, 5.3, 1.9)]
    leaves(c, random, back, rgb("4f7a3e"), "c9c46a", size=0.12)
    front = [(-1.9, 5.4, 1.35), (1.9, 5.7, 1.35), (-0.4, 6.5, 1.55), (0.9, 6.6, 1.2), (-3.0, 5.0, 0.8), (3.1, 5.2, 0.75), (0.2, 5.1, 1.1)]
    leaves(c, random, front, rgb("7d9c42"), "ffe48c", size=0.12)
    return c


def apple_tree():
    c = Canvas(4.8, 4.8, (-2.4, -0.2))
    random = np.random.default_rng(710)
    _trunk(c, 711, (0, 0), (0.0, 2.2), 0.30, 0.10, [(0.6, -1.0, 2.7, 0.15), (0.65, 1.0, 2.8, 0.14)])
    leaves(c, random, [(-0.9, 2.7, 0.9), (0.95, 2.8, 0.9), (0.0, 3.4, 1.05), (0.0, 2.5, 0.8)], rgb("739a45"), "fbe58e", size=0.10)
    for _ in range(26):
        a, q = random.uniform(0, math.tau), math.sqrt(random.uniform(0, 1))
        x, y = math.cos(a) * 1.5 * q, 2.95 + math.sin(a) * 1.05 * q
        c.solid(c.ellipse(x, y, 0.085), rgb("cf3b32"), 0.05, light="ffd9a0")
    return c


def spruce():
    c = Canvas(4.4, 8.6, (-2.2, -0.2))
    fir(c, np.random.default_rng(720), 0, 0, 8.1, 1.75, rgb("47744f"), "e6cf7a", "17353a")
    return c


def bush():
    c = Canvas(3.0, 1.7, (-1.5, -0.2))
    random = np.random.default_rng(730)
    leaves(c, random, [(-0.75, 0.45, 0.55), (0.75, 0.42, 0.52), (0.0, 0.70, 0.68)], rgb("6d9440"), "f6e288", size=0.09, count=520)
    for _ in range(30):
        x = random.uniform(-1.1, 1.1)
        y = 0.35 + random.uniform(0, 0.85) * (1 - abs(x) * 0.6)
        for k in range(5):
            a = k * math.tau / 5 + x
            c.put(c.ellipse(x + math.cos(a) * 0.035, y + math.sin(a) * 0.035, 0.026), rgb("f7e9f0"))
        c.put(c.ellipse(x, y, 0.018), rgb("f0b63c"))
    return c


def flowers():
    c = Canvas(2.4, 1.0, (-1.2, -0.15), finer=3)
    random = np.random.default_rng(740)
    c.put(c.lines(blades(random, 0, 0, 60, 1.05, (0.15, 0.45), 0.1, 0.035)), rgb("4f7c3a"))
    c.put(c.lines(blades(random, 0, 0, 40, 1.05, (0.12, 0.38), 0.1, 0.03)), rgb("93b04a"))
    for i in range(13):
        x, y = -1.0 + i * 0.165 + random.uniform(-0.05, 0.05), random.uniform(0.36, 0.68)
        c.put(c.line([(x + 0.02, 0), (x - 0.01, y / 2), (x, y)], 0.018), rgb("5d8a3e"))
        color = [rgb("e9574a"), rgb("f2c14e"), rgb("8d78d6")][i % 3]
        for k in range(6):
            a = k * math.tau / 6 + i
            c.solid(c.ellipse(x + math.cos(a) * 0.045, y + math.sin(a) * 0.04, 0.034), color, 0.02)
        c.put(c.ellipse(x, y, 0.026), rgb("fff0b0"))
    return c


def rocks():
    c = Canvas(2.4, 1.3, (-1.2, -0.15), finer=3)
    tone = noise(750, c.alpha.shape, (10, 18), 5) * 0.2
    moss = smooth(0.1, 0.5, noise(751, c.alpha.shape, (6, 11), 4))
    for shape in ([(-1.0, -0.1), (-0.95, 0.35), (-0.55, 0.62), (-0.15, 0.45), (0.0, -0.1)], [(0.25, -0.1), (0.35, 0.3), (0.75, 0.42), (1.05, 0.2), (1.1, -0.1)],
                  [(-0.45, -0.1), (-0.35, 0.65), (0.05, 0.98), (0.45, 0.68), (0.6, -0.1)]):
        mask = c.blob(shape)
        c.shadow(mask, (0.03, -0.04), 0.06, 0.5)
        c.solid(mask, rgb("7d7274"), 0.16, texture=tone)
        c.tint(mask, rgb("6d8a40"), moss * 0.7)
    return c


def fence():
    c = Canvas(4.0, 1.4, (-2.0, -0.15), finer=3)
    for i, y in enumerate((0.42, 0.78)):
        c.solid(c.polygon([(-2.0, y), (2.0, y + 0.02), (2.0, y + 0.14), (-2.0, y + 0.13)]), mix(OAK, PALE, 0.15 * i), 0.03, texture=grain(c, 760 + i, (14, 5), 0.24))
    for i, x in enumerate((-1.5, -0.5, 0.5, 1.5)):
        post = c.polygon([(x - 0.075, -0.1), (x + 0.075, -0.1), (x + 0.07, 1.05), (x, 1.16), (x - 0.07, 1.05)])
        c.shadow(post, (0.03, -0.03), 0.03, 0.5)
        c.solid(post, mix(DARK_OAK, OAK, 0.6), 0.035, texture=grain(c, 770 + i, (4, 60), 0.24))
        nail(c, x, 0.48)
        nail(c, x, 0.85)
    return c


def signpost():
    c = Canvas(1.6, 2.0, (-0.8, -0.1), finer=3)
    c.solid(c.line([(0, -0.1), (0.02, 1.72)], 0.12, 0.10), DARK_OAK, 0.04, texture=grain(c, 780, (5, 60), 0.25))
    arrow = c.polygon([(-0.6, 1.08), (0.42, 1.12), (0.70, 1.33), (0.40, 1.54), (-0.62, 1.48)])
    c.shadow(arrow, (0.02, -0.05), 0.04, 0.5)
    c.solid(arrow, mix(OAK, PALE, 0.35), 0.04, texture=grain(c, 781, (16, 4), 0.24))
    # A ball on the sign: that way to the basket.
    c.tint(c.ellipse(0.0, 1.31, 0.12), rgb("c43f38"), 0.9)
    c.tint(c.line([(-0.12, 1.31), (0.12, 1.31)], 0.035), rgb("f4e3c0"), 0.9)
    c.tint(c.line([(0.22, 1.31), (0.44, 1.32)], 0.035), rgb("4a2e22"), 0.9)
    c.tint(c.lines([([(0.36, 1.41), (0.46, 1.32), (0.36, 1.23)], 0.035, 0.035)]), rgb("4a2e22"), 0.9)
    nail(c, -0.45, 1.29, 0.02)
    return c


def scaffold():
    """What the planks lie on, 4 wide and 3.8 high."""
    c = Canvas(4.4, 3.9, (-2.2, -0.05))
    wood = grain(c, 790, (24, 24), 0.24)
    c.solid(c.lines([([(-1.65, 0.3), (1.65, 3.4)], 0.09, 0.09), ([(1.65, 0.3), (-1.65, 3.4)], 0.09, 0.09)]), DARK_OAK, 0.03, texture=wood)
    for x in (-1.65, 1.65):
        post = c.box(x - 0.10, -0.05, 0.20, 3.85, 0.02)
        c.shadow(post, (0.04, -0.03), 0.05, 0.5)
        c.solid(post, mix(DARK_OAK, OAK, 0.6), 0.05, texture=grain(c, 791, (8, 60), 0.24))
        for y in (0.42, 3.25):
            for i in range(4):
                c.solid(c.line([(x - 0.13, y + i * 0.045), (x + 0.13, y + 0.03 + i * 0.045)], 0.04), STRAW, 0.013)
    return c


def crane():
    """The frame of the lift: two posts, a beam, a wheel for the rope."""
    c = Canvas(4.4, 11.0, (-2.2, -0.2))
    wood = grain(c, 800, (60, 12), 0.24)
    upright = grain(c, 801, (12, 60), 0.24)
    c.put(c.line([(-0.06, 0.2), (-0.06, 9.55)], 0.035), rgb("b79c68"))
    c.put(c.line([(0.13, 0.2), (0.13, 9.55)], 0.028), rgb("8d774f"))
    for x in (-1.72, 1.72):
        c.solid(c.box(x - 0.13, -0.2, 0.26, 10.3, 0.03), mix(DARK_OAK, OAK, 0.5), 0.06, texture=upright)
        c.solid(c.line([(x, 8.7), (x * 0.45, 9.75)], 0.15), DARK_OAK, 0.04, texture=upright)
    c.solid(c.box(-2.1, 9.72, 4.2, 0.30, 0.04), mix(DARK_OAK, OAK, 0.7), 0.07, texture=wood)
    for r, color in ((0.36, OAK), (0.27, DARK_OAK), (0.10, IRON)):
        c.solid(c.ellipse(0.03, 9.55, r), color, 0.05)
    for i in range(6):
        c.tint(c.line([(0.03, 9.55), (0.03 + math.cos(i * math.tau / 6) * 0.26, 9.55 + math.sin(i * math.tau / 6) * 0.26)], 0.03), PALE, 0.7)
    return c


def bunting():
    """Flags on a string between two poles, 6 wide."""
    c = Canvas(6.6, 4.0, (-3.3, -0.2))
    for x in (-3.0, 3.0):
        c.solid(c.line([(x, -0.2), (x, 3.55)], 0.11, 0.08), mix(DARK_OAK, OAK, 0.6), 0.04)
        c.solid(c.ellipse(x, 3.62, 0.09), rgb("d9a441"), 0.04)
    sag = lambda x: 2.65 + 0.80 * (x / 3.0) ** 2
    c.put(c.line([(-3 + i * 0.1, sag(-3 + i * 0.1)) for i in range(61)], 0.025), rgb("e8d6ac"))
    colors = [rgb("c8423a"), rgb("e8b84a"), rgb("2f7f86"), rgb("efe0c0")]
    for i in range(13):
        x = -2.72 + i * 0.453
        y = sag(x)
        flag = c.polygon([(x - 0.17, sag(x - 0.17)), (x + 0.17, sag(x + 0.17)), (x + 0.03, y - 0.46)])
        c.solid(flag, colors[i % 4], 0.05)
    return c


def far_bank():
    """The other side of the river, where the mill stands."""
    c = Canvas(13.4, 4.0, (-6.7, -1.6))
    x, y = c.grid()
    random = np.random.default_rng(820)
    top = 0.95 + 0.18 * noise(821, x.shape, (1, 5), 3)[0][None, :] + 0.0 * x
    mask = smooth(-0.01, 0.02, top - y)
    lump = noise(822, x.shape, (8, 30), 5)
    earth = mix(rgb("8f7452"), rgb("4d4348"), smooth(0.1, 1.0, top - y)) * (1 + lump * 0.2)[..., None]
    c.put(mask, mix(earth, mix(rgb("a9b65a"), rgb("5c7f46"), smooth(0.0, 0.35, top - y)), smooth(0.42, 0.30, top - y + lump * 0.12)))
    grass = []
    for i in range(420):
        px = random.uniform(-6.7, 6.7)
        grass += blades(random, px, 0.95 + random.uniform(-0.25, 0.1), 1, 0.05, (0.10, 0.32), 0.1, 0.03)
    c.put(c.lines(grass[::2]), rgb("7d9a4a"))
    c.put(c.lines(grass[1::2]), rgb("a7b75c"))
    # Reeds along the water.
    for px in (-6.0, -5.3, -4.6, 3.6, 4.5, 5.3, 6.0):
        c.put(c.lines(blades(random, px, -0.1, 30, 0.35, (0.7, 1.7), 0.12, 0.045)), rgb("58773f"))
        c.put(c.lines(blades(random, px, -0.1, 14, 0.35, (0.6, 1.5), 0.12, 0.04)), rgb("8fa04e"))
        for _ in range(4):
            q, h = px + random.uniform(-0.3, 0.3), random.uniform(1.2, 1.65)
            c.put(c.line([(q, -0.1), (q + 0.04, h)], 0.022), rgb("6f7f45"))
            c.solid(c.line([(q + 0.04, h - 0.05), (q + 0.045, h + 0.17)], 0.075), rgb("7a4a2c"), 0.02)
    c.tint(np.ones_like(c.alpha), rgb("e8b98a"), 0.16)
    return c


def water():
    """The river itself: clear enough to see what is in it."""
    c = Canvas(12.0, 1.5, (0, 0), finer=1)
    x, y = c.grid()
    deep = mix(rgb("6fa39a"), rgb("16404f"), smooth(1.45, 0.0, y))
    deep = mix(deep, rgb("ffd9a0"), smooth(0.35, 1.0, noise(830, x.shape, (12, 8), 4)) * smooth(0.7, 1.4, y) * 0.5)
    c.put(np.ones_like(c.alpha), deep, 0.80)
    return c


def waves(seed):
    """The surface; two of them sway past each other."""
    c = Canvas(13.0, 0.6, (0, -0.35), finer=3)
    x, y = c.grid()
    line = 0.045 * np.sin(x * 4.1 + seed) + 0.03 * np.sin(x * 7.3 + seed * 2.1) + 0.02 * np.sin(x * 12.7 + seed)
    crest = np.exp(-((y - line) / 0.022) ** 2)
    below = smooth(0.0, 0.02, line - y) * smooth(-0.35, -0.02, y - line)
    c.put(below, mix(rgb("8fbcae"), rgb("f4d9a4"), smooth(-0.1, 0.8, noise(840 + seed, x.shape, (5, 40), 3))), 0.55)
    c.put(crest, rgb("fff4d6"), 0.85)
    glints = smooth(0.45, 0.8, noise(850 + seed, x.shape, (10, 60), 3)) * smooth(-0.30, -0.08, y - line) * smooth(0.0, 0.03, line - y)
    c.put(glints, rgb("fff0c4"), 0.6)
    return c


def leaf(color):
    c = Canvas(0.3, 0.3, (-0.15, -0.15), finer=4)
    c.solid(c.blob([(-0.13, -0.03), (-0.02, 0.055), (0.13, 0.03), (0.01, -0.06)]), rgb(color), 0.025)
    c.tint(c.line([(-0.13, -0.03), (0.11, 0.02)], 0.010, 0.004), rgb("6b3a22"), 0.8)
    return c


def smoke():
    c = Canvas(1.6, 1.6, (-0.8, -0.8), finer=1)
    x, y = c.grid()
    cloud = np.exp(-(np.hypot(x, y) / 0.42) ** 2) * (1 + 0.6 * noise(860, x.shape, (6, 6), 4))
    c.put(np.clip(cloud, 0, 1) * smooth(0.8, 0.5, np.hypot(x, y)), rgb("fbe6cd"), 0.5)
    return c
