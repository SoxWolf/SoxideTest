"""The tiles of the ground: earth with grass, bare mud, masonry, planks.

A tile is painted for the cells around it, so that light, grass and edges go on
from one tile to the next. `TileSheet.id_of` paints each kind only once.
"""

import math

import numpy as np
from PIL import Image

from .canvas import Canvas, mix, rgb, smooth
from .noise import noise
from .plants import blades

CELL = 128
FINER = 2
COLUMNS = 16
# The texture repeats after this many cells.
PERIOD = 4
# Heights of the ground at the left and right side of a cell.
FULL, UP, DOWN = (1.0, 1.0), (0.0, 1.0), (1.0, 0.0)
UP_LOW, UP_HIGH = (0.0, 0.5), (0.5, 1.0)


class Cell:
    def __init__(self, material, left=1.0, right=1.0):
        self.material, self.left, self.right = material, left, right

    @property
    def slope(self):
        return (self.left, self.right) != FULL

    def key(self):
        return (self.material, self.left, self.right)


def _distance(x, y, corners):
    """To a convex outline given counter-clockwise; below 0 inside."""
    nearest, inside = np.full(x.shape, 1e9, np.float32), np.ones(x.shape, bool)
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        ex, ey = bx - ax, by - ay
        long = ex * ex + ey * ey
        if long < 1e-9:
            continue
        t = np.clip(((x - ax) * ex + (y - ay) * ey) / long, 0, 1)
        nearest = np.minimum(nearest, np.hypot(x - ax - t * ex, y - ay - t * ey))
        inside &= ex * (y - ay) - ey * (x - ax) >= 0
    return np.where(inside, -nearest, nearest)


def _shapes(cells):
    """Solid and empty outlines of the 3 x 3 cells around a tile."""
    solid, air = [], []
    for (dx, dy), cell in cells.items():
        box = lambda a, b, c, d: [(dx, dy + a), (dx + 1, dy + b), (dx + 1, dy + d), (dx, dy + c)]
        if cell is None:
            air.append(box(0, 0, 1, 1))
        else:
            solid.append(box(0, 0, cell.left, cell.right))
            if cell.slope:
                air.append(box(cell.left, cell.right, 1, 1))
    return solid, air


class _Textures:
    """What repeats over `PERIOD` cells, made once."""

    def __init__(self):
        n = PERIOD * CELL * FINER
        shape = (n, n)
        self.n = n
        self.edge = noise(1, shape, (9, 9), 4)
        self.lump = noise(2, shape, (5, 5), 5)
        self.fine = noise(3, shape, (48, 48), 3, 0.7)
        self.layers = noise(4, shape, (14, 3), 4)
        self.stones, self.stone_edge = self._stones()

    def cut(self, picture, phase):
        px, py = phase
        c = CELL * FINER
        top = self.n - (py + 1) * c
        return picture[top:top + c, px * c:(px + 1) * c]

    def _stones(self):
        """Rounded stones in the earth: brightness, and how much stone."""
        n, random = self.n, np.random.default_rng(5)
        look, cover = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / (CELL * FINER)
        placed = []
        for _ in range(900):
            r = random.uniform(0.05, 0.20) ** 1.0
            x, y = random.uniform(0, PERIOD, 2)
            wrap = lambda d: (d + PERIOD / 2) % PERIOD - PERIOD / 2
            if any(math.hypot(wrap(x - a), wrap(y - b)) < r + q + 0.07 for a, b, q in placed):
                continue
            placed.append((x, y, r))
            if len(placed) > 46:
                break
            dx, dy = (xx - x + PERIOD / 2) % PERIOD - PERIOD / 2, (yy - y + PERIOD / 2) % PERIOD - PERIOD / 2
            a = random.uniform(-0.5, 0.5)
            u, v = dx * math.cos(a) + dy * math.sin(a), (dy * math.cos(a) - dx * math.sin(a)) * 1.45
            round_ = np.hypot(u, v) / r + 0.10 * np.sin(np.arctan2(v, u) * 5 + x * 9)
            mask = smooth(1.0, 0.88, round_)
            lit = np.clip(0.5 - (dy * 0.8 + dx * 0.55) / r * 0.7, 0, 1)
            look = np.where(mask > 0.01, lit, look)
            cover = np.maximum(cover, mask)
        return look, cover


