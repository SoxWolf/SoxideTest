"""Surfaces of a city that has seen better days: cast concrete, sheet metal,
small tiles, paving, shutters. Colors are light, so that a material can tint
them.
"""
import numpy as np

from .surfaces import blur, noise, save, smooth


def grid(n, across, down, shift=0.0):
    """Which field of a grid every pixel is in, and how far its edge is, in
    shares of the picture. `shift` moves every other row by that share."""
    y, x = np.mgrid[0:n, 0:n] / n
    row = np.floor(y * down)
    along = (x * across + shift * (row % 2)) % across
    u, v = along % 1, (y * down) % 1
    edge = np.minimum(np.minimum(u, 1 - u) / across, np.minimum(v, 1 - v) / down)
    return (row * across + np.floor(along)).astype(int), edge


def streaks(n, seed, long=30.0, waves=60):
    """Dirt that rain has drawn down a wall, 0 to 1."""
    f = noise(n, seed, waves, 0.4)
    k = np.fft.fftfreq(n)[:, None]
    f = np.fft.ifft2(np.fft.fft2(f) * np.exp(-2 * (np.pi * long * k) ** 2)).real
    return smooth(f / f.std(), 0.3, 2.4) * smooth(noise(n, seed + 1, 4, 1.4), -0.8, 1.2)


def concrete(folder, name="concrete", metres=3.2, n=1024, seed=201):
    """Cast in panels, with the holes of the ties, stained by years of rain."""
    rng = np.random.default_rng(seed)
    which, edge = grid(n, 2, 2)
    y, x = np.mgrid[0:n, 0:n] / n
    joint = 1 - smooth(edge, 0.0012, 0.0032)
    holes = np.zeros((n, n))
    for cx in (0.125, 0.375, 0.625, 0.875):
        for cy in (0.125, 0.375, 0.625, 0.875):
            holes = np.maximum(holes, 1 - smooth(np.hypot(x - cx, y - cy), 0.0045, 0.0062))
    pores = smooth(noise(n, seed, 190, 0.2), 2.0, 2.8)
    blotch, grain, dirt = noise(n, seed + 1, 5, 1.3), noise(n, seed + 2, 120, 0.3), streaks(n, seed + 3)
    tone = rng.uniform(0.92, 1.06, 4)[which]
    light = 0.56 * tone * (1 + 0.05 * blotch + 0.03 * grain) * (1 - 0.42 * dirt) * (1 - 0.55 * np.maximum(joint, holes)) * (1 - 0.3 * pores)
    color = light[..., None] * (np.array([1.0, 0.985, 0.96]) - dirt[..., None] * [0.0, 0.03, 0.07])
    save(folder, name, color, 0.0009 * blotch + 0.0003 * grain - 0.006 * joint - 0.010 * holes - 0.002 * pores, metres, 0.80 + 0.04 * grain - 0.10 * dirt, 1 - 0.5 * np.maximum(joint, holes))


def panels(folder, name="panels", metres=2.4, n=1024, seed=221):
    """Painted sheet metal in riveted panels; the paint has come off at the
    seams, and rust runs from there."""
    rng = np.random.default_rng(seed)
    which, edge = grid(n, 2, 3, 0.5)
    y, x = np.mgrid[0:n, 0:n] / n
    joint = 1 - smooth(edge, 0.0010, 0.0024)
    rivet = np.zeros((n, n))
    u, v = (x * 2 + 0.5 * (np.floor(y * 3) % 2)) % 1, (y * 3) % 1
    for a in np.linspace(0.05, 0.95, 7):
        for b in (0.05, 0.95):
            rivet = np.maximum(rivet, 1 - smooth(np.hypot((u - a) / 2, (v - b) / 3), 0.0034, 0.0052))
    patch, grain = noise(n, seed, 9, 1.1), noise(n, seed + 1, 200, 0.2)
    bare = smooth(patch + 0.35 * grain + 1.6 * (1 - smooth(edge, 0.0, 0.022)), 1.6, 2.1)
    rust = np.clip(streaks(n, seed + 4, 40, 45) * 0.9 + bare * smooth(grain, -0.4, 1.2) * 0.8, 0, 1)
    tone = rng.uniform(0.88, 1.08, 6)[which]
    paint = np.array([0.60, 0.61, 0.62]) * (tone * (1 + 0.03 * patch + 0.015 * grain))[..., None]
    color = paint + (np.array([0.42, 0.42, 0.43]) - paint) * bare[..., None]
    color = color + (np.array([0.27, 0.145, 0.075]) * (1 + 0.2 * grain)[..., None] - color) * (0.75 * rust)[..., None]
    color *= (1 - 0.6 * joint)[..., None]
    save(folder, name, color, 0.0006 * patch - 0.004 * joint + 0.0022 * rivet - 0.0003 * bare, metres, np.clip(0.44 + 0.35 * rust + 0.04 * grain, 0, 1),
         1 - 0.45 * joint, np.clip(0.25 + 0.6 * bare - 0.7 * rust, 0, 1))


