"""Pictures of materials: color, normal and "orm" (occlusion, roughness, metal).

Everything repeats without a seam. A surface starts as a height field in
metres; the normal map and the shade in its joints follow from that. Scanned
surfaces are brought into the same three pictures with `scanned`.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def smooth(x, low=0.0, high=1.0):
    t = np.clip((x - low) / (high - low), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def blur(field, pixels):
    """Gaussian, across the edges of the picture."""
    f = [np.fft.fftfreq(n) for n in field.shape]
    keep = np.exp(-2 * (np.pi * pixels) ** 2 * (f[0][:, None] ** 2 + f[1][None] ** 2))
    return np.fft.ifft2(np.fft.fft2(field) * keep).real


def noise(n, seed, waves, fade=1.0):
    """Noise from about `waves` bumps per side down to single pixels, mean 0
    and deviation 1. A higher `fade` leaves less of the fine grain."""
    rng = np.random.default_rng(seed)
    fy, fx = np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n, indexing="ij")
    f = np.hypot(fx, fy)
    strength = np.where(f < 0.5, 0, 1 / (1 + (f / waves) ** 2) ** ((1 + fade) / 2))
    out = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * strength).real
    return (out - out.mean()) / out.std()


def cells(points, n, warp=(0.0, 0.0), stretch=(1.0, 1.0)):
    """For every pixel the nearest of `points` (x, y in 0..1) and how far it
    is from the border to the next one."""
    y, x = np.mgrid[0:n, 0:n] / n
    x, y = x + warp[0], y + warp[1]
    near, second = np.full((n, n), 9.0), np.full((n, n), 9.0)
    which = np.zeros((n, n), int)
    for i, (px, py) in enumerate(points):
        dx, dy = (x - px + 0.5) % 1 - 0.5, (y - py + 0.5) % 1 - 0.5
        d = np.hypot(dx * stretch[0], dy * stretch[1])
        closer = d < near
        second = np.where(closer, near, np.minimum(second, d))
        which = np.where(closer, i, which)
        near = np.where(closer, d, near)
    return which, (second - near) / 2


def courses(n, rows, seed, lengths, warp):
    """Stones in rows of different height, like a wall: which stone, and how
    far its edge is, in shares of the picture."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / n
    x, y = (x + warp[0]) % 1, (y + warp[1]) % 1
    tall = rng.uniform(0.75, 1.3, rows)
    lines = np.concatenate([[0], np.cumsum(tall / tall.sum())])
    row = np.clip(np.searchsorted(lines, y, "right") - 1, 0, rows - 1)
    which, edge = np.zeros((n, n), int), np.zeros((n, n))
    first = 0
    for r in range(rows):
        here = row == r
        wide = rng.uniform(*lengths, 40)
        wide = wide[:max(2, int(np.searchsorted(np.cumsum(wide), 1.0)))]
        ends = np.concatenate([[0], np.cumsum(wide / wide.sum())])
        along = (x[here] + rng.random()) % 1
        k = np.clip(np.searchsorted(ends, along, "right") - 1, 0, len(wide) - 1)
        which[here] = first + k
        dx = np.minimum(along - ends[k], ends[k + 1] - along)
        dy = np.minimum(y[here] - lines[r], lines[r + 1] - y[here])
        round_ = 0.02  # corners
        edge[here] = round_ - np.hypot(np.maximum(round_ - dx, 0), np.maximum(round_ - dy, 0)) \
            + np.maximum(np.minimum(dx, dy) - round_, 0)
        first += len(wide)
    return which, edge


