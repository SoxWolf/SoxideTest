"""The valley behind the level, in layers that move at their own speed."""

import numpy as np
from PIL import Image

from .canvas import Canvas, blurred, mix, rgb, smooth
from .noise import noise
from .plants import blades, forest, leaves

WIDE, HIGH, LOW = 32, 14, -1.0
DETAIL = 64
MIST = rgb("f6cf9c")
# In front of the left half of the view at the start.
SUN = (26.5, 8.1)


def _canvas(finer=1):
    return Canvas(WIDE, HIGH, (0.0, LOW), DETAIL, finer)


def sky():
    c = _canvas()
    x, y = c.grid()
    stops = [(-1, "ffd9a0"), (4.2, "ffd49a"), (6.0, "fbc795"), (8.2, "d9c3a8"), (10.5, "93b5bd"), (13, "5688a8")]
    paint = np.zeros((*x.shape, 3), np.float32) + rgb(stops[0][1])
    for (a, _), (b, color) in zip(stops, stops[1:]):
        paint = mix(paint, rgb(color), smooth(a, b, y) if b - a > 2.5 else np.clip((y - a) / (b - a), 0, 1))
    far = np.hypot((x - SUN[0] + WIDE / 2) % WIDE - WIDE / 2, y - SUN[1])
    paint = mix(paint, rgb("fff0c4"), np.exp(-far / 3.2) * 0.75)
    paint = mix(paint, rgb("fffbe8"), smooth(0.78, 0.70, far))
    # Thin high clouds, drawn out by the wind.
    streaks = noise(4, x.shape, (9, 3), 5) + 0.35 * noise(5, x.shape, (26, 6), 3)
    veil = smooth(0.15, 1.0, streaks) * smooth(7.5, 10.5, y)
    paint = mix(paint, rgb("ffe9cf"), veil * 0.55)
    grain = np.random.default_rng(1).normal(0, 0.0025, x.shape)[..., None]
    c.put(np.ones_like(c.alpha), paint + grain)
    return c


def clouds():
    c = _canvas()
    random = np.random.default_rng(12)
    for cx, cy, size in ((4.5, 9.7, 1.5), (13.5, 11.3, 0.95), (20.5, 9.2, 2.0), (28.2, 10.9, 1.2), (12.2, 7.9, 0.55),
                         (26.2, 7.6, 0.6)):
        puffs = []
        for _ in range(34):
            t = random.uniform(-1, 1)
            heap = (1 - t * t) * (0.65 + 0.35 * np.sin(t * 5 + cx))
            r = size * random.uniform(0.16, 0.36) * (1.1 - 0.7 * abs(t))
            x, y = cx + t * size * 1.7, cy + random.uniform(0, 1) ** 0.8 * heap * size * 0.8
            puffs.append((x, y, r))
            # Smaller ones on the rim of each.
            for _ in range(7):
                a = random.uniform(-0.3, np.pi + 0.3)
                puffs.append((x + np.cos(a) * r * 0.85, y + np.sin(a) * r * 0.8, r * random.uniform(0.22, 0.5)))
        puffs.sort(key=lambda p: -p[1] - p[2] * 0.5)
        for x, y, r in puffs:
            for shift in (-WIDE, 0, WIDE):
                part = c.window(x + shift - r, max(y - r, cy - size * 0.16), r * 2, r * 2)
                if part is not None:
                    _puff(part, x + shift, y, r, cy, size)
    return c


def _puff(part, x, y, r, base, size):
    gx, gy = part.grid()
    dx, dy = (gx - x) / r, (gy - y) / r
    far = np.hypot(dx, dy)
    body = smooth(1.0, 0.72, far) * smooth(base - size * 0.14, base + size * 0.10, gy)
    lit = np.clip(-dx * 0.45 + dy * 0.75, -1, 1) * 0.6 + np.clip((gy - base) / size, 0, 1) * 0.75 - 0.12
    paint = mix(rgb("c49fa3"), rgb("f3c9a4"), smooth(-0.35, 0.3, lit))
    paint = mix(paint, rgb("fff4da"), smooth(0.2, 0.95, lit))
    part.put(body, paint, 0.55)


def _range(c, seed, lumps, low, high, near, far, colors, snow, haze):
    """A mountain range seen from the side: a landscape of ridges, drawn slice
    by slice from the near one to the far one, lit by the low sun."""
    rows, columns = c.alpha.shape
    slices = 700
    shape = (slices, columns)
    land = np.zeros(shape, np.float32)
    size, whole, weight = 1.0, 0.0, 1.0
    for i in range(7):
        ridges = (1 - np.abs(noise(seed + i, shape, (3 << i, lumps << i), 1) / 1.6)) ** 2
        land += ridges * size * weight
        weight = np.clip(ridges * 1.4, 0, 1)
        whole += size
        size *= 0.48
    land = (land / whole - 0.25) / 0.6
    back = np.linspace(0, 1, slices, dtype=np.float32)[:, None]
    land = low + (high - low) * np.clip(land, 0, 1.2) * smooth(-0.35, 0.75, back)
    dz, dx = np.gradient(land)
    dx, dz = dx * c.scale, dz * slices / 9.0
    length = np.sqrt(dx * dx + dz * dz + 1)
    lit = (-dx * -0.72 + 0.42 + dz * -0.35 * -1) / length
    lit = np.clip(lit, 0, 1)
    rock, shade, sun = colors
    paint = mix(shade, rock, smooth(0.10, 0.55, lit))
    paint = mix(paint, sun, smooth(0.5, 0.98, lit) * 0.75)
    if snow is not None:
        rough = noise(seed + 20, shape, (12, lumps * 6), 4)
        cover = smooth(-0.35, 0.35, land - snow + rough * 0.5) * smooth(0.16, 0.36, 1 / length)
        white = mix(rgb("8fa6c6"), rgb("fff0d8"), smooth(0.12, 0.62, lit))
        paint = mix(paint, white, cover)
    paint = mix(paint, haze, near + (far - near) * back)
    _, y = c.grid()
    rows_y = y[:, 0]
    seen = np.full(columns, -1e9, np.float32)
    for i in range(slices):
        line = land[i] + back[i, 0] * 0.9
        new = (rows_y[:, None] <= line) & (rows_y[:, None] > seen)
        r, k = np.nonzero(new)
        c.color[r, k] = paint[i, k]
        c.alpha[r, k] = 1.0
        seen = np.maximum(seen, line)
    c.tint(smooth(6.4, 3.4, y), MIST, 0.85)


