"""An old aqueduct that stands in a lake: tall arches below, a row of small
ones above that has partly fallen, and gates that close the tall ones."""
import numpy as np

from .castle import arch, blocks, coping
from .shapes import turn
from .village import mesh

WIDE, PIER, THICK = 6.0, 2.4, 3.0  # metres: an arch, what stands between two, how deep both are
BAY = WIDE + PIER
FOOT, CROWN, DECK = -7.5, 8.2, 11.0
SMALL, RISE = 1.9, 4.6  # an arch of the upper row, and how tall that row is


def pierced(m, left, right, foot, spring, r, top, thick, steps=28):
    """Masonry from `left` to `right` with one round-headed opening of radius
    `r` in its middle, open at the foot."""
    x = (left + right) / 2
    a = np.linspace(np.pi, 0, steps + 1)
    head = np.column_stack([x + r * np.cos(a), spring + r * np.sin(a)])
    edge = np.vstack([[x - r, foot], head, [x + r, foot]])
    for s in (-1, 1):
        z = s * thick / 2
        over = [[(px, top, z) for px, _ in head], [(px, py, z) for px, py in head]]
        uv = [[(px, -y) for px, y, _ in row] for row in over]
        m.grid("masonry", over, uv, flip=s > 0, normals=np.tile([0, 0, s], (2, len(head), 1)))
        for x0, x1 in ((left, x - r), (x + r, right)):
            corners = [(x0, foot, z), (x1, foot, z), (x1, top, z), (x0, top, z)]
            m.polygon("masonry", corners[::s], (0, 0, s))
    # The inside of the opening looks at its middle.
    long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))])
    inwards = np.vstack([[1, 0], np.column_stack([-np.cos(a), -np.sin(a)]), [-1, 0]])
    rows = [[(px, py, s * thick / 2) for px, py in edge] for s in (1, -1)]
    uv = [[(s * thick / 2, d) for d in long] for s in (1, -1)]
    normals = [[(nx, ny, 0) for nx, ny in inwards]] * 2
    m.grid("masonry", rows, uv, flip=True, normals=normals)


def slab(m, left, right, y, thick, tall=0.35):
    """A course of long stones that juts out of both faces."""
    n = max(1, round((right - left) / 1.2))
    for i in range(n):
        at = (left + (i + 0.5) * (right - left) / n, y + tall / 2, 0)
        m.box("stone", at, ((right - left) / n - 0.012, tall, thick + 0.36), bevel=0.03, grain=0)


def walls(bays=5, upper=3):
    """What one flies into: few faces, also used to collide with. The arches
    count from the left; above the first `upper` ones the small row stands."""
    m, left = mesh(121), -bays * BAY / 2
    for i in range(bays):
        x = left + i * BAY
        pierced(m, x, x + BAY, FOOT, CROWN - WIDE / 2, WIDE / 2, DECK, THICK)
    end = left + bays * BAY
    m.polygon("masonry", [(left, DECK, THICK / 2), (end, DECK, THICK / 2), (end, DECK, -THICK / 2), (left, DECK, -THICK / 2)], (0, 1, 0))
    for x, s in ((left, -1), (end, 1)):
        face = [(x, FOOT, -THICK / 2), (x, FOOT, THICK / 2), (x, DECK, THICK / 2), (x, DECK, -THICK / 2)]
        m.polygon("masonry", face[::-s], (s, 0, 0))
    step, thin = BAY / 3, THICK * 0.55
    for i in range(upper * 3):
        x = left + i * step
        pierced(m, x, x + step, DECK, DECK + RISE - 0.8 - SMALL / 2, SMALL / 2, DECK + RISE, thin, 14)
    end = left + upper * BAY
    top = DECK + RISE
    m.polygon("masonry", [(left, top, thin / 2), (end, top, thin / 2), (end, top, -thin / 2), (left, top, -thin / 2)], (0, 1, 0))
    m.polygon("masonry", [(end, DECK, thin / 2), (end, DECK, -thin / 2), (end, top, -thin / 2), (end, top, thin / 2)], (1, 0, 0))
    return m


def dressing(bays=5, upper=3):
    """Dressed stones around the arches, ledges, and what is left of the part
    of the upper row that fell."""
    m, left, rng = mesh(122), -bays * BAY / 2, np.random.default_rng(6)
    for i in range(bays):
        x = left + (i + 0.5) * BAY
        for s in (-1, 1):
            arch(m, x, -1.0, s * (THICK / 2 + 0.02), WIDE, CROWN + 1.0, 0.22, 0.42)
    spring = CROWN - WIDE / 2
    for i in range(bays + 1):
        x = left + i * BAY
        half = PIER / 2 if 0 < i < bays else PIER / 4
        middle = x + (0 if 0 < i < bays else half if i == 0 else -half)
        for z in (-1, 1):
            blocks(m, (middle, spring - 0.1, z * (THICK / 2 + 0.1)), (half * 2 - 0.9, 0.34, 0.34))
            # Buttresses that part the water, with a slope on top.
            blocks(m, (middle, -2.6, z * (THICK / 2 + 0.45)), (half * 2 - 0.5, 8.0, 1.0))
            coping(m, (middle, 1.52, z * (THICK / 2 + 0.38)), (half * 2 - 0.4, 0.16, 1.15), turn(z * 24, "x"))
    slab(m, left, left + bays * BAY, DECK - 0.1, THICK)
    thin, step = THICK * 0.55, BAY / 3
    slab(m, left, left + upper * BAY - 0.2, DECK + RISE - 0.05, thin, 0.28)
    for i in range(upper * 3):
        for s in (-1, 1):
            arch(m, left + (i + 0.5) * step, DECK + 0.25, s * (thin / 2 + 0.01), SMALL, RISE - 1.05, 0.14, 0.24)
    # Stumps of piers, lower and lower, and loose stones.
    for i in range(upper * 3, bays * 3):
        tall = max(0.25, 2.6 * (1 - (i - upper * 3) / 5) + rng.uniform(-0.4, 0.4))
        for k in range(int(tall / 0.42) + 1):
            size = (0.9 * rng.uniform(0.75, 1), 0.40, thin * rng.uniform(0.7, 1))
            blocks(m, (left + i * step + rng.uniform(-0.06, 0.06), DECK + 0.45 + 0.42 * k, 0), size, turn(rng.uniform(-4, 4)))
        for _ in range(2):
            at = (left + (i + rng.uniform(0.2, 0.8)) * step, DECK + 0.42, rng.uniform(-1, 1))
            blocks(m, at, rng.uniform((0.35, 0.3, 0.3), (0.8, 0.36, 0.6)), turn(rng.uniform(0, 180)))
    return m


def gate(wide=WIDE - 0.3, tall=CROWN + 6.2):
    """A grate of iron bars that fills an arch; the middle of its foot is at
    the origin."""
    m, r = mesh(123), wide / 2
    top = lambda x: tall - r + np.sqrt(max(r * r - x * x, 0.0))
    count = 11
    for i in range(count):
        x = -r + 0.12 + i * (wide - 0.24) / (count - 1)
        m.box("iron", (x, top(x) / 2, 0), (0.11, top(x), 0.11), bevel=0.02)
    y = 0.6
    while y < tall - 0.5:
        half = r if y < tall - r else np.sqrt(max(r * r - (y - tall + r) ** 2, 0.0))
        m.box("iron", (0, y, 0.0), (2 * half, 0.13, 0.05), bevel=0.012)
        y += 0.95
    a = np.linspace(0, np.pi, 25)
    m.tube("iron", [(r * np.cos(t), tall - r + r * np.sin(t), 0) for t in a], 0.085, 10)
    return m
