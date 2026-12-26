"""An old workshop turned into a flat: brick walls, steel windows, beams."""
import numpy as np

from .shapes import UP, Mesh, unit

SIZES = {"white brick": 2.0, "red brick": 1.0, "parquet": 2.0, "plaster": 2.5, "beam wood": 1.2, "render": 2.5}
THICK = 0.34


def mesh(seed=1):
    return Mesh(SIZES, seed)


def steel_window(wide, tall, columns=3, rows=4, bar=0.026):
    """Fills an opening whose lower left corner is the origin, seen from +Z."""
    m = mesh()
    for x in (0.022, wide - 0.022):
        m.box("steel", (x, tall / 2, 0), (0.044, tall, 0.05), bevel=0.004)
    for y in (0.022, tall - 0.022):
        m.box("steel", (wide / 2, y, 0), (wide, 0.044, 0.05), bevel=0.004)
    for i in range(1, columns):
        m.box("steel", (wide * i / columns, tall / 2, 0), (bar, tall, 0.036), bevel=0.004)
    for i in range(1, rows):
        m.box("steel", (wide / 2, tall * i / rows, 0), (wide, bar, 0.036), bevel=0.004)
    m.box("steel", (wide * 0.5 + 0.03, tall * 0.42, 0.03), (0.014, 0.11, 0.018), bevel=0.004)
    return m


def room(low, high, tall, windows):
    """Four walls, floor and ceiling around the box `low`..`high` on the
    ground. `windows`: `(start, sill, wide, tall)` in the left wall, `start`
    counted from the front (high Z) end."""
    (x0, z0), (x1, z1) = low, high
    m = mesh(3)
    long, wide = z1 - z0, x1 - x0
    out = THICK
    # Left wall with the windows: a skin inside, one outside.
    m.wall("white brick", (x0, 0, z1), (0, 0, -1), long, tall, windows, out, "plaster")
    m.wall("render", (x0 - out, -0.3, z0 - out), (0, 0, 1), long + 2 * out, tall + 0.6, [(long - s - w + out, y + 0.3, w, t) for s, y, w, t in windows], 0.0)
    m.wall("red brick", (x0, 0, z0), (1, 0, 0), wide, tall)
    m.wall("plaster", (x1, 0, z0), (0, 0, 1), long, tall)
    m.wall("plaster", (x1, 0, z1), (-1, 0, 0), wide, tall)
    m.wall("render", (x1 + out, -0.3, z0 - out), (-1, 0, 0), wide + 2 * out, tall + 0.6)
    m.wall("render", (x0 - out, -0.3, z1 + out), (1, 0, 0), wide + 2 * out, tall + 0.6)
    m.wall("render", (x1 + out, -0.3, z1 + out), (0, 0, -1), long + 2 * out, tall + 0.6)
    square = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    m.polygon("parquet", [(x, 0, z) for x, z in square], UP)
    m.polygon("plaster", [(x, tall, z) for x, z in square[::-1]], -UP)
    m.box("render", ((x0 + x1) / 2, tall + 0.2, (z0 + z1) / 2), (wide + 2 * out, 0.3, long + 2 * out))
    # Skirting, beams across, a steel girder along.
    for a, b in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        a, b = np.array([a[0], 0.06, a[1]]), np.array([b[0], 0.06, b[1]])
        inner = np.cross(unit(b - a), UP)
        m.beam("skirting", a + inner * 0.015, b + inner * 0.015, 0.03, 0.12, bevel=0.005)
    for x in np.arange(x0 + 1.0, x1 - 0.4, 1.6):
        m.box("beam wood", (x, tall - 0.11, (z0 + z1) / 2), (0.16, 0.22, long), bevel=0.012)
    for start, y, w, t in windows:
        m.box("sill", (x0 - out / 2 + 0.05, y - 0.02, z1 - start - w / 2), (out + 0.10, 0.045, w + 0.12), bevel=0.008)
    return m