def far_mountains():
    c = _canvas(2)
    _range(c, 33, 3, 3.6, 8.9, 0.22, 0.42, (rgb("8d8ea6"), rgb("5f6f94"), rgb("ffd2a0")), 6.3, rgb("e8c3a8"))
    return c


def mountains():
    c = _canvas(2)
    _range(c, 61, 4, 3.4, 6.1, 0.12, 0.35, (rgb("6f8a78"), rgb("3f5f6c"), rgb("f0cd86")), None, rgb("e0bd98"))
    return c


def far_forest():
    c = _canvas(2)
    _woods(c, 71, 4.3, 0.55, 0.20, (0.5, 1.1), rgb("7d9688"), "f6d79c", 0.75)
    _woods(c, 74, 3.8, 0.4, 0.26, (0.7, 1.5), rgb("5f8078"), "f0cf90", 0.72)
    return c


def near_forest():
    c = _canvas(2)
    _woods(c, 83, 3.35, 0.35, 0.36, (1.0, 2.6), rgb("4b7069"), "eccb86", 0.72)
    _woods(c, 86, 2.75, 0.3, 0.55, (1.2, 4.2), rgb("2f5552"), "e6bd74", 0.62)
    _thicket(c, 90, 2.9, rgb("4f7050"))
    return c


def _woods(c, seed, level, swing, step, tall, color, light, mist):
    random = np.random.default_rng(seed)
    width = c.alpha.shape[1]
    hill = level + swing * noise(seed, (4, width), (1, 4), 3)[0]
    ground = lambda x: hill[int((x % WIDE) * c.scale) % width]
    x, y = c.grid()
    c.put(smooth(-0.02, 0.02, hill[None, :] - y), color * 0.95)
    forest(c, random, ground, step, tall, color, light)
    # Mist lies at the foot of the wood.
    lies = smooth(tall[1] * 0.95, 0.2, y - hill[None, :]) + 0.12 * noise(seed + 2, y.shape, (6, 8), 4)
    c.tint(np.clip(lies, 0, 1), MIST, mist)


def _thicket(c, seed, level, color):
    """Bushes at the edge of the wood, in the mist."""
    random = np.random.default_rng(seed)
    for i in range(64):
        x, r = i * 0.5 + random.uniform(-0.2, 0.2), random.uniform(0.35, 0.75)
        y = level + random.uniform(-0.1, 0.25)
        for shift in (-WIDE, 0, WIDE):
            part = c.window(x + shift - r * 1.2, y - r * 1.2, r * 2.4, r * 2.4)
            if part is not None:
                bush = np.random.default_rng(seed + i)
                leaves(part, bush, [(x + shift, y, r)], color * random.uniform(0.95, 1.05), "e8d08a", "50695c",
                       size=0.09, count=260)
    _, y = c.grid()
    c.tint(smooth(4.2, 2.6, y), MIST, 0.55)


def foreground():
    """Grass and twigs close to the eye, out of focus and in the shade."""
    c = _canvas()
    random = np.random.default_rng(97)
    strokes = []
    for tuft in range(9):
        x = tuft * WIDE / 9 + random.uniform(0.3, 1.4)
        wide = random.uniform(0.9, 1.9)
        strokes += blades(random, x, -0.3, 40, wide, (0.9, 1.9), 0.2, 0.09)
    mask = blurred(c.lines(strokes), 0.07 * c.scale)
    x, y = c.grid()
    c.put(np.clip(mask * 1.1, 0, 1), mix(rgb("16242a"), rgb("33463a"), smooth(0.3, 1.5, y)), 0.96)
    return c


LAYERS = [
    # Name, depth, share of the movement of the camera, picture.
    ("sky", -20.0, 0.0, sky),
    ("clouds", -19.0, 0.06, clouds),
    ("far mountains", -18.0, 0.12, far_mountains),
    ("mountains", -17.0, 0.22, mountains),
    ("far forest", -16.0, 0.38, far_forest),
    ("near forest", -15.0, 0.6, near_forest),
    ("foreground", 5.0, 1.3, foreground),
]
# A layer is cut into tiles of 8 x 14 units, 4 of them, two layers in a row.
TILES, TILE_WIDE, COLUMNS = 4, 8, 8


def sheet(pictures):
    """All layers in one picture, for the tileset."""
    w, h = TILE_WIDE * DETAIL, HIGH * DETAIL
    out = Image.new("RGBA", (COLUMNS * w, -(-len(pictures) * TILES // COLUMNS) * h))
    for i, picture in enumerate(pictures):
        first = i * TILES
        out.paste(picture, (first % COLUMNS * w, first // COLUMNS * h))
    return out