def save(folder, name, color, height, metres, rough, occlusion=1.0, metal=0.0, quality=90):
    """`color` in 0..1 as seen on screen, `height` in metres."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    n = height.shape[0]
    step = metres / n
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / (2 * step)
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / (2 * step)
    normal = np.stack([-dx, dy, np.ones_like(dx)], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    orm = np.stack([np.broadcast_to(np.asarray(c, float), height.shape) for c in (occlusion, rough, metal)], -1)
    for kind, data in (("color", color), ("normal", normal * 0.5 + 0.5), ("orm", orm)):
        picture = Image.fromarray(np.uint8(np.clip(data, 0, 1) * 255 + 0.5))
        picture.save(folder / f"{name}_{kind}.jpg", quality=quality, subsampling=0)


def scanned(folder, name, color, normal, orm, size=1024, turn=False):
    """A photographed surface. `turn` lays its grain along V."""
    for kind, picture in (("color", color), ("normal", normal), ("orm", orm)):
        picture = Image.open(picture).convert("RGB").resize((size, size), Image.LANCZOS)
        if turn:
            picture = picture.transpose(Image.ROTATE_90)
            if kind == "normal":
                r, g, b = picture.split()
                picture = Image.merge("RGB", (g.point(lambda v: 255 - v), r, b))
        Path(folder).mkdir(parents=True, exist_ok=True)
        picture.save(Path(folder) / f"{name}_{kind}.jpg", quality=90, subsampling=0)


def tones(palette, which, seed, spread=0.1):
    """A color of `palette` for every stone, each a little lighter or darker."""
    rng = np.random.default_rng(seed)
    count = which.max() + 1
    base = np.array(palette, float)[rng.integers(0, len(palette), count)]
    return (base * (1 + rng.normal(0, spread, (count, 1))))[which]


def cobbles(folder, name="cobbles", metres=2.0, per_side=17, n=1024, seed=4):
    """Split porphyry cubes in wavy rows with sand and moss between."""
    rng = np.random.default_rng(seed)
    points = [((i + 0.5 * (j % 2) + rng.uniform(-0.17, 0.17)) / per_side,
               (j + 0.5 + rng.uniform(-0.12, 0.12)) / (per_side + 1))
              for j in range(per_side + 1) for i in range(per_side)]
    warp = [noise(n, seed + k, 5, 2) * 0.004 + noise(n, seed + 7 + k, 60, 1) * 0.0009 for k in (1, 2)]
    which, edge = cells(points, n, warp)
    edge *= metres
    count = which.max() + 1
    y, x = np.mgrid[0:n, 0:n] / n
    px, py = np.array(points).T
    lean = rng.normal(0, 0.055, (count, 2))
    dx, dy = ((x - px[which] + 0.5) % 1 - 0.5) * metres, ((y - py[which] + 0.5) % 1 - 0.5) * metres
    top = smooth(edge, 0.002, 0.03)
    split = noise(n, seed + 3, 40, 0.9)
    height = 0.019 * top ** 0.6 + top * (rng.normal(0, 0.0022, count)[which] + lean[which, 0] * dx
                                         + lean[which, 1] * dy + 0.0011 * split)
    joint = 1 - smooth(edge, 0.003, 0.009)
    height += joint * 0.0012 * noise(n, seed + 5, 200, 0.4)
    stone = tones([(0.43, 0.40, 0.38), (0.36, 0.35, 0.35), (0.47, 0.39, 0.35), (0.40, 0.35, 0.34),
                   (0.50, 0.46, 0.42)], which, seed, 0.13)
    stone = stone * (1 + 0.09 * split + 0.05 * noise(n, seed + 6, 200, 0.2))[..., None]
    moss = smooth(noise(n, seed + 8, 4, 1.5), 0.2, 1.4)[..., None]
    sand = np.array([0.20, 0.175, 0.145]) * (1 - moss) + np.array([0.15, 0.17, 0.085]) * moss
    sand = sand * (1 + 0.2 * noise(n, seed + 9, 200, 0.3))[..., None]
    color = stone + (sand - stone) * joint[..., None]
    occlusion = np.clip(1 - 26 * np.maximum(blur(height, 9) - height, 0), 0.25, 1)
    save(folder, name, color, height, metres, 0.62 + 0.06 * split + 0.3 * joint, occlusion)


def masonry(folder, name="masonry", metres=2.0, rows=8, n=1024, seed=21):
    """Rough blocks of local stone laid in rows, with light mortar."""
    warp = [noise(n, seed + k, 7, 1.6) * 0.004 + noise(n, seed + 7 + k, 70, 0.9) * 0.0012 for k in (1, 2)]
    which, edge = courses(n, rows, seed, (0.13, 0.34), warp)
    edge *= metres
    rng = np.random.default_rng(seed)
    chips = noise(n, seed + 3, 18, 0.9)
    top = smooth(edge, 0.006, 0.03)
    height = 0.02 * top + top * (rng.normal(0, 0.004, which.max() + 1)[which] + 0.0028 * chips)
    mortar = 1 - smooth(edge, 0.007, 0.014)
    height += mortar * 0.0012 * noise(n, seed + 5, 150, 0.5)
    stone = tones([(0.52, 0.48, 0.42), (0.45, 0.43, 0.40), (0.58, 0.52, 0.43), (0.40, 0.38, 0.36),
                   (0.50, 0.43, 0.36)], which, seed + 1, 0.11)
    stone = stone * (1 + 0.10 * chips + 0.05 * noise(n, seed + 6, 160, 0.3))[..., None]
    lime = np.array([0.56, 0.53, 0.47]) * (1 + 0.08 * noise(n, seed + 9, 90, 0.5))[..., None]
    color = stone + (lime - stone) * mortar[..., None]
    color = color * (1 - 0.12 * smooth(noise(n, seed + 11, 3, 1.5), 0, 1.6))[..., None]
    occlusion = np.clip(1 - 18 * np.maximum(blur(height, 10) - height, 0), 0.3, 1)
    save(folder, name, color, height, metres, 0.86 + 0.04 * chips, occlusion)


def fired_clay(folder, name="clay", metres=1.6, patches=8, n=1024, seed=33):
    """Clay of different firings in a chessboard of patches: every roof tile
    takes its color from another one."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] * patches // n
    which = y * patches + x
    color = tones([(0.52, 0.31, 0.22), (0.45, 0.26, 0.19), (0.58, 0.38, 0.27), (0.38, 0.24, 0.19),
                   (0.50, 0.35, 0.26)], which, seed, 0.12)
    grain, spots = noise(n, seed + 1, 30, 0.7), noise(n, seed + 2, 12, 1.2)
    lichen = smooth(spots, 1.1, 2.2)[..., None] * 0.6
    color = color * (1 + 0.10 * grain)[..., None]
    color = color + (np.array([0.45, 0.43, 0.33]) - color) * lichen
    color = color * (1 - 0.25 * smooth(noise(n, seed + 3, 9, 1.3), 0.5, 2.0))[..., None]
    save(folder, name, color, 0.0009 * grain, metres, 0.82 + 0.05 * grain)


