"""Signs of a rich city at night: gold letters on black plates, boxes of warm
light, and the pictures on large screens, cut into facets. Everything is drawn;
the names on them are made up.
"""
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = {"tube": ("NotoSansCJK-Medium.ttc", 0), "heavy": ("NotoSansCJK-Black.ttc", 0), "brush": ("NotoSerifCJK-Black.ttc", 0), "thin": ("NotoSansCJK-Light.ttc", 0)}
COLORS = {"gold": (1.0, 0.50, 0.12), "amber": (1.0, 0.34, 0.05), "ivory": (1.0, 0.78, 0.48), "white": (0.95, 0.92, 0.86), "red": (1.0, 0.07, 0.03), "teal": (0.05, 0.62, 0.66)}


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


def emblem(draw, name, at, r, width):
    """A mark out of straight lines, drawn into a mask."""
    x, y = at
    ring = lambda n, spin=0.0, k=1.0: [(x + r * k * np.sin(a), y - r * k * np.cos(a)) for a in np.radians(spin) + np.arange(n) * 2 * np.pi / n]
    line = lambda *points: draw.line([*points], 255, width, "curve")
    closed = lambda points: line(*points, points[0], points[1])
    if name == "peak":
        for k in (1.0, 0.62):
            closed(ring(3, 0, k))
        line(ring(3)[0], ring(3, 180, 0.31)[0])
    elif name == "hive":
        closed(ring(6))
        for p in ring(6)[::2]:
            line((x, y), p)
    elif name == "gem":
        a, b = ring(6, 30), ring(3, 180, 0.52)
        closed(a)
        closed(b)
        for k in range(3):
            line(b[k], a[(2 * k + 2) % 6])
            line(b[k], a[(2 * k + 3) % 6])
    elif name == "rays":
        for k, a in enumerate(np.radians(np.arange(0, 360, 22.5))):
            near, far = 0.34, 1.0 if k % 2 == 0 else 0.66
            line((x + r * near * np.sin(a), y - r * near * np.cos(a)), (x + r * far * np.sin(a), y - r * far * np.cos(a)))
    elif name == "eye":
        closed([(x - r, y), (x, y - r * 0.62), (x + r, y), (x, y + r * 0.62)])
        closed(ring(6, 0, 0.34))
    elif name == "arrow":
        for k in (0.0, 0.42, 0.84):
            line((x - r * 0.8, y + r * (0.5 - k)), (x, y + r * (-0.1 - k)), (x + r * 0.8, y + r * (0.5 - k)))


def cut_frame(draw, size, inset, cut, width, value=255):
    """A border whose upper right and lower left corners are cut off."""
    w, h = size
    a, b = inset, inset
    draw.line([(a, b), (w - b - cut, b), (w - b, b + cut), (w - b, h - b), (a + cut, h - b), (a, h - b - cut), (a, b), (a + width, b)], value, width)