def tiles(folder, name="tiles", metres=1.2, n=1024, seed=241):
    """The small glazed tiles of old blocks of flats, some gone."""
    rng = np.random.default_rng(seed)
    which, edge = grid(n, 12, 24, 0.5)
    joint = 1 - smooth(edge, 0.0010, 0.0026)
    gone = (rng.random(which.max() + 1) < 0.035)[which]
    tone = (1 + rng.normal(0, 0.07, which.max() + 1))[which]
    dirt, grain = streaks(n, seed + 1, 34, 50), noise(n, seed + 2, 90, 0.5)
    light = np.where(gone, 0.30, 0.66 * tone) * (1 - 0.4 * dirt) * (1 - 0.5 * joint) * (1 + 0.02 * grain)
    color = light[..., None] * np.array([1.0, 0.985, 0.95])
    save(folder, name, color, np.where(gone, -0.004, 0.0) - 0.0024 * joint + 0.0002 * grain, metres, np.where(gone | (joint > 0.5), 0.9, 0.22 + 0.4 * dirt), 1 - 0.4 * joint)


def pavers(folder, name="pavers", metres=2.4, n=1024, seed=261):
    """Slabs of a pavement, chewing gum included."""
    rng = np.random.default_rng(seed)
    which, edge = grid(n, 4, 8, 0.5)
    joint = 1 - smooth(edge, 0.0012, 0.0028)
    tone = (1 + rng.normal(0, 0.10, which.max() + 1))[which]
    grit, blotch = noise(n, seed + 1, 260, 0.1), noise(n, seed + 2, 6, 1.2)
    y, x = np.mgrid[0:n, 0:n] / n
    gum = np.zeros((n, n))
    for cx, cy, r in zip(rng.random(38), rng.random(38), rng.uniform(0.004, 0.009, 38)):
        gum = np.maximum(gum, 1 - smooth(np.hypot(x - cx, (y - cy) * 1.2), r * 0.8, r))
    light = 0.40 * tone * (1 + 0.07 * grit + 0.08 * blotch) * (1 - 0.6 * joint) * (1 - 0.45 * gum)
    color = light[..., None] * np.array([1.0, 0.99, 0.97])
    save(folder, name, color, 0.0006 * grit - 0.004 * joint + 0.001 * gum, metres, 0.74 + 0.05 * grit - 0.06 * blotch, 1 - 0.4 * joint)


def shutter(folder, name="shutter", metres=2.0, slats=24, n=1024, seed=281):
    """A roller shutter, sprayed on more than once. The picture is a whole one."""
    y = np.mgrid[0:n, 0:n][0] / n
    wave = np.abs(np.sin(np.pi * y * slats))
    patch, grain, dirt = noise(n, seed, 6, 1.2), noise(n, seed + 1, 170, 0.3), streaks(n, seed + 2, 26, 40)
    base = np.array([0.36, 0.37, 0.39]) * (1 + 0.05 * patch + 0.03 * grain)[..., None]
    color = base
    for k, paint in enumerate(((0.72, 0.10, 0.36), (0.06, 0.55, 0.62), (0.80, 0.62, 0.08), (0.88, 0.88, 0.84), (0.05, 0.05, 0.06))):
        shape = blur(noise(n, seed + 10 + k, 5, 1.6), 3)
        band = smooth(np.abs(shape / shape.std() - 0.35 * k + 0.2), 0.20, 0.14) * smooth(np.abs(y - 0.55), 0.40, 0.28)
        color = color + (np.array(paint) - color) * (band * 0.85)[..., None]
    color = color * (1 - 0.35 * dirt)[..., None] * (0.72 + 0.28 * wave)[..., None]
    save(folder, name, color, 0.008 * wave, metres, 0.50 + 0.2 * dirt, 0.6 + 0.4 * wave, 0.35)


def carbon(folder, name="carbon", metres=0.05, n=256):
    """Woven carbon fibre."""
    y, x = np.mgrid[0:n, 0:n] / n
    over = (np.floor(x * 8) + np.floor(y * 8)) % 4 < 2
    thread = np.where(over, np.abs(np.sin(np.pi * x * 8)), np.abs(np.sin(np.pi * y * 8)))
    save(folder, name, (0.10 + 0.10 * thread * np.where(over, 1.0, 0.6))[..., None] * np.ones(3), 0.0002 * thread, metres, 0.38)


DRAWN = {"concrete": concrete, "panels": panels, "tiles": tiles, "pavers": pavers, "shutter": shutter, "carbon": carbon}
