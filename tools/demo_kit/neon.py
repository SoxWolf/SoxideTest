"""Signs that glow: neon tubes, light boxes, dot matrices and the pictures on
large screens. Everything is drawn; the names on them are made up.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONTS = {"tube": ("NotoSansCJK-Medium.ttc", 0), "heavy": ("NotoSansCJK-Black.ttc", 0), "brush": ("NotoSerifCJK-Black.ttc", 0), "thin": ("NotoSansCJK-Light.ttc", 0)}
COLORS = {"pink": (1.0, 0.09, 0.42), "red": (1.0, 0.05, 0.035), "orange": (1.0, 0.30, 0.03), "yellow": (1.0, 0.68, 0.10), "green": (0.10, 1.0, 0.32),
          "cyan": (0.06, 0.80, 1.0), "blue": (0.09, 0.22, 1.0), "violet": (0.50, 0.12, 1.0), "white": (0.85, 0.92, 1.0)}


def font(style, size):
    file, index = FONTS[style]
    for folder in ("/usr/share/fonts/opentype/noto", "/usr/share/fonts/noto-cjk", "C:/Windows/Fonts"):
        if (Path(folder) / file).exists():
            return ImageFont.truetype(str(Path(folder) / file), size, index=index)
    raise SystemExit(f"{file} is missing: install the Noto CJK fonts (Debian: fonts-noto-cjk, fonts-noto-cjk-extra)")


def lettering(size, text, style, upright, margin=0.12):
    """The text, as large as fits, white on black. `upright`: one sign below
    the other. Returns the picture and the size of the letters."""
    w, h = size
    rows = [c for c in text if c != " "] if upright else text.split("\n")
    room = (w * (1 - 2 * margin), h * (1 - 2 * margin * min(w, h) / h))
    big = int(room[1] / len(rows))
    while True:
        face = font(style, big)
        boxes = [face.getbbox(r) for r in rows]
        step = big * (1.0 if upright else 1.12)
        if max(b[2] - b[0] for b in boxes) <= room[0] and step * len(rows) <= room[1] * 1.02 or big < 8:
            break
        big = int(big * 0.95)
    image = Image.new("L", size, 0)
    draw = ImageDraw.Draw(image)
    top = (h - step * len(rows)) / 2
    for i, (row, box) in enumerate(zip(rows, boxes)):
        middle = top + step * (i + 0.5)
        draw.text((w / 2 - (box[0] + box[2]) / 2, middle - (box[1] + box[3]) / 2), row, 255, face)
    return image, big


def light(mask):
    return np.asarray(mask, float) / 255


def spread(mask, *pixels):
    """A glow around what is lit, out of ever wider blurs."""
    small = mask.resize((max(1, mask.width // 4), max(1, mask.height // 4)), Image.BOX)
    total = sum(light(small.filter(ImageFilter.GaussianBlur(p / 4)).resize(mask.size, Image.BICUBIC)) for p in pixels)
    return total / len(pixels)


def linear_to_screen(c):
    c = np.clip(c, 0, 1)
    return np.where(c < 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


def keep(path, glow):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.uint8(linear_to_screen(glow) * 255 + 0.5)).save(path, quality=90, subsampling=0)


def tubes(path, size, text, color, style="heavy", upright=False, frame=None, second=None):
    """Letters bent out of glass tubes: bright along the outline, a faint light
    on the board behind. `frame` is the color of a tube around it all."""
    mask, big = lettering(size, text, style, upright)
    thick = max(3, big // 26) | 1
    outer = mask.filter(ImageFilter.MaxFilter(3))
    inner = outer
    for _ in range(thick // 2):
        inner = inner.filter(ImageFilter.MinFilter(3))
    line = ImageChops.subtract(outer, inner)
    glow = glass(line, COLORS[color], thick) + 0.10 * light(inner)[..., None] * COLORS[second or color]
    if frame:
        border = Image.new("L", size, 0)
        m = max(6, min(size) // 26)
        ImageDraw.Draw(border).rounded_rectangle((m, m, size[0] - m, size[1] - m), m * 2, outline=255, width=thick)
        glow += glass(border, COLORS[frame], thick)
    keep(path, glow)


def glass(line, color, thick):
    """A line of gas: nearly white inside, its color around it."""
    color = np.array(color)
    core = light(line.filter(ImageFilter.GaussianBlur(thick * 0.22)))[..., None]
    around = spread(line, thick * 1.6, thick * 5)[..., None]
    return core * (color * 0.62 + 0.38 * core ** 3) + around * color * 0.34


def box(path, size, text, back, ink=(0.0, 0.0, 0.0), style="heavy", upright=False, stripe=None):
    """A box with lamps behind printed acrylic; one of the lamps is weaker."""
    mask, _ = lettering(size, text, style, upright)
    w, h = size
    y, x = np.mgrid[0:h, 0:w]
    long = (y / h) if h > w else (x / w)
    lamps = 0.78 + 0.22 * np.cos(long * 2 * np.pi * max(2, round(max(size) / 150)))
    edge = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / min(size)
    shine = (lamps * np.clip(edge / 0.10, 0.45, 1))[..., None] * np.array(COLORS[back]) * 0.55
    if stripe:
        band = (long < 0.10) | (long > 0.90)
        shine[band] = shine[band] * 0.15 + np.array(COLORS[stripe]) * 0.5
    m = light(mask)[..., None]
    ink = np.array(COLORS.get(ink, ink) if isinstance(ink, str) else ink)
    keep(path, shine * (1 - m) + ink * m * 0.95)


# --- What runs on the large screens ------------------------------------------------

def advert(path, size, title, small, colors, seed=1, motif="sun"):
    """A poster in two colors, for `screen.soxshader` to play."""
    w, h = size
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w] / h
    low, high = (np.array(COLORS[c]) for c in colors)
    ground = np.clip(y, 0, 1)[..., None]
    glow = low * 0.10 * (1 - ground) + high * 0.22 * ground**2
    cx, cy, r = w / h / 2, 0.42, 0.27
    far = np.hypot(x - cx, y - cy)
    if motif == "sun":
        bars = np.where(y > cy, np.sin((y - cy) * 70) > -0.9 + 5.5 * (y - cy), True)
        glow += ((far < r) & bars)[..., None] * (high * (1.1 - y[..., None]) + low * y[..., None])
        for k in range(14):
            line = 0.72 + 0.28 * (k / 13) ** 2
            glow += (np.abs(y - line) < 0.0016 + 0.002 * k / 13)[..., None] * low * 0.8
        glow += ((np.abs((x - cx) / np.maximum(y - 0.66, 1e-3) % 0.42) < 0.016) & (y > 0.72))[..., None] * low * 0.7
    elif motif == "rings":
        for k in range(9):
            a, wide = rng.uniform(0, 6.28), rng.uniform(1.2, 4.5)
            turn = (np.arctan2(y - cy, x - cx) - a) % 6.283
            ring = (np.abs(far - r * (0.35 + 0.11 * k)) < 0.004 + 0.006 * rng.random()) & (turn < wide)
            glow += ring[..., None] * (low if k % 2 else high)
        glow += np.clip(1 - far / (r * 0.30), 0, 1)[..., None] ** 2 * (0.4 * high + 0.8)
    elif motif == "eye":
        lid = np.abs(y - cy) - 0.17 * np.clip(1 - ((x - cx) / 0.34) ** 2, 0, 1) ** 0.8
        iris = far / 0.135
        rays = 0.6 + 0.4 * np.sin(np.arctan2(y - cy, x - cx) * 38 + 3 * np.sin(iris * 9))
        inside = lid < 0
        glow += (inside & (iris < 1) & (iris > 0.38))[..., None] * low * (rays * (1.25 - iris))[..., None] * 1.3
        glow += (inside & (iris >= 1))[..., None] * high * 0.18
        glow += (np.abs(lid) < 0.006)[..., None] * high
        glow += (np.hypot(x - cx + 0.05, y - cy + 0.05) < 0.022)[..., None] * 1.0
        for k in (0.20, 0.23, 0.29):
            glow += ((np.abs(far - k) < 0.0022) & (np.sin(np.arctan2(y - cy, x - cx) * 6) > -0.3))[..., None] * low * 0.8
    elif motif == "capsule":
        a = np.radians(-32)
        u, v = (x - cx) * np.cos(a) - (y - cy) * np.sin(a), (x - cx) * np.sin(a) + (y - cy) * np.cos(a)
        pill = np.hypot(np.maximum(np.abs(u) - 0.15, 0), v)
        body = pill < 0.105
        shade = np.clip(1 - (v + 0.05) ** 2 * 60, 0.15, 1)[..., None]
        glow += (body & (u < 0))[..., None] * low * shade + (body & (u >= 0))[..., None] * shade * 0.8
        glow += np.exp(-np.maximum(pill - 0.105, 0) * 22)[..., None] * low * 0.35 * ~body[..., None]
    for text, style, top, tall in ((title, "heavy", 0.77, 0.12), (small, "tube", 0.905, 0.05)):
        band = (w, int(h * tall))
        mask, _ = lettering(band, text, style, False, 0.04)
        at = slice(int(h * top), int(h * top) + band[1])
        m = light(mask)[..., None]
        glow[at] = glow[at] * (1 - m) + m * (0.95 if style == "heavy" else 0.8 * high + 0.15)
    keep(path, glow)


def shelves(path, size=(384, 512), rows=5, columns=9, seed=4):
    """The lit front of a machine that sells drinks."""
    rng = np.random.default_rng(seed)
    w, h = size
    image = Image.new("RGB", size, (150, 170, 185))
    draw = ImageDraw.Draw(image)
    tall, wide = h / rows, w / columns
    for r in range(rows):
        for c in range(columns):
            x, y = (c + 0.5) * wide, (r + 0.86) * tall
            body = tuple(int(255 * (0.15 + 0.85 * v)) for v in COLORS[str(rng.choice(["pink", "red", "orange", "yellow", "green", "cyan", "blue", "violet"]))])
            a, b = wide * 0.30, tall * rng.choice([0.50, 0.64])
            draw.rounded_rectangle((x - a, y - b, x + a, y), wide * 0.10, fill=body)
            draw.rectangle((x - a, y - b * 0.62, x + a, y - b * 0.34), fill=(235, 235, 235))
            draw.rectangle((x - a * 0.75, y - b, x - a * 0.45, y), fill=tuple(min(255, v + 60) for v in body))
        draw.rectangle((0, (r + 0.87) * tall, w, (r + 0.99) * tall), fill=(20, 22, 26))
        for c in range(columns):
            draw.rectangle(((c + 0.32) * wide, (r + 0.90) * tall, (c + 0.68) * wide, (r + 0.96) * tall), fill=(255, 60, 40) if rng.random() < 0.2 else (60, 200, 255))
    image.save(path, quality=90)