def plate(path, size, text, color="gold", style="thin", upright=False, mark=None, small=None):
    """Letters of light on a black plate, a thin frame, a mark. An upright sign
    in Latin letters is read from top to bottom."""
    w, h = size
    turned = upright and text.isascii()
    canvas = (h, w) if turned else size
    cw, ch = canvas
    along = canvas[0] > canvas[1]
    mask = Image.new("L", canvas, 0)
    draw = ImageDraw.Draw(mask)
    thick = max(3, min(size) // 52)
    room = min(canvas)
    start = int(room * 1.02) if mark else int(room * 0.12)
    if mark:
        emblem(draw, mark, (room * 0.52, ch / 2) if along else (cw / 2, room * 0.52), room * 0.27, thick)
    area = (cw - start - int(room * 0.16), int(ch * (0.62 if small else 0.80))) if along else (cw, ch - start - int(room * 0.16))
    letters, _ = lettering(area, text, style, not along, 0.04 if along else 0.16)
    mask.paste(letters, (start, int(ch * (0.08 if small else 0.10))) if along else (0, start))
    if small:
        row, _ = lettering((area[0], int(ch * 0.20)), small, "tube", False, 0.02)
        mask.paste(row.point(lambda v: v * 0.55), (start, int(ch * 0.70)))
    border = Image.new("L", canvas, 0)
    cut_frame(ImageDraw.Draw(border), canvas, int(room * 0.06), int(room * 0.20), max(2, thick // 2))
    if turned:
        mask, border = mask.transpose(Image.ROTATE_270), border.transpose(Image.ROTATE_270)
    tint = np.array(COLORS[color])
    core = light(mask)[..., None]
    glow = core * (tint * 0.75 + 0.20) + spread(mask, thick * 3, thick * 9)[..., None] * tint * 0.22 + light(border)[..., None] * tint * 0.35
    keep(path, glow + 0.004)


def box(path, size, text, back="ivory", ink=(0.012, 0.008, 0.004), style="tube", upright=False, mark=None):
    """A box with lamps behind printed glass, black letters on it."""
    w, h = size
    turned = upright and text.isascii()
    canvas = (h, w) if turned else size
    cw, ch = canvas
    along, room = cw > ch, min(canvas)
    mask = Image.new("L", canvas, 0)
    draw = ImageDraw.Draw(mask)
    start = int(room * 0.98) if mark else int(room * 0.12)
    if mark:
        emblem(draw, mark, (room * 0.52, ch / 2) if along else (cw / 2, room * 0.52), room * 0.26, max(4, room // 36))
    area = (cw - start - int(room * 0.12), int(ch * 0.80)) if along else (cw, ch - start - int(room * 0.12))
    letters, _ = lettering(area, text, style, not along, 0.05 if along else 0.16)
    mask.paste(letters, (start, int(ch * 0.10)) if along else (0, start))
    if turned:
        mask = mask.transpose(Image.ROTATE_270)
    y, x = np.mgrid[0:h, 0:w]
    long = (y / h) if h > w else (x / w)
    lamps = 0.80 + 0.20 * np.cos(long * 2 * np.pi * max(2, round(max(size) / 150)))
    edge = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / min(size)
    shine = (lamps * np.clip(edge / 0.10, 0.45, 1))[..., None] * np.array(COLORS[back]) * 0.5
    m = light(mask)[..., None]
    keep(path, shine * (1 - m) + np.array(ink) * m)


# --- What runs on the large screens ------------------------------------------------

def bust(path, size=(300, 420), shoulders=1.30, crown=1.76):
    """Head and shoulders of somebody `actor` has made, seen from the front and
    turned a little: how much light each spot gets, 0 where nothing is."""
    data = Path(path).read_bytes()
    long = struct.unpack("<I", data[12:16])[0]
    about, blob = json.loads(data[20:20 + long]), data[28 + long:]

    def read(index):
        item = about["accessors"][index]
        view = about["bufferViews"][item["bufferView"]]
        kind = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[item["componentType"]]
        many = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[item["type"]]
        start = view.get("byteOffset", 0) + item.get("byteOffset", 0)
        return np.frombuffer(blob, kind, item["count"] * many, start).reshape(-1, many)

    w, h = size
    deep, shade = np.full((h, w), -9.0), np.zeros((h, w))
    a = np.radians(-24)
    spin = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    lamp, back = np.array([-0.62, 0.50, 0.60]), np.array([0.92, 0.25, 0.10])
    scale = h / (crown - shoulders)
    for part in about["meshes"][0]["primitives"]:
        points, faces = read(part["attributes"]["POSITION"]) @ spin.T, read(part["indices"]).reshape(-1, 3)
        normals = read(part["attributes"]["NORMAL"]) @ spin.T
        # Fine meshes: a dot for every corner and middle is dense enough.
        tri, out = points[faces], normals[faces]
        tri = tri[(tri[..., 1].min(1) > shoulders - 0.02)]
        out = out[(points[faces][..., 1].min(1) > shoulders - 0.02)]
        for i, j, k in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.34, .33, .33), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
            p = tri[:, 0] * i + tri[:, 1] * j + tri[:, 2] * k
            n = out[:, 0] * i + out[:, 1] * j + out[:, 2] * k
            x, y = (w / 2 + p[:, 0] * scale).astype(int), ((crown - p[:, 1]) * scale).astype(int)
            fine = (x >= 0) & (x < w) & (y >= 0) & (y < h) & (n[:, 2] > 0)
            x, y, z, n = x[fine], y[fine], p[fine, 2], n[fine]
            order = np.argsort(z)
            x, y, z, n = x[order], y[order], z[order], n[order]
            level = 0.10 + 0.80 * np.clip(n @ lamp, 0, 1) ** 1.3 + 0.5 * np.clip(n @ back, 0, 1) ** 3
            nearer = z >= deep[y, x]
            deep[y[nearer], x[nearer]], shade[y[nearer], x[nearer]] = z[nearer], level[nearer]
    return shade


def shapes(motif, w, h, face=None):
    """The brightness of a poster's picture, `h` high as 1."""
    y, x = np.mgrid[0:h, 0:w] / h
    cx, cy = w / h / 2, 0.40
    u, v = x - cx, y - cy
    far, around = np.hypot(u, v), np.arctan2(u, -v)
    if motif == "face":
        out = np.zeros((h, w))
        fh = int(h * 0.74)
        fw = int(face.shape[1] * fh / face.shape[0])
        picture = np.asarray(Image.fromarray(np.uint8(np.clip(face, 0, 1.2) / 1.2 * 255)).resize((fw, fh), Image.BILINEAR), float) / 255 * 1.2
        x0 = (w - fw) // 2
        a, b = max(0, x0), min(w, x0 + fw)
        out[int(h * 0.03):int(h * 0.03) + fh, a:b] = picture[:, a - x0:b - x0]
        return out
    if motif == "eye":
        lid = np.abs(v) - 0.17 * np.clip(1 - np.abs(u) / 0.31, 0, 1)
        iris = far / 0.12
        return np.where(lid < 0, np.where(iris < 0.42, 0.02, np.where(iris < 1, 0.95 - 0.45 * iris, 0.20)), np.where(np.abs(lid) < 0.02, 0.8, 0.03))
    if motif == "sun":
        ground = v > 0.12 + 0.05 * np.sin(u * 9) + 0.10 * np.abs(((u * 3.1) % 1) - 0.5)
        return np.where(ground, 0.10 + 0.25 * np.clip(1 - np.abs(u) * 3, 0, 1), np.where(far < 0.20, 1.0 - 0.8 * np.clip(v + 0.1, 0, 1), np.clip(0.30 - 0.6 * (far - 0.2), 0.03, 1)))
    if motif == "flight":
        climb = (v - np.abs(u) * 0.9 + 0.30) / 0.17
        return np.where((np.abs(u) < 0.27) & (climb > 0) & (climb < 3) & (climb % 1 < 0.55), 0.95 - 0.24 * np.floor(climb), 0.03)
    if motif == "gem":
        six = np.maximum(np.abs(u) * 0.866 + np.abs(v) * 0.5, np.abs(v))
        table = np.maximum(np.abs(u) * 0.866 + np.abs(v) * 0.5, np.abs(v)) < 0.115
        return np.where(six < 0.25, np.where(table, 0.85, 0.22 + 0.5 * ((np.floor(around / np.radians(30)) * 0.37) % 1)), 0.03)
    return np.full((h, w), 0.05)


def advert(path, size, title, small, tint="gold", motif="gem", seed=1, face=None, across=28):
    """A poster cut into facets: every triangle has one shade of the picture
    behind it. For `screen.soxshader` to play."""
    w, h = size
    rng = np.random.default_rng(seed)
    picture = shapes(motif, w, h, face)
    level = np.cumsum(np.cumsum(np.pad(picture, ((1, 0), (1, 0))), 0), 1)
    columns, rows = across, int(across * h / w * 1.1)
    xs, ys = np.meshgrid(np.linspace(0, w, columns + 1), np.linspace(0, h, rows + 1))
    xs[1::2] += w / columns / 2
    inner = np.zeros_like(xs)
    inner[1:-1, 1:-1] = 1
    points = np.stack([xs + inner * rng.normal(0, w / columns * 0.17, xs.shape), ys + inner * rng.normal(0, h / rows * 0.17, ys.shape)], -1)
    low, high = np.array(COLORS[tint]), np.array(COLORS["ivory"])
    big = 2
    image, mesh = Image.new("RGB", (w * big, h * big)), Image.new("L", size, 0)
    draw, lines = ImageDraw.Draw(image), ImageDraw.Draw(mesh)
    for r in range(rows):
        for c in range(-1, columns + 1):
            for tri in (((r, c), (r, c + 1), (r + 1, c + r % 2)), ((r + 1, c), (r + 1, c + 1), (r, c + 1 - r % 2))):
                if any(not 0 <= j <= columns for _, j in tri):
                    continue
                p = np.array([points[i, j] for i, j in tri])
                mx, my = np.clip(p.mean(0), 6, (w - 7, h - 7)).astype(int)
                k = max(3, w // columns // 4)
                y0, y1, x0, x1 = max(0, my - k), min(h, my + k), max(0, mx - k), min(w, mx + k)
                shade = (level[y1, x1] - level[y0, x1] - level[y1, x0] + level[y0, x0]) / ((y1 - y0) * (x1 - x0))
                shade = max(0.0, shade * rng.uniform(0.72, 1.25))
                color = low * shade ** 1.7 * 0.95 + (high - low) * max(0.0, shade - 0.65) * 0.9
                draw.polygon([tuple(q * big) for q in p], fill=tuple(np.uint8(linear_to_screen(color) * 255)))
                if shade > 0.05:
                    lines.line([tuple(p[0]), tuple(p[1]), tuple(p[2]), tuple(p[0])], fill=int(60 + 120 * min(1, shade)), width=1)
    flat = light(image.resize(size, Image.LANCZOS))
    glow = np.where(flat <= 0.0405, flat / 12.92, ((flat + 0.055) / 1.055) ** 2.4) + light(mesh)[..., None] * low * 0.20
    y = np.mgrid[0:h, 0:w][0] / h
    glow *= (1 - 0.85 * np.clip((y - 0.62) / 0.14, 0, 1))[..., None]
    mask = Image.new("L", size, 0)
    for text, style, top, tall in ((title, "thin", 0.78, 0.10), (small, "tube", 0.90, 0.036)):
        band = (w, int(h * tall))
        mask.paste(lettering(band, text, style, False, 0.06)[0], (0, int(h * top)))
    ImageDraw.Draw(mask).line([(w * 0.38, h * 0.765), (w * 0.62, h * 0.765)], 160, 2)
    m = light(mask)[..., None]
    keep(path, glow * (1 - m) + m * (low * 0.25 + 0.75 * high))


def shelves(path, size=(384, 512), rows=5, columns=9, seed=4):
    """The lit front of a machine that sells drinks."""
    rng = np.random.default_rng(seed)
    w, h = size
    image = Image.new("RGB", size, (190, 150, 95))
    draw = ImageDraw.Draw(image)
    tall, wide = h / rows, w / columns
    for r in range(rows):
        for c in range(columns):
            x, y = (c + 0.5) * wide, (r + 0.86) * tall
            body = tuple(int(255 * (0.15 + 0.85 * v)) for v in COLORS[str(rng.choice(["gold", "amber", "ivory", "white", "red", "teal", "ivory"]))])
            a, b = wide * 0.30, tall * rng.choice([0.50, 0.64])
            draw.rounded_rectangle((x - a, y - b, x + a, y), wide * 0.10, fill=body)
            draw.rectangle((x - a, y - b * 0.62, x + a, y - b * 0.34), fill=(235, 235, 235))
            draw.rectangle((x - a * 0.75, y - b, x - a * 0.45, y), fill=tuple(min(255, v + 60) for v in body))
        draw.rectangle((0, (r + 0.87) * tall, w, (r + 0.99) * tall), fill=(20, 22, 26))
        for c in range(columns):
            draw.rectangle(((c + 0.32) * wide, (r + 0.90) * tall, (c + 0.68) * wide, (r + 0.96) * tall), fill=(255, 60, 40) if rng.random() < 0.2 else (255, 190, 90))
    image.save(path, quality=90)
