"""Trees, bushes and grass."""

import math

import numpy as np

from .canvas import blurred, mix, rgb, smooth
from .noise import noise


def conifer(canvas, random, x, y, height, color, light, dark="20343c"):
    """A spruce: drooping boughs from below to above, each over the last."""
    canvas.put(canvas.line([(x, y), (x, y + height * 0.9)], height * 0.035, height * 0.008), color * 0.55)
    tiers = max(7, int(5 + height * 3))
    for i in range(tiers):
        t = i / tiers
        up = y + height * (0.13 + 0.87 * t)
        reach = height * 0.21 * (1 - t) ** 0.8 + height * 0.012
        drop = height * 1.55 / tiers
        rim = []
        for side in (-1, 1):
            tips = []
            r = reach * random.uniform(0.82, 1.15)
            for k in range(5):
                q = 1 - k / 5
                tips.append((x + side * r * q, up - drop * (0.55 + 0.35 * q + random.uniform(-0.12, 0.12))))
                tips.append((x + side * r * (q - 0.09), up - drop * (0.40 + 0.10 * q)))
            rim.append(tips)
        shape = [(x, up + height * 0.05), *rim[0], *reversed(rim[1])]
        mask = canvas.polygon(shape)
        shade = random.uniform(0.9, 1.08)
        _, gy = canvas.grid()
        within = smooth(up - drop, up + height * 0.03, gy)
        canvas.put(mask, mix(mix(color, rgb(dark), 0.55), color * shade, within))
        gx, _ = canvas.grid()
        lit = np.clip((x - gx) / max(reach, 1e-3) * 0.7 + 0.35, 0, 1) * within
        canvas.tint(mask, rgb(light), lit * 0.42)


def fir(canvas, random, x, y, height, wide, color, light, dark):
    """A spruce close by: boughs with needles hanging from them."""
    canvas.solid(canvas.line([(x, y - 0.1), (x, y + height * 0.96)], height * 0.045, 0.02), rgb("5b4034"), 0.05)
    canvas.put(canvas.line([(x, y + height * 0.97), (x, y + height * 1.005)], 0.05, 0.01), rgb(dark))
    tiers = 34
    for i in range(tiers):
        t = i / tiers
        up = y + height * (0.13 + 0.86 * t)
        reach = wide * (1 - t) ** 0.95 * random.uniform(0.82, 1.1) + 0.05
        shade, middle, sunny = [], [], []
        for k in range(11):
            side = (k - 5) / 5 + random.uniform(-0.1, 0.1)
            long = reach * math.copysign(abs(side) ** 0.6 * random.uniform(0.7, 1.12), side)
            droop = reach * random.uniform(0.18, 0.48) + 0.04
            at = lambda q: (x + long * q, up - droop * q ** 1.3 + 0.05 * reach * math.sin(q * math.pi))
            shade.append(([at(q / 5) for q in range(6)], 0.05, 0.012))
            for _ in range(int(14 + abs(long) * 60)):
                q = random.uniform(0.0, 1.0)
                bx, by = at(q)
                n = random.uniform(0.10, 0.28) * (0.45 + 0.55 * reach / wide)
                out = math.copysign(n * random.uniform(0.2, 0.7), side)
                strand = ([(bx, by + 0.02), (bx + out * 0.6, by - n * 0.5), (bx + out, by - n)], 0.034, 0.004)
                luck = random.uniform(0, 1)
                # The sun stands to the left and lies on the tips.
                (sunny if luck < 0.16 + 0.20 * q - 0.16 * side else middle if luck < 0.6 else shade).append(strand)
        canvas.put(canvas.lines(shade), mix(rgb(dark), color, random.uniform(0.0, 0.25)))
        canvas.put(canvas.lines(middle), mix(rgb(dark), color, random.uniform(0.5, 0.95)))
        canvas.put(canvas.lines(sunny), mix(color, rgb(light), random.uniform(0.10, 0.40)))