def forged_iron(folder, name="iron", metres=0.6, n=512, seed=41):
    """Hammered iron under old black paint, brown where it is worn."""
    dents, grain = noise(n, seed, 26, 2.5), noise(n, seed + 1, 120, 0.4)
    rust = smooth(noise(n, seed + 2, 7, 1.0), 0.9, 2.0)[..., None]
    color = np.array([0.105, 0.105, 0.11]) * (1 + 0.12 * grain)[..., None]
    color = color + (np.array([0.24, 0.13, 0.08]) - color) * rust
    save(folder, name, color, 0.0007 * dents, metres, 0.46 + 0.05 * grain + 0.35 * rust[..., 0], 1.0,
         0.75 * (1 - rust[..., 0]))


def earth(folder, name="earth", metres=4.0, n=1024, seed=51):
    """Trodden soil with small stones and thin grass."""
    rng = np.random.default_rng(seed)
    clods, grain = noise(n, seed, 24, 0.9), noise(n, seed + 1, 200, 0.4)
    which, edge = cells(rng.random((260, 2)), n, [noise(n, seed + k, 40, 1) * 0.002 for k in (3, 4)])
    pebble = smooth(edge, 0.012, 0.017) * (rng.random(260)[which] < 0.45)
    green = smooth(noise(n, seed + 5, 8, 1.0), -0.6, 1.0)[..., None]
    soil = np.array([0.30, 0.235, 0.165]) * (1 + 0.13 * clods + 0.1 * grain)[..., None]
    turf = np.array([0.215, 0.25, 0.105]) * (1 + 0.12 * clods + 0.22 * grain)[..., None]
    color = soil + (turf - soil) * green
    stone = tones([(0.42, 0.40, 0.37), (0.36, 0.34, 0.31)], which, seed, 0.12)
    color = color + (stone - color) * pebble[..., None]
    save(folder, name, color, 0.006 * clods + 0.0015 * grain + 0.008 * pebble, metres, 0.94)


