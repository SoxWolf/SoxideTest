"""What stands between the meadows and a village: walls of loose stones,
field gates, a hay rack."""
import numpy as np

from .shapes import turn
from .village import log, mesh


def dry_wall(long=4.0, tall=1.25, thick=0.55, seed=1):
    """Loose stones around the middle of its foot, along X."""
    m, rng = mesh(seed), np.random.default_rng(seed)
    y, row = -0.08, 0
    while y < tall - 0.16:
        high = rng.uniform(0.15, 0.24) * (1.15 - 0.3 * y / tall)
        depth = thick * (1.0 - 0.28 * max(y, 0) / tall)
        for side in (-1, 1):
            x = -long / 2 - rng.uniform(0, 0.15)
            while x < long / 2 - 0.02:
                wide = min(rng.uniform(0.22, 0.52), long / 2 + 0.05 - x)
                size = (wide - 0.012, high * rng.uniform(0.92, 1.03), depth * rng.uniform(0.50, 0.58))
                at = (x + wide / 2, y + high / 2, side * depth * 0.25 + rng.normal(0, 0.008))
                m.box("stone", at, size, turn(rng.normal(0, 2.2), "y") @ turn(rng.normal(0, 1.8), "z"), bevel=0.028, grain=0)
                x += wide
        y += high
        row += 1
    # Flat stones set on edge close it.
    x = -long / 2
    while x < long / 2 - 0.05:
        wide = rng.uniform(0.10, 0.19)
        m.box("dark stone", (x + wide / 2, y + 0.11, rng.normal(0, 0.012)), (wide - 0.01, rng.uniform(0.24, 0.33), thick * 0.72),
              turn(rng.normal(4, 5), "z"), bevel=0.022, grain=2)
        x += wide
    return m


def field_gate(long=1.7, tall=1.15):
    """Five bars and a brace; the hinge is the origin, it closes along +X."""
    m, thick = mesh(151), 0.055
    for x in (0.05, long - 0.05):
        m.box("grey boards", (x, tall / 2 + 0.08, 0), (0.09, tall, thick), bevel=0.008, grain=1)
    for i in range(5):
        y = 0.16 + (tall - 0.12) * (i / 4) ** 0.88
        m.box("grey boards", (long / 2, y, 0.012), (long - 0.02, 0.075, thick * 0.62), bevel=0.007, grain=0)
    m.beam("grey boards", (0.08, 0.16, -0.026), (long - 0.10, tall + 0.02, -0.026), 0.028, 0.075)
    for y in (0.28, tall - 0.08):
        m.box("iron", (0.16, y, 0.036), (0.36, 0.035, 0.012), bevel=0.003, grain=0)
        m.tube("iron", [(-0.02, y - 0.05, 0.03), (-0.02, y + 0.05, 0.03)], 0.016, 8)
    return m


def hay_rack(long=2.6):
    """A trough on legs with a slanted rack full of hay over it."""
    m, rng = mesh(152), np.random.default_rng(8)
    half = long / 2
    for sx in (-1, 1):
        for sz in (-1, 1):
            log(m, (sx * (half - 0.15), 0, sz * 0.42), (sx * (half - 0.15), 1.35, sz * 0.10), 0.04, rng)
        log(m, (sx * (half - 0.15), 0.40, -0.46), (sx * (half - 0.15), 0.40, 0.46), 0.032, rng)
    log(m, (-half, 1.34, 0), (half, 1.34, 0), 0.045, rng)
    for sz in (-1, 1):
        m.box("grey boards", (0, 0.48, sz * 0.40), (long - 0.1, 0.17, 0.03), turn(-sz * 14, "x"), bevel=0.006)
        for i in range(13):
            x = -half + 0.2 + i * (long - 0.4) / 12
            log(m, (x, 0.60, sz * 0.10), (x, 1.18, sz * 0.42), 0.014, rng)
        log(m, (-half + 0.1, 1.18, sz * 0.42), (half - 0.1, 1.18, sz * 0.42), 0.025, rng)
    m.box("grey boards", (0, 0.40, 0), (long - 0.1, 0.03, 0.78), bevel=0.006)
    for _ in range(900):
        x, t = rng.uniform(-half + 0.2, half - 0.2), rng.uniform(0, 1)
        z = rng.uniform(-1, 1) * (0.10 + 0.30 * t)
        at = np.array([x, 0.62 + 0.62 * t, z])
        way = rng.normal(size=3) * (1, 0.5, 0.8)
        way *= rng.uniform(0.07, 0.15) / np.linalg.norm(way)
        m.tube("straw", [at - way, at + way * (1, 0.3, 1), at + way * 1.7 - (0, 0.03, 0)], 0.0035, 3)
    return m
