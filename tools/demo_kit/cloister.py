"""A cloister in ruins: a row of arches with a vaulted walk behind it, the end
of which has fallen in.

The arches run along X with their middle at z = 0 and are seen from +Z. What
sticks out of the walls is part of `walls`, which animals climb; `dressing`
stands out no further than a finger.
"""
import numpy as np

from .aqueduct import pierced
from .castle import arch, blocks
from .shapes import UP, turn, unit
from .village import mesh

BAY, BAYS, WHOLE = 3.4, 5, 4  # metres from pier to pier; how many, and how many still have their vault
LEFT, RIGHT = -8.5, 8.5
THICK, DEEP = 0.6, 3.6  # a wall, and the walk between the two
R, SPRING, DECK = DEEP / 2, 3.0, 5.4  # the vault, and the terrace over it
ARCH_R, ARCH_SPRING = 1.2, 1.8
BACK = -DEEP - THICK  # the middle of the back wall
MIDDLE = BACK / 2
END = LEFT + BAY * WHOLE
LOW = 3.75  # what is left of the front wall where the vault is gone
WINDOWS = (1, 3)


def vault(points=25):
    """The curve of the vault from the front to the back, y and z, and which
    way it looks."""
    a = np.linspace(0, np.pi, points)
    return SPRING + R * np.sin(a), MIDDLE + R * np.cos(a), np.column_stack([0 * a, -np.sin(a), -np.cos(a)])


def walls():
    m = mesh(131)
    for i in range(BAYS):
        x = LEFT + i * BAY
        pierced(m, x, x + BAY, 0.0, ARCH_SPRING, ARCH_R, DECK if i < WHOLE else LOW, THICK, 20)
    back = mesh(132)
    for i in range(BAYS):
        x, top = LEFT + i * BAY, DECK if i < WHOLE else 2.3
        if i not in WINDOWS:
            for s in (-1, 1):
                z = s * THICK / 2
                back.polygon("masonry", [(x, 0, z), (x + BAY, 0, z), (x + BAY, top, z), (x, top, z)][::s], (0, 0, s))
            continue
        sill, middle, w = 1.25, x + BAY / 2, 0.45
        pierced(back, x, x + BAY, sill, 2.05, w, top, THICK, 12)
        for s in (-1, 1):
            z = s * THICK / 2
            back.polygon("masonry", [(x, 0, z), (x + BAY, 0, z), (x + BAY, sill, z), (x, sill, z)][::s], (0, 0, s))
        back.polygon("masonry", [(middle - w, sill, 0.3), (middle + w, sill, 0.3), (middle + w, sill, -0.3), (middle - w, sill, -0.3)], UP)
    m.put(back, (0, 0, BACK))
    y, z, out = vault()
    long = np.linspace(0, np.pi * R, len(y))
    xs = np.linspace(LEFT, END, WHOLE + 1)
    m.grid("masonry", [np.column_stack([np.full(len(y), x), y, z]) for x in xs], [np.column_stack([long, np.full(len(y), x)]) for x in xs],
           normals=np.tile(out, (len(xs), 1, 1)))
    # The terrace, with a ledge all along, and the far end.
    front, rear = THICK / 2, BACK - THICK / 2
    m.polygon("cobbles", [(LEFT - THICK, DECK, front), (END, DECK, front), (END, DECK, rear), (LEFT - THICK, DECK, rear)], UP)
    for at in (front + 0.07, rear - 0.07):
        m.box("stone", ((LEFT - THICK + END) / 2, DECK - 0.14, at), (END - LEFT + THICK, 0.30, 0.34), bevel=0.03, grain=0)
    x = LEFT - THICK
    m.polygon("masonry", [(x, 0, rear), (x, 0, front), (x, DECK, front), (x, DECK, rear)], (-1, 0, 0))
    for at, s in ((front, 1), (rear, -1)):
        m.polygon("masonry", [(x, 0, at), (LEFT, 0, at), (LEFT, DECK, at), (x, DECK, at)][::s], (0, 0, s))
    m.polygon("masonry", [(LEFT, 0, -THICK / 2), (LEFT, 0, BACK + THICK / 2), *[(LEFT, a, b) for a, b in zip(y[::-1], z[::-1])]], (1, 0, 0))
    # Where it broke off.
    rows = [[(END, DECK, b) for b in z], [(END, a, b) for a, b in zip(y, z)]]
    m.grid("masonry", rows, [[(b, -a) for _, a, b in row] for row in rows], flip=True, normals=np.tile([1.0, 0, 0], (2, len(y), 1)))
    for low, a, b in ((LOW, front, -THICK / 2), (2.3, BACK + THICK / 2, rear)):
        m.polygon("masonry", [(END, low, a), (END, low, b), (END, DECK, b), (END, DECK, a)], (1, 0, 0))
        m.polygon("masonry", [(END, low, a), (RIGHT, low, a), (RIGHT, low, b), (END, low, b)], UP)
        m.polygon("masonry", [(RIGHT, 0, a), (RIGHT, 0, b), (RIGHT, low, b), (RIGHT, low, a)], (1, 0, 0))
    return m