def forest(canvas, random, ground, step, height, color, light, clump=0.45):
    """Spruces along `ground(x)`, taller in some places; repeats across the
    canvas."""
    x0, width = canvas.origin[0], canvas.size[0] * canvas.finer / canvas.scale
    trees = []
    x = 0.0
    while x < width - step * 0.4:
        group = 0.5 + 0.5 * math.sin(x / width * math.tau * 3 + 1.0) * math.sin(x / width * math.tau * 7)
        tall = height[0] + (height[1] - height[0]) * ((1 - clump) * random.uniform(0, 1) + clump * group)
        trees.append((x0 + x, tall, random.uniform(0.86, 1.06)))
        x += random.uniform(0.5, 1.5) * step
    random.shuffle(trees)
    for x, tall, shade in trees:
        for shift in (-width, 0.0, width):
            at = x + shift
            part = canvas.window(at - tall * 0.27, ground(x) - 0.3, tall * 0.54, tall + 0.5)
            if part is not None:
                # The same tree on both ends of the picture.
                conifer(part, np.random.default_rng(int(x * 1000)), at, ground(x) - 0.12, tall, color * shade, light)


def leaves(canvas, random, crowns, color, light="ffe08a", dark="182a38", size=0.11, count=420):
    """A crown of leaves: dark mass first, then lit tufts from below to above.
    `crowns` are `(x, y, radius)`."""
    tufts = []
    for cx, cy, r in crowns:
        for _ in range(int(count * r * r)):
            a, q = random.uniform(0, math.tau), math.sqrt(random.uniform(0, 1))
            tufts.append((cx + math.cos(a) * r * q, cy + math.sin(a) * r * q * 0.9, cx, cy, r))
    base = canvas.mask(lambda d: None)
    for cx, cy, r in crowns:
        base = np.maximum(base, canvas.ellipse(cx, cy, r * 0.93, r * 0.85))
    x, y = canvas.grid()
    ragged = blurred(base, 0.10 * canvas.scale) + 0.33 * noise(int(random.integers(1 << 30)), base.shape,
                                                               (int(base.shape[0] / canvas.scale * 3), int(base.shape[1] / canvas.scale * 3)))
    base = smooth(0.42, 0.5, ragged) * smooth(0.0, 0.2, blurred(base, 0.10 * canvas.scale))
    canvas.put(base, mix(color, rgb(dark), 0.62))
    top, low = max(c[1] + c[2] for c in crowns), min(c[1] - c[2] for c in crowns)
    left, right = min(c[0] - c[2] for c in crowns), max(c[0] + c[2] for c in crowns)
    # From the shade to the light in a few passes, each a layer of leaves.
    passes = 6
    order = []
    for tx, ty, cx, cy, r in tufts:
        glow = 0.5 + 0.34 * ((ty - cy) / r) - 0.26 * ((tx - cx) / r) + 0.16 * ((ty - low) / (top - low) - 0.5) \
            - 0.10 * ((tx - left) / (right - left) - 0.5)
        order.append((np.clip(glow + random.uniform(-0.14, 0.14), 0, 1), tx, ty))
    order.sort()
    for i in range(passes):
        chunk = order[len(order) * i // passes: len(order) * (i + 1) // passes]
        strokes = []
        for glow, tx, ty in chunk:
            for _ in range(5):
                a = random.uniform(-0.9, 0.9) - math.pi / 2 + (tx - (left + right) / 2) * 0.12
                sx, sy = tx + random.uniform(-1, 1) * size, ty + random.uniform(-1, 1) * size
                n = size * random.uniform(0.6, 1.1)
                strokes.append(((sx, sy), (sx + math.cos(a) * n, sy + math.sin(a) * n * 0.7), n * 0.55))
        t = i / (passes - 1)
        tone = mix(rgb(dark), color, 0.30 + 0.75 * min(t * 1.3, 1)) if t < 0.75 else mix(color, rgb(light), (t - 0.7) * 1.7)

        def draw(d, strokes=strokes):
            for a, b, wide in strokes:
                (ax, ay), (bx, by) = canvas.pixels([a, b])
                nx, ny = (ay - by) * 0.28, (bx - ax) * 0.28
                mx, my = (ax + bx) / 2, (ay + by) / 2
                d.polygon([(ax, ay), (mx + nx, my + ny), (bx, by), (mx - nx, my - ny)], 255)
        canvas.put(canvas.mask(draw), tone, 0.95)


def blades(random, x, y, count, wide, tall, lean=0.0, thick=0.035):
    """Strokes for a tuft of grass."""
    out = []
    for _ in range(count):
        at = x + random.uniform(-wide, wide)
        high = random.uniform(*tall)
        bend = (lean + random.uniform(-0.5, 0.5)) * high
        out.append(([(at, y - 0.03), (at + bend * 0.25, y + high * 0.55), (at + bend, y + high)],
                    thick * random.uniform(0.7, 1.2), 0.004))
    return out