def hewn_stone(folder, name="stone", metres=1.5, n=1024, seed=61):
    """Grey limestone worked with a pick, dark where water runs."""
    dents, grain = noise(n, seed, 34, 1.4), noise(n, seed + 1, 180, 0.4)
    veins, damp = noise(n, seed + 2, 5, 1.0), smooth(noise(n, seed + 3, 4, 1.4), 0.3, 2.0)
    color = np.array([0.50, 0.475, 0.43]) * (1 + 0.07 * dents + 0.06 * grain + 0.07 * veins - 0.25 * damp)[..., None]
    save(folder, name, color, 0.0016 * dents + 0.0004 * grain, metres, 0.84 + 0.04 * grain, 1 - 0.2 * smooth(-dents, 0.5, 2.5))


def sand(folder, name="sand", metres=3.0, n=1024, seed=81):
    """Sand with the small ridges water leaves, a few pebbles in it."""
    y = np.mgrid[0:n, 0:n][0] / n
    bend, grain = noise(n, seed, 5, 1.2), noise(n, seed + 1, 300, 0.2)
    ridges = np.sin(2 * np.pi * (26 * y + 0.75 * bend)) * smooth(noise(n, seed + 2, 4, 1.2), -1.2, 0.8)
    rng = np.random.default_rng(seed)
    which, edge = cells(rng.random((150, 2)), n, [noise(n, seed + k, 40, 1) * 0.002 for k in (3, 4)])
    pebble = smooth(edge, 0.026, 0.030) * (rng.random(150)[which] < 0.35)
    color = np.array([0.66, 0.55, 0.40]) * (1 + 0.05 * bend + 0.045 * ridges + 0.07 * grain)[..., None]
    stone = tones([(0.50, 0.46, 0.41), (0.40, 0.38, 0.36), (0.62, 0.57, 0.50)], which, seed, 0.1)
    color = color + (stone - color) * pebble[..., None]
    save(folder, name, color, 0.0045 * ridges + 0.0006 * grain + 0.006 * pebble, metres, 0.93)


def meadow(folder, name="meadow", metres=5.0, n=1024, seed=86):
    """Short grass, thick and thin."""
    patch, tufts, blades = noise(n, seed, 6, 1.1), noise(n, seed + 1, 70, 0.6), noise(n, seed + 2, 300, 0.1)
    green, dry = np.array([0.215, 0.275, 0.095]), np.array([0.36, 0.33, 0.17])
    color = (green + (dry - green) * smooth(patch, 0.0, 2.2)[..., None]) * (1 + 0.16 * tufts + 0.24 * blades)[..., None]
    save(folder, name, color, 0.010 * tufts + 0.004 * blades, metres, 0.95)