def rubble():
    """Broken courses on top of the low walls, and what lies below them."""
    m, rng = mesh(133), np.random.default_rng(8)
    for z, foot, tall in ((0.0, LOW, 1.5), (BACK, 2.3, 2.6)):
        for k in range(6):
            reach = (RIGHT - END) * (1 - k / 6) * rng.uniform(0.8, 1.05)
            if 0.32 * k > tall:
                break
            n = max(1, int(reach / 0.7))
            for i in range(n):
                size = (reach / n - 0.01, 0.31, THICK - rng.uniform(0, 0.03))
                blocks(m, (END + (i + 0.5) * reach / n, foot + 0.16 + 0.32 * k, z + rng.uniform(-0.01, 0.01)), size, turn(rng.uniform(-1.5, 1.5)))
    for i in range(34):
        x, z = rng.normal(6.9, 1.2), rng.uniform(-3.5, 1.9)
        if abs(z) < 0.6 or x < 4.6:
            continue
        size = rng.uniform((0.35, 0.22, 0.3), (0.85, 0.34, 0.55))
        tilt = turn(rng.uniform(0, 180)) @ turn(rng.uniform(-14, 14), "x")
        blocks(m, (x, size[1] * 0.42, z), size, tilt)
        if i % 4 == 0:
            blocks(m, (x + 0.1, size[1] * 0.42 + 0.27, z), size * (0.6, 0.9, 0.7), turn(rng.uniform(0, 180)) @ turn(12, "z"))
    return m


def dressing():
    m, rng = mesh(134), np.random.default_rng(3)
    deep = 0.24
    for i in range(BAYS):
        for s in (-1, 1):
            arch(m, LEFT + (i + 0.5) * BAY, 0.0, s * (THICK / 2 + 0.018 - deep / 2), 2 * ARCH_R, ARCH_SPRING + ARCH_R, deep, 0.30)
    band = mesh(135)
    arch(band, 0, 0.0, 0, 2 * R - 0.05, SPRING + R, 0.42, 0.30)
    for i in range(WHOLE + 1):
        x = LEFT + i * BAY + (0.23 if i == 0 else -0.22 if i == WHOLE else 0)
        m.put(band, (x, 0, MIDDLE), turn(90))
    # Worn slabs on the floor.
    z = -THICK / 2 - DEEP
    while z < -THICK / 2 - 0.05:
        wide, x = min(rng.uniform(0.55, 0.8), -THICK / 2 - z), LEFT
        while x < RIGHT - 0.1:
            long = min(rng.uniform(0.6, 1.2), RIGHT - x)
            m.box("stone", (x + long / 2, -0.035 + rng.uniform(0, 0.008), z + wide / 2), (long - 0.012, 0.10, wide - 0.012), bevel=0.012, grain=0)
            x += long
        z += wide
    return m


def beam(long=4.35):
    """A squared oak with iron bands that swings about its end at the origin."""
    m = mesh(136)
    m.box("timber", (long / 2, 0, 0), (long, 0.26, 0.34), bevel=0.03, grain=0)
    for x in (0.35, long * 0.5, long - 0.35):
        m.box("iron", (x, 0, 0), (0.09, 0.275, 0.355), bevel=0.01)
    return m


def ivy(spots, seed=1):
    """Leaves that hang on walls: `spots` are (where it is rooted, up along the
    wall, across it, out of it, how high, how wide)."""
    m, rng = mesh(137), np.random.default_rng(seed)
    for root, up, across, out, high, wide in spots:
        root, up, across, out = (np.asarray(v, float) for v in (root, up, across, out))
        for _ in range(int(9 * high)):
            at, way, height = rng.uniform(-0.3, 0.3) * wide, rng.uniform(-0.5, 0.5), 0.0
            top = high * rng.uniform(0.35, 1.0)
            while height < top:
                height += 0.045
                way = np.clip(way + rng.normal(0, 0.18), -0.9, 0.9)
                at += way * 0.05 * (0.5 + wide)
                if abs(at) > wide or rng.random() < 0.25:
                    continue
                size = rng.uniform(0.045, 0.085) * (1.1 - 0.5 * height / high)
                p = root + up * (height + rng.normal(0, 0.03)) + across * (at + rng.normal(0, 0.05)) + out * rng.uniform(0.01, 0.05)
                n = unit(out + 0.55 * rng.normal(size=3))
                side = unit(np.cross(-up + 0.5 * rng.normal(size=3), n))
                down = np.cross(n, side)
                shape = [(0, -0.55), (0.55, -0.35), (0.8, 0.15), (0.3, 0.35), (0, 1.0), (-0.3, 0.35), (-0.8, 0.15), (-0.55, -0.35)]
                m.polygon("leaves" if rng.random() < 0.7 else "ivy light", [p + size * (a * side + b * down) for a, b in shape], n)
    return m
