"""What grows on a dry plain: umbrella acacias and yellow grass."""
import importlib.util
from pathlib import Path

import numpy as np

from .shapes import UP, unit

# The plants of the meadow and how they are written live there.
_FILE = Path(__file__).resolve().parent.parent.parent / "foliage-demo" / "tools" / "make_meadow.py"
_SPEC = importlib.util.spec_from_file_location("make_meadow", _FILE)
meadow = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(meadow)


def dry_grass(contents):
    meadow.CONTENTS = contents
    meadow.grass("dry_grass", 26, (0.35, 0.75), 0.30, (112, 88, 40), (226, 190, 112), 5)


def acacia(contents, seed=17):
    """A bare, forked trunk that carries a flat roof of leaves."""
    rng = np.random.default_rng(seed)
    m = meadow.Mesh([((1, 1, 1), 0.95, meadow.bark((116, 100, 84), 7), False),
                     ((1, 1, 1), 0.70, meadow.twig(9, (104, 112, 50), 15, 0.026), True)])
    roof, wide = 6.4, 5.2
    ends = []

    def limb(at, to, thick, depth):
        way, long = unit(to - at), np.linalg.norm(to - at)
        bow = unit(np.cross(way, rng.uniform(-1, 1, 3))) * long * 0.07
        path = [(at + (to - at) * s + bow * np.sin(np.pi * s) + UP * 0.10 * long * s * (1 - s), thick * (1 - 0.55 * s)) for s in np.linspace(0, 1, 6)]
        m.tube(0, path, 9 if depth == 0 else 5)
        if depth == 2:
            ends.append(to)
            return
        for k in range(3 if depth else 4):
            a = rng.uniform(0, 2 * np.pi) if depth else k * np.pi / 2 + rng.uniform(-0.4, 0.4)
            flat = to * (1, 0, 1) + np.array([np.cos(a), 0, np.sin(a)]) * rng.uniform(1.0, 1.7)
            flat = flat * min(1.0, wide * 0.93 / max(np.linalg.norm(flat), 1e-6))
            limb(to, flat + UP * (roof - 0.25 - 0.045 * (flat @ flat) / 2.2 + rng.uniform(-0.25, 0.1)), thick * 0.42, depth + 1 if depth else 1)

    m.tube(0, [(UP * -0.2, 0.36), (UP * 0.25, 0.25), (np.array([0.05, 1.1, 0.02]), 0.20)], 10)
    for k in range(3):
        a = k * 2.1 + 0.4
        limb(np.array([0.05, 1.05, 0.02]), np.array([np.cos(a) * 1.7, 4.1 + rng.uniform(-0.3, 0.3), np.sin(a) * 1.7]), 0.15, 0)
    middle = UP * (roof - 2.0)
    for _ in range(520):
        a, r = rng.uniform(0, 2 * np.pi), wide * np.sqrt(rng.random())
        r *= 0.86 + 0.14 * np.sin(3 * a + 1) * np.sin(5 * a)
        at = np.array([np.cos(a) * r, roof + 0.55 * (1 - (r / wide) ** 2) - rng.uniform(0, 0.42), np.sin(a) * r])
        grow = unit([np.cos(a) * 0.8 + rng.uniform(-1, 1), rng.uniform(-0.12, 0.35), np.sin(a) * 0.8 + rng.uniform(-1, 1)])
        m.card(1, at, grow, rng.uniform(-0.9, 0.9) + np.pi / 2 * (rng.random() < 0.3), rng.uniform(0.6, 0.95), at - middle)
    for at in ends:
        for _ in range(3):
            grow = unit(rng.uniform(-1, 1, 3) * (1, 0.3, 1) + UP * 0.2)
            m.card(1, at, grow, rng.uniform(0, 6.3), 0.7, at - middle)
    meadow.CONTENTS = contents
    m.write("acacia")
