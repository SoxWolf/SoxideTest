"""Noise that repeats, for textures without a seam."""

import numpy as np
from PIL import Image


def _layer(random, cells, shape):
    """Smooth noise of `cells` (down, across) over the whole of `shape`."""
    down, across = max(1, cells[0]), max(1, cells[1])
    grid = random.random((down, across)).astype(np.float32)
    pad = 3
    grid = np.pad(grid, pad, mode="wrap")
    h, w = shape
    sy, sx = h / down, w / across
    big = Image.fromarray(grid).resize(
        (max(1, round(grid.shape[1] * sx)), max(1, round(grid.shape[0] * sy))), Image.BICUBIC)
    big = np.asarray(big)
    top, left = round(pad * sy), round(pad * sx)
    return big[top:top + h, left:left + w]


def noise(seed, shape, cells, octaves=4, rough=0.5):
    """From -1 to 1, `cells` (down, across) lumps in the coarsest layer."""
    random = np.random.default_rng(seed)
    total, size, whole = np.zeros(shape, np.float32), 1.0, 0.0
    for i in range(octaves):
        layer = _layer(random, (cells[0] << i, cells[1] << i), shape)
        total += (layer * 2 - 1) * size
        whole += size
        size *= rough
    return total / whole * 1.6