def hay(folder, name="hay", metres=1.0, n=768, seed=88):
    """Pressed stalks, lying mostly one way."""
    rng = np.random.default_rng(seed)
    count = 5200
    level, shade = Image.new("F", (n, n), 0.0), Image.new("F", (n, n), 0.45)
    high, tone = ImageDraw.Draw(level), ImageDraw.Draw(shade)
    for i in range(count):
        x, y = rng.uniform(0, n, 2)
        a, long = rng.normal(0, 0.45), rng.uniform(0.05, 0.16) * n
        dx, dy, t = np.cos(a) * long, np.sin(a) * long, rng.uniform(0.55, 1.25)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                line = (x + ox, y + oy, x + ox + dx, y + oy + dy)
                if max(line[0], line[2]) > 0 and min(line[0], line[2]) < n and max(line[1], line[3]) > 0 and min(line[1], line[3]) < n:
                    high.line(line, fill=0.35 + 0.65 * i / count, width=3)
                    tone.line(line, fill=t * (0.65 + 0.35 * i / count), width=3)
    level, shade = np.asarray(level, float), np.asarray(shade, float)
    color = np.array([0.98, 0.80, 0.44]) * shade[..., None] * (1 + 0.07 * noise(n, seed, 5, 1.0))[..., None]
    save(folder, name, color, 0.004 * level, metres, 0.95, 0.5 + 0.5 * smooth(level, 0.2, 0.8))


def asphalt(folder, name="asphalt", metres=3.0, n=1024, seed=89):
    """Rolled tar with its grit worn bare, and a few mended cracks."""
    rng = np.random.default_rng(seed)
    grit, coarse, worn = noise(n, seed, 330, 0.1), noise(n, seed + 1, 150, 0.4), noise(n, seed + 2, 5, 1.2)
    which, edge = cells(rng.random((9, 2)), n, [noise(n, seed + k, 9, 1.0) * 0.03 for k in (3, 4)])
    crack = (1 - smooth(edge, 0.0006, 0.0016)) * smooth(noise(n, seed + 6, 4, 1.0), 0.4, 0.9)
    light = np.clip(0.33 + 0.045 * grit + 0.022 * coarse + 0.022 * worn, 0.08, 0.6)
    color = np.array([1.0, 0.985, 0.955]) * (light * (1 - 0.6 * crack))[..., None]
    save(folder, name, color, 0.0008 * grit + 0.0007 * coarse - 0.002 * crack, metres, 0.86 + 0.03 * grit - 0.04 * worn)


def woven(folder, name="canvas", color=(0.70, 0.62, 0.47), metres=0.8, threads=150, n=512, seed=95):
    """Coarse cloth."""
    y, x = np.mgrid[0:n, 0:n] / n
    over = np.sign(np.sin(np.pi * threads * x) * np.sin(np.pi * threads * y))
    cloth = np.where(over > 0, np.abs(np.sin(np.pi * threads * x)), np.abs(np.sin(np.pi * threads * y)))
    stain = noise(n, seed, 4, 1.3)
    picture = np.array(color) * (0.88 + 0.14 * cloth + 0.05 * stain + 0.03 * noise(n, seed + 1, 90, 0.3))[..., None]
    save(folder, name, picture, 0.0003 * cloth, metres, 0.92)


def rusted_paint(folder, name, color, metres=1.5, n=1024, seed=101, rust=0.35):
    """Old paint on sheet metal: chalky, scratched, eaten by rust in patches."""
    big, small, grain = noise(n, seed, 6, 1.2), noise(n, seed + 1, 40, 0.9), noise(n, seed + 2, 220, 0.3)
    eaten = smooth(big + 0.55 * small, 1.5 - 2.2 * rust, 2.0 - 2.2 * rust)
    halo = smooth(big + 0.55 * small, 0.9 - 2.2 * rust, 1.9 - 2.2 * rust)
    scratch = smooth(noise(n, seed + 3, 9, 0.6) * 0.4 + np.abs(np.roll(grain, 3, 0) + grain) * 0.35, 0.95, 1.15) * 0.6
    paint = np.array(color) * (1 + 0.05 * grain + 0.07 * big)[..., None]
    brown = np.array([0.36, 0.19, 0.10]) * (1 + 0.28 * small + 0.18 * grain)[..., None]
    picture = paint + (np.array([0.45, 0.30, 0.20]) - paint) * (0.45 * halo)[..., None]
    picture = picture + (brown - picture) * eaten[..., None]
    picture = picture + (np.array([0.55, 0.54, 0.52]) - picture) * (scratch * (1 - eaten))[..., None]
    height = 0.0005 * eaten * (grain + small) - 0.0006 * eaten - 0.0002 * scratch
    save(folder, name, picture, height, metres, np.clip(0.42 + 0.5 * eaten + 0.18 * halo + 0.04 * grain, 0, 1), 1.0, 0.0)