class TileSheet:
    def __init__(self):
        self.textures = _Textures()
        self.pictures, self.ids, self.collisions = [], {}, {}

    # -- one tile for each kind

    def _keep(self, key, paint, collision=None):
        if key not in self.ids:
            self.ids[key] = len(self.pictures)
            self.pictures.append(paint)
            if collision:
                self.collisions[self.ids[key]] = collision
        return self.ids[key]

    def id_of(self, cells, phase):
        """The tile for the cell in the middle of the 3 x 3 `cells`."""
        middle = cells[0, 0]
        key = ("ground", phase, tuple(c and c.key() for _, c in sorted(cells.items())))
        collision = "Solid"
        if middle.slope:
            collision = f"Slope(left: {middle.left}, right: {middle.right})"
        return self._keep(key, lambda: self._paint(cells, phase, middle.material), collision)

    def trim_of(self, cells, phase):
        """The grass that stands over the ground, or None where there is none."""
        rooted = self._roots(cells)
        if not rooted:
            return None
        key = ("trim", phase[0], tuple(sorted(rooted)))
        return self._keep(key, lambda: self._paint_trim(rooted, phase[0]))

    def autotile(self, material):
        """The 16 tiles the editor picks from while painting: one for each sum
        of joined neighbours, up 1, right 2, down 4, left 8."""
        tiles = []
        for joined in range(16):
            up, right, down, left = (bool(joined & bit) for bit in (1, 2, 4, 8))
            there = {(0, 0): True, (0, 1): up, (1, 0): right, (0, -1): down, (-1, 0): left,
                     (1, 1): up and right, (-1, 1): up and left, (1, -1): down and right, (-1, -1): down and left}
            tiles.append(self.id_of({at: Cell(material) if solid else None for at, solid in there.items()}, (0, 0)))
        return tiles

    def plank_of(self, left, right):
        """A one-way plank; `left` and `right` tell whether it goes on there."""
        return self._keep(("plank", left, right), lambda: self._paint_plank(left, right), "OneWay")

    # -- painting

    def _canvas(self):
        return Canvas(1, 1, (0, 0), CELL, FINER)

    def _paint(self, cells, phase, material):
        c = self._canvas()
        x, y = c.grid()
        _, air = _shapes(cells)
        depth = np.full(x.shape, 1.6, np.float32)
        for outline in air:
            depth = np.minimum(depth, _distance(x, y, outline))
        cut = lambda name: self.textures.cut(getattr(self.textures, name), phase)
        slab = smooth(-0.004, 0.008, depth) if air else np.ones_like(depth)
        up = self._facing_up(cells, x, y)
        if material == "stone":
            paint = self._masonry(x, y, phase, depth, cut)
        else:
            paint = self._earth(depth, up, cut)
        c.put(slab, paint)
        return c.image()

    def _facing_up(self, cells, x, y):
        """How deep below open ground a place is; large under a roof."""
        deep = np.full(x.shape, 9.0, np.float32)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                cell, over = cells[dx, dy], cells.get((dx, dy + 1), False)
                if cell is None or cell.material != "earth" or over not in (None,) and not cell.slope:
                    continue
                top = dy + cell.left + (cell.right - cell.left) * np.clip(x - dx, 0, 1)
                beside = np.maximum(np.maximum(dx - x, x - dx - 1), 0)
                below = top - y
                deep = np.minimum(deep, np.where(below > -0.02, np.hypot(np.maximum(below, 0), beside * 1.6), 9.0))
        return deep

    def _earth(self, depth, up, cut):
        lump, fine, edge, layers = cut("lump"), cut("fine"), cut("edge"), cut("layers")
        d = depth + edge * 0.05
        paint = mix(rgb("8a5f3f"), rgb("5a3f36"), smooth(0.02, 0.38, d))
        paint = mix(paint, rgb("332830"), smooth(0.22, 0.65, d))
        paint = mix(paint, rgb("1f1d2a"), smooth(0.5, 0.92, d))
        paint = paint * (1 + (lump * 0.16 + layers * 0.12 + fine * 0.07))[..., None]
        stone = mix(rgb("3a3440"), rgb("a08a78"), cut("stones"))
        stone = mix(stone, rgb("2a2836"), smooth(0.2, 0.92, d) * 0.8)
        paint = mix(paint, stone * (1 + fine * 0.08)[..., None], cut("stone_edge") * smooth(0.10, 0.2, up) * 0.85)
        # Light catches the edge.
        paint = mix(paint, rgb("d09a62"), smooth(0.05, 0.0, d) * 0.55)
        # Turf, with roots hanging out of it.
        thick = 0.16 + edge * 0.06 + fine * 0.05
        paint = mix(paint, rgb("241c22"), smooth(thick + 0.16, thick, up) * 0.55)
        turf = smooth(thick + 0.012, thick - 0.012, up)
        green = mix(rgb("a9bd4f"), rgb("4c7a3c"), smooth(0.0, 0.10, up))
        green = mix(green, rgb("2b5138"), smooth(0.07, 0.2, up))
        return mix(paint, green * (1 + fine * 0.16 + lump * 0.10)[..., None], turf)

    def _masonry(self, x, y, phase, depth, cut):
        lump, fine, edge = cut("lump"), cut("fine"), cut("edge")
        high, long = 0.5, 1.0
        gx, gy = x + phase[0], y + phase[1]
        row = np.floor(gy / high)
        shifted = gx + (row % 2) * 0.5 + 0.09 * np.sin(row * 2.1)
        block = np.floor(shifted / long)
        u, v = shifted / long - block, gy / high - row
        seam = np.minimum(np.minimum(u, 1 - u) * long, np.minimum(v, 1 - v) * high) + edge * 0.012
        pick = np.sin((block % PERIOD) * 12.9 + (row % 8) * 78.2) * 43758.5
        pick = pick - np.floor(pick)
        paint = mix(rgb("7f7276"), rgb("a18c7c"), pick)
        paint = paint * (1 + lump * 0.16 + fine * 0.10)[..., None]
        paint = mix(paint, rgb("e8c79a"), smooth(0.07, 0.025, seam) * smooth(0.55, 0.95, v) * 0.55)
        paint = mix(paint, rgb("3b3440"), smooth(0.08, 0.02, seam) * smooth(0.5, 0.1, v) * 0.6)
        paint = mix(paint, rgb("2c2833"), smooth(0.032, 0.014, seam))
        moss = smooth(0.1, 0.5, lump + 0.35 - v * 0.5) * smooth(0.05, 0.02, seam)
        paint = mix(paint, rgb("5f7a3c"), moss * 0.7)
        paint = mix(paint, rgb("2d2a38"), smooth(0.15, 0.95, depth) * 0.45)
        return mix(paint, rgb("f0cd9a"), smooth(0.03, 0.0, depth) * 0.6)

    def _roots(self, cells):
        """The ground around that grass grows on: place and heights."""
        found = []
        for (dx, dy), cell in cells.items():
            if cell is None or cell.material != "earth":
                continue
            over = cells.get((dx, dy + 1), "out")
            if over is None:
                found.append((dx, dy, cell.left, cell.right))
        return found

    def _paint_trim(self, rooted, column):
        c = self._canvas()
        dark, light, seeds = [], [], []
        for dx, dy, left, right in rooted:
            # The same blades from every tile that sees a part of them.
            random = np.random.default_rng(100 + (column + dx) % PERIOD)
            for i in range(26):
                at = (i + random.uniform(0, 1)) / 26
                root = dy + left + (right - left) * at
                clump = 0.6 + 0.4 * math.sin((column + dx + at) * math.tau / PERIOD * 5)
                tall = (0.05, 0.10 + 0.13 * clump)
                stroke = blades(random, dx + at, root - 0.05, 1, 0.0, tall, 0.12, 0.028)
                (dark if i % 2 else light).extend(stroke)
            for _ in range(2):
                at, tall = random.uniform(0, 1), random.uniform(0.2, 0.3)
                root = dy + left + (right - left) * at
                seeds += blades(random, dx + at, root - 0.05, 1, 0.0, (tall, tall), 0.25, 0.016)
        x, y = c.grid()
        c.put(c.lines(seeds), rgb("d9c06c"), 0.9)
        c.put(c.lines(dark), rgb("3f6e3a"))
        c.put(c.lines(light), rgb("93b04a"))
        return c.image()

    def _paint_plank(self, left, right):
        c = self._canvas()
        x, _ = c.grid()
        n = c.alpha.shape
        grain = noise(8, n, (40, 2), 4)
        a, b = (0.0 if left else 0.04), (1.0 if right else 0.96)
        board = c.box(a - (0.3 if left else 0), 0.80, b - a + (0.3 if left else 0) + (0.3 if right else 0), 0.20, 0.03)
        c.solid(board, rgb("a9794a"), 0.05, texture=grain * 0.22)
        if not left or not right:
            end = 0.10 if not left else 0.90
            c.solid(c.box(end - 0.045, 0.79, 0.09, 0.22, 0.02), rgb("5c5a63"), 0.03)
        for at in (0.0, 0.5, 1.0):
            c.tint(c.line([(at, 0.8), (at, 1.0)], 0.012), rgb("3a2620"), 0.8)
        for at in (0.12, 0.38, 0.62, 0.88):
            c.solid(c.ellipse(at, 0.91, 0.016), rgb("4a4650"), 0.01)
        return c.image()

    # -- the result

    def image(self):
        rows = -(-len(self.pictures) // COLUMNS)
        sheet = Image.new("RGBA", (COLUMNS * CELL, rows * CELL))
        for i, paint in enumerate(self.pictures):
            sheet.paste(paint(), (i % COLUMNS * CELL, i // COLUMNS * CELL))
        return sheet
