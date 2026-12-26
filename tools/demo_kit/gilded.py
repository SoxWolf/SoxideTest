"""Surfaces of a rich city: black stone with veins of gold, pale travertine,
paving in hexagons, dark metal with the marks of the brush. Colors are light,
so that a material can tint them.
"""
import numpy as np

from .surfaces import noise, save, smooth
from .urban import grid, streaks


def marble(folder, name="marble", metres=3.0, n=1024, seed=301):
    """Slabs of black stone. The veins are metal, and as smooth as the rest."""
    rng = np.random.default_rng(seed)
    which, edge = grid(n, 2, 2, 0.5)
    joint = 1 - smooth(edge, 0.0008, 0.0020)
    y, x = np.mgrid[0:n, 0:n]
    bend, cloud, fine = noise(n, seed, 5, 1.5), noise(n, seed + 1, 7, 1.2), noise(n, seed + 2, 16, 1.2)
    # Every slab is cut from another block.
    shift = rng.integers(0, n, (which.max() + 1, 2))[which]
    of = lambda f: f[(y + shift[..., 0]) % n, (x + shift[..., 1]) % n]
    vein = (1 - smooth(np.abs(of(bend)), 0.0, 0.030)) * smooth(of(cloud), 0.1, 1.0)
    thread = (1 - smooth(np.abs(of(fine)), 0.0, 0.035)) * smooth(of(bend), 0.3, 1.3)
    dirt = streaks(n, seed + 3, 40, 40)
    ground = (0.105 + 0.030 * of(cloud) + 0.008 * of(fine))[..., None] * np.array([1.0, 0.95, 0.90])
    gold = np.clip(vein + 0.6 * thread, 0, 1)[..., None]
    color = np.clip(ground, 0.02, 1) * (1 - gold) + np.array([0.72, 0.48, 0.20]) * gold
    color *= ((1 - 0.75 * joint) * (1 - 0.25 * dirt))[..., None]
    save(folder, name, color, -0.003 * joint, metres, np.clip(0.14 + 0.30 * dirt + 0.02 * of(fine) + 0.4 * joint, 0.06, 1), 1 - 0.5 * joint, 0.9 * gold[..., 0])


def travertine(folder, name="travertine", metres=3.2, n=1024, seed=321):
    """Pale stone in long blocks, with the holes and layers it grew with."""
    rng = np.random.default_rng(seed)
    which, edge = grid(n, 2, 4, 0.5)
    joint = 1 - smooth(edge, 0.0012, 0.0036)
    f = np.fft.fftfreq(n)
    # Layers: noise drawn out sideways.
    layers = np.fft.ifft2(np.fft.fft2(noise(n, seed, 60, 0.6)) * np.exp(-2 * (np.pi * 55 * f[None]) ** 2)).real
    layers /= layers.std()
    pits = smooth(layers + 0.9 * noise(n, seed + 1, 110, 0.3), 2.1, 2.9)
    blotch, dirt = noise(n, seed + 2, 5, 1.3), streaks(n, seed + 3, 34, 46)
    tone = rng.uniform(0.92, 1.05, which.max() + 1)[which]
    light = 0.66 * tone * (1 + 0.07 * layers + 0.04 * blotch) * (1 - 0.55 * pits) * (1 - 0.62 * joint) * (1 - 0.45 * dirt)
    color = light[..., None] * (np.array([1.0, 0.965, 0.90]) - (0.03 * layers)[..., None] * [0.0, 0.6, 1.4])
    save(folder, name, color, -0.0035 * pits - 0.007 * joint + 0.0003 * layers, metres, np.clip(0.60 + 0.1 * pits - 0.12 * dirt, 0, 1), 1 - 0.5 * np.maximum(joint, 0.6 * pits))


def hexagons(folder, name="hexagons", metres=3.6, n=1024, across=7, down=4, seed=341):
    """Paving in six-sided slabs with brass in some of the joints."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:n, 0:n] / n
    # Two shifted grids of middles; the nearer one has the pixel.
    u, v = x * across, y * down
    best, near, second = np.zeros((n, n), int), np.full((n, n), 9.0), np.full((n, n), 9.0)
    for half in (0, 1):
        for dc in (-1, 0, 1):
            for dr in (-1, 0, 1):
                c, r = np.floor(u - half / 2 + 0.5) + dc, np.floor(v - half / 2 + 0.5) + dr
                d = np.hypot((u - half / 2 - c) * np.sqrt(3), (v - half / 2 - r) * 3)
                which = (((r % down) * across + c % across) * 2 + half).astype(int)
                closer = d < near
                second = np.where(closer, near, np.minimum(second, d))
                best, near = np.where(closer, which, best), np.where(closer, d, near)
    edge = (second - near) / 2
    joint = 1 - smooth(edge, 0.020, 0.045)
    brass = joint * (rng.random(best.max() + 1) < 0.22)[best]
    tone = (1 + rng.normal(0, 0.16, best.max() + 1))[best]
    grit, blotch = noise(n, seed + 1, 230, 0.2), noise(n, seed + 2, 6, 1.2)
    light = 0.36 * tone * (1 + 0.05 * grit + 0.08 * blotch) * (1 - 0.7 * joint * (brass < 0.5))
    color = light[..., None] * np.array([1.0, 0.965, 0.92])
    color = color + (np.array([0.62, 0.42, 0.18]) - color) * brass[..., None]
    save(folder, name, color, 0.0004 * grit - 0.003 * joint * (brass < 0.5), metres, np.clip(0.46 + 0.05 * grit + 0.06 * blotch - 0.16 * brass, 0, 1), 1 - 0.4 * joint, 0.9 * brass)


def brushed(folder, name="brushed", metres=2.0, n=512, seed=361):
    """Sheet metal with the lines of the brush, in panels cut aslant."""
    f = np.fft.fftfreq(n)
    lines = np.fft.ifft2(np.fft.fft2(noise(n, seed, 200, 0.1)) * np.exp(-2 * (np.pi * 40 * f[None]) ** 2)).real
    lines /= lines.std()
    y, x = np.mgrid[0:n, 0:n] / n
    slant = np.minimum(np.abs((x + y) % 1 - 0.5), np.abs((x - y) % 1 - 0.5))
    joint = 1 - smooth(slant, 0.002, 0.006)
    patch, dirt = noise(n, seed + 1, 5, 1.2), streaks(n, seed + 2, 24, 30)
    light = 0.62 * (1 + 0.05 * lines + 0.05 * patch) * (1 - 0.7 * joint) * (1 - 0.35 * dirt)
    save(folder, name, light[..., None] * np.array([1.0, 0.99, 0.97]), 0.0001 * lines - 0.003 * joint, metres, np.clip(0.34 + 0.05 * lines + 0.25 * dirt, 0, 1), 1 - 0.4 * joint, 1 - 0.5 * dirt)


DRAWN = {"marble": marble, "travertine": travertine, "hexagons": hexagons, "brushed": brushed}