def galvanized(folder, name="sheet", metres=1.6, n=1024, seed=111):
    """Zinc in crystals, with white bloom and streaks of rust running down."""
    rng = np.random.default_rng(seed)
    which, _ = cells(rng.random((900, 2)), n, [noise(n, seed + k, 60, 0.6) * 0.004 for k in (1, 2)])
    flake = rng.uniform(0.86, 1.10, 900)[which]
    streak = smooth(blur(noise(n, seed + 3, 70, 0.6).mean(0, keepdims=True).repeat(n, 0), 2) * 3 + noise(n, seed + 4, 5, 1.0), 1.2, 2.6)
    bloom = smooth(noise(n, seed + 5, 8, 1.1), 0.5, 1.8)
    color = np.array([0.60, 0.62, 0.63]) * flake[..., None]
    color = color + (np.array([0.70, 0.71, 0.70]) - color) * (0.6 * bloom)[..., None]
    color = color + (np.array([0.42, 0.25, 0.15]) - color) * (0.75 * streak)[..., None]
    save(folder, name, color, 0.0001 * flake, metres, np.clip(0.40 + 0.25 * bloom + 0.4 * streak, 0, 1), 1.0, 0.75 * (1 - streak) * (1 - 0.6 * bloom))


def conveyor_belt(folder, name="belt", metres=1.2, n=1024, seed=121):
    """Black rubber with ribs in arrows, its middle worn and dusty."""
    y, x = np.mgrid[0:n, 0:n] / n
    across = np.abs((x * metres) % metres - metres / 2)
    along = (y * metres + 0.45 * across) % 0.3
    rib = smooth(0.022 - np.abs(along - 0.15), 0.0, 0.008) * smooth(across, 0.03, 0.05) * (1 - smooth(across, 0.50, 0.53))
    grain, dust = noise(n, seed, 240, 0.3), noise(n, seed + 1, 7, 1.2)
    dirt = np.clip(0.35 + 0.25 * dust, 0, 1) * (1 - 0.6 * rib)
    color = np.array([0.115, 0.115, 0.12]) * (1 + 0.10 * grain)[..., None]
    color = color + (np.array([0.34, 0.29, 0.23]) - color) * (0.6 * dirt)[..., None]
    save(folder, name, color, 0.010 * rib + 0.0003 * grain, metres, 0.80 + 0.12 * dirt)


def wooded_hills(folder, name="hills", metres=60.0, n=1024, seed=71):
    """Meadows and forest floor seen from far away."""
    woods, tufts, grain = noise(n, seed, 5, 1.3), noise(n, seed + 1, 60, 0.8), noise(n, seed + 2, 220, 0.3)
    mix = smooth(woods, -0.5, 0.4)[..., None]
    meadow = np.array([0.27, 0.30, 0.13]) * (1 + 0.10 * tufts + 0.08 * grain)[..., None]
    forest = np.array([0.13, 0.155, 0.075]) * (1 + 0.22 * tufts + 0.12 * grain)[..., None]
    save(folder, name, meadow + (forest - meadow) * mix, 0.10 * tufts, metres, 0.95)


def skin_grain(path, n=2048, seed=91):
    """Pores and fine lines of skin as a normal map for a whole body."""
    pores = noise(n, seed, 420, 0.2)
    height = np.minimum(pores, 0.4) + 0.5 * noise(n, seed + 1, 120, 0.6)
    dx = np.roll(height, -1, 1) - np.roll(height, 1, 1)
    dy = np.roll(height, -1, 0) - np.roll(height, 1, 0)
    normal = np.stack([-0.11 * dx, 0.11 * dy, np.ones_like(dx)], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    Image.fromarray(np.uint8((normal * 0.5 + 0.5) * 255 + 0.5)).save(path, quality=80, subsampling=0)


def paper_label(path, title, lines, size=(640, 512)):
    """A label for a bottle, on laid paper."""
    w, h = size
    paper = 0.93 + 0.012 * noise(1024, 7, 200, 0.3)[:h, :w]
    picture = Image.fromarray(np.uint8(np.clip(paper[..., None] * [1.0, 0.96, 0.87], 0, 1) * 255))
    pen, ink = ImageDraw.Draw(picture), (62, 22, 24)
    for inset, width in ((22, 4), (32, 1)):
        pen.rectangle((inset, inset, w - inset, h - inset), outline=ink, width=width)
    pen.text((w / 2, h * 0.34), title, ink, ImageFont.load_default(92), "mm")
    pen.line((w * 0.3, h * 0.52, w * 0.7, h * 0.52), ink, 2)
    for i, line in enumerate(lines):
        pen.text((w / 2, h * (0.63 + 0.12 * i)), line, ink, ImageFont.load_default(38), "mm")
    picture.save(path, quality=90)


def treasure_map(path, size=(1024, 736), seed=17):
    """An island in ink on old parchment, with a way to a cross; no words, so
    that it can be read in every language."""
    w, h = size
    scale = 2
    x, y = np.meshgrid(np.linspace(0, 1, w * scale), np.linspace(0, h / w, h * scale))
    rough = noise(w * scale, seed, 6, 1.5)[:h * scale] * 0.055
    land = 0.30 - np.hypot((x - 0.50) * 0.80, (y - 0.36) * 1.15) - rough
    stains = noise(w * scale, seed + 1, 5, 1.5)[:h * scale]
    fibres = noise(w * scale, seed + 2, 160, 0.4)[:h * scale]
    edge = np.minimum(np.minimum(x, 1 - x), np.minimum(y, h / w - y))
    color = np.array([0.83, 0.71, 0.49]) * (1 + 0.05 * stains + 0.02 * fibres)[..., None]
    color *= (1 - 0.42 * np.exp(-edge / 0.030) - 0.10 * (stains > 1.3))[..., None]
    ink = np.array([0.23, 0.13, 0.07])
    color = np.where((land > 0)[..., None], color * [0.97, 0.99, 0.86], color * [0.90, 0.97, 1.0])
    lines = np.exp(-(land / 0.0035) ** 2)
    for out, strength in ((0.018, 0.45), (0.034, 0.28), (0.050, 0.16)):
        lines = np.maximum(lines, strength * np.exp(-((land + out) / 0.0016) ** 2))
    color += (ink - color) * lines[..., None]
    image = Image.fromarray(np.uint8(np.clip(color, 0, 1) * 255))
    draw, unit = ImageDraw.Draw(image), w * scale
    dark, red = (62, 36, 20), (158, 28, 18)
    at = lambda px, py: (px * unit, py * unit)
    for px, py, s in ((0.42, 0.24, 0.036), (0.47, 0.21, 0.046), (0.53, 0.235, 0.038), (0.50, 0.265, 0.032)):
        draw.polygon([at(px - s, py + s * 0.8), at(px, py - s), at(px + s, py + s * 0.8)], fill=(196, 168, 118))
        draw.line([at(px - s, py + s * 0.8), at(px, py - s), at(px + s, py + s * 0.8)], fill=dark, width=unit // 340, joint="curve")
        for k in range(4):
            draw.line([at(px + s * (0.12 + 0.2 * k), py - s * (0.72 - 0.36 * k)), at(px + s * (0.02 + 0.2 * k), py + s * 0.55)], fill=dark, width=unit // 700)
    rng = np.random.default_rng(seed)
    for _ in range(16):
        px, py = rng.normal(0.36, 0.030), rng.normal(0.41, 0.026)
        draw.polygon([at(px - 0.010, py), at(px, py - 0.027), at(px + 0.010, py)], fill=(120, 124, 72), outline=dark)
    way = [(0.32, 0.31), (0.37, 0.335), (0.43, 0.36), (0.47, 0.42), (0.54, 0.44), (0.60, 0.41), (0.645, 0.36)]
    for (ax, ay), (bx, by) in zip(way, way[1:]):
        for k in range(0, 5, 2):
            p, q = k / 5, (k + 1) / 5
            draw.line([at(ax + (bx - ax) * p, ay + (by - ay) * p), at(ax + (bx - ax) * q, ay + (by - ay) * q)], fill=red, width=unit // 210)
    for s in (-1, 1):
        draw.line([at(0.665 - 0.022, 0.335 - 0.022 * s), at(0.665 + 0.022, 0.335 + 0.022 * s)], fill=red, width=unit // 120)
    cx, cy = 0.875, 0.575
    for k in range(16):
        a, long = np.pi * k / 8, (0.078, 0.034, 0.052, 0.034)[k % 4]
        tip, left = (cx + long * np.sin(a), cy - long * np.cos(a)), (cx + 0.012 * np.sin(a - 0.5), cy - 0.012 * np.cos(a - 0.5))
        draw.polygon([at(cx, cy), at(*left), at(*tip)], fill=dark)
        draw.line([at(cx, cy), at(cx + 0.012 * np.sin(a + 0.5), cy - 0.012 * np.cos(a + 0.5)), at(*tip)], fill=dark, width=unit // 900)
    draw.ellipse([*at(cx - 0.058, cy - 0.058), *at(cx + 0.058, cy + 0.058)], outline=dark, width=unit // 600)
    draw.rectangle([*at(0.022, 0.022), *at(0.978, h / w - 0.022)], outline=dark, width=unit // 500)
    image.resize(size, Image.LANCZOS).save(path, quality=88)


def race_banner(path, text, size=(1536, 216)):
    """Cream cloth with red letters between chequered ends."""
    w, h = size
    picture = Image.new("RGB", size, (232, 220, 190))
    pen, side = ImageDraw.Draw(picture), h // 6
    for i in range(6):
        for k in range(6):
            for x in (k * side, w - (k + 1) * side):
                pen.rectangle((x, i * side, x + side - 1, i * side + side - 1), fill=(28, 27, 28) if (i + k + (x > w / 2)) % 2 else (232, 220, 190))
    for y in (h * 0.09, h * 0.91):
        pen.line((6.3 * side, y, w - 6.3 * side, y), (150, 24, 20), 6)
    pen.text((w / 2, h / 2), text, (150, 24, 20), ImageFont.load_default(128), "mm", stroke_width=3, stroke_fill=(150, 24, 20))
    cloth = 1 + 0.02 * noise(2048, 9, 300, 0.3)[:h, :w, None]
    Image.fromarray(np.uint8(np.clip(np.asarray(picture) * cloth, 0, 255))).save(path, quality=90)


def lit_room(path, seed=5, size=(256, 384)):
    """What a window shows at night: a lamp behind drawn-back curtains."""
    w, h = size
    y, x = np.mgrid[0:h, 0:w]
    x, y = x / w * 2 - 1, y / h
    lamp = np.exp(-((x - 0.1) ** 2 * 1.6 + (y - 0.32) ** 2 * 3.5))
    room = np.array([1.0, 0.60, 0.26]) * (0.20 + 0.8 * lamp)[..., None]
    room = room * (1 - 0.55 * smooth(y, 0.72, 0.78))[..., None]
    open_ = 0.38 + 0.38 * smooth(y, 0.05, 0.75)
    curtain = smooth(np.abs(x), open_ - 0.03, open_ + 0.03)
    folds = 0.75 + 0.25 * np.sin(np.abs(x) * 42 + 3 * y)
    cloth = np.array([1.0, 0.70, 0.42]) * ((0.30 + 0.35 * lamp) * folds)[..., None]
    picture = room + (cloth - room) * curtain[..., None]
    Image.fromarray(np.uint8(np.clip(picture, 0, 1) ** (1 / 1.4) * 255)).save(path)
