"""A canvas to paint on, in world units with y up, like the scene.

Shapes are masks. `solid` gives a mask a color, a volume lit from the upper
left, and a texture; that one light is what makes the pictures belong together.
"""

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

LIGHT = (-0.55, 0.83)


def rgb(text):
    """`"7fa33a"` as three numbers from 0 to 1."""
    return np.array([int(text[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def mix(a, b, t):
    if isinstance(t, np.ndarray) and t.ndim == 2:
        t = t[..., None]
    return a + (b - a) * t


def smooth(low, high, x):
    t = np.clip((x - low) / (high - low), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def blurred(mask, radius):
    """A mask from 0 to 1, blurred by `radius` pixels."""
    if radius < 0.3:
        return mask
    # A wide blur looks the same from a smaller picture.
    height, width = mask.shape
    shrink = max(1, min(int(radius // 6), 8))
    image = Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8))
    if shrink > 1:
        image = image.resize((max(1, width // shrink), max(1, height // shrink)), Image.BOX)
    image = image.filter(ImageFilter.GaussianBlur(radius / shrink))
    if shrink > 1:
        image = image.resize((width, height), Image.BICUBIC)
    return np.asarray(image, np.float32) / 255


def curve(points, closed=False, steps=10):
    """A smooth line through the points."""
    p = [np.array(q, float) for q in points]
    if closed:
        p = [p[-1], *p, p[0], p[1]]
    else:
        p = [2 * p[0] - p[1], *p, 2 * p[-1] - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for i in range(steps):
            t = i / steps
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (3 * b - a - 3 * c + d) * t ** 3)))
    if not closed:
        out.append(tuple(p[-2]))
    return out


class Canvas:
    """`width` x `height` world units, the lower left corner at `origin`."""

    def __init__(self, width, height, origin=(0.0, 0.0), per_unit=128, finer=2):
        self.size = (round(width * per_unit), round(height * per_unit))
        self.finer = finer
        self.scale = per_unit * finer
        self.origin = origin
        w, h = self.size[0] * finer, self.size[1] * finer
        self.color = np.zeros((h, w, 3), np.float32)
        self.alpha = np.zeros((h, w), np.float32)

    def window(self, x, y, w, h):
        """A part of this canvas to paint a small thing on, at less cost.
        None when it lies outside."""
        full_h, full_w = self.alpha.shape
        (x0, y0), (x1, y1) = self.pixels([(x, y + h), (x + w, y)])
        x0, x1 = max(0, int(x0)), min(full_w, int(x1) + 1)
        y0, y1 = max(0, int(y0)), min(full_h, int(y1) + 1)
        if x1 - x0 < 2 or y1 - y0 < 2:
            return None
        part = object.__new__(Canvas)
        part.finer, part.scale, part.size = self.finer, self.scale, None
        part.origin = (self.origin[0] + x0 / self.scale, self.origin[1] + (full_h - y1) / self.scale)
        part.color, part.alpha = self.color[y0:y1, x0:x1], self.alpha[y0:y1, x0:x1]
        return part

    # -- places

    def pixels(self, points):
        height = self.alpha.shape[0]
        return [((x - self.origin[0]) * self.scale, height - (y - self.origin[1]) * self.scale)
                for x, y in points]

    def grid(self):
        """The world place of every pixel: two arrays, x and y."""
        h, w = self.alpha.shape
        x = self.origin[0] + (np.arange(w, dtype=np.float32) + 0.5) / self.scale
        y = self.origin[1] + (h - np.arange(h, dtype=np.float32) - 0.5) / self.scale
        return np.meshgrid(x, y)

    # -- masks

    def mask(self, draw):
        h, w = self.alpha.shape
        image = Image.new("L", (w, h))
        draw(ImageDraw.Draw(image))
        return np.asarray(image, np.float32) / 255

    def polygon(self, points):
        return self.mask(lambda d: d.polygon(self.pixels(points), 255))

    def blob(self, points):
        return self.polygon(curve(points, closed=True))

    def box(self, x, y, w, h, corner=0.0):
        (x0, y1), (x1, y0) = self.pixels([(x, y), (x + w, y + h)])
        return self.mask(lambda d: d.rounded_rectangle((x0, y0, x1, y1), corner * self.scale, 255))

    def ellipse(self, x, y, rx, ry=None):
        ry = rx if ry is None else ry
        (x0, y1), (x1, y0) = self.pixels([(x - rx, y - ry), (x + rx, y + ry)])
        return self.mask(lambda d: d.ellipse((x0, y0, x1, y1), 255))

    def line(self, points, width, end=None):
        """A round brush along the points, from `width` to `end`."""
        end = width if end is None else end
        return self.mask(lambda d: self._brush(d, points, width, end))

    def lines(self, strokes):
        """Many brushes in one mask: `(points, width, end)` each."""
        def draw(d):
            for points, width, end in strokes:
                self._brush(d, points, width, end)
        return self.mask(draw)

    def _brush(self, d, points, width, end):
        p = self.pixels(points)
        lengths = [math.dist(a, b) for a, b in zip(p, p[1:])]
        whole = max(sum(lengths), 1e-6)
        done = 0.0
        for a, b, length in zip(p, p[1:], lengths):
            r0 = (width + (end - width) * done / whole) * self.scale / 2
            done += length
            r1 = (width + (end - width) * done / whole) * self.scale / 2
            if length > 1e-6:
                nx, ny = (a[1] - b[1]) / length, (b[0] - a[0]) / length
                d.polygon([(a[0] + nx * r0, a[1] + ny * r0), (b[0] + nx * r1, b[1] + ny * r1),
                           (b[0] - nx * r1, b[1] - ny * r1), (a[0] - nx * r0, a[1] - ny * r0)], 255)
            if r0 > 0.7:
                d.ellipse((a[0] - r0, a[1] - r0, a[0] + r0, a[1] + r0), 255)
            if r1 > 0.7:
                d.ellipse((b[0] - r1, b[1] - r1, b[0] + r1, b[1] + r1), 255)

    # -- paint

    def put(self, mask, color, alpha=1.0):
        """Color over what is there."""
        a = np.clip(mask * alpha, 0, 1)
        left = self.alpha * (1 - a)
        whole = a + left
        share = (a / np.maximum(whole, 1e-6))[..., None]
        self.color[:] = self.color * (1 - share) + np.asarray(color, np.float32) * share
        self.alpha[:] = whole

    def tint(self, mask, color, alpha=1.0):
        """Color only where something is already."""
        a = np.clip(mask * alpha, 0, 1)[..., None]
        self.color[:] = self.color * (1 - a) + np.asarray(color, np.float32) * a

    def solid(self, mask, color, round_by=0.08, light="ffe0a0", dark="1c2038", strength=1.0,
              texture=None):
        """A thing with a volume: lit where it turns to the light."""
        soft = blurred(mask, round_by * self.scale)
        gy, gx = np.gradient(soft)
        # Outwards is where the mask gets thinner; pixels count down, y up.
        lit = (-gx * LIGHT[0] + gy * LIGHT[1]) * round_by * self.scale * 2.2
        lit = np.clip(lit, -1, 1) * strength
        paint = np.broadcast_to(np.asarray(color, np.float32), (*mask.shape, 3))
        if texture is not None:
            paint = np.clip(paint * (1 + texture[..., None]), 0, 1)
        paint = mix(paint, rgb(dark), np.clip(-lit, 0, 1) * 0.6)
        paint = mix(paint, rgb(light), np.clip(lit, 0, 1) * 0.5)
        self.put(mask, paint)

    def shadow(self, mask, by=(0.03, -0.05), radius=0.05, alpha=0.45):
        """What `mask` throws on what is painted already."""
        dx, dy = round(by[0] * self.scale), round(-by[1] * self.scale)
        moved = np.roll(mask, (dy, dx), (0, 1))
        self.tint(blurred(moved, radius * self.scale), rgb("10101e"), alpha)

    # -- the result

    def image(self):
        """The picture, with color under the transparent rim so that no dark
        edge shows when it is drawn smaller or larger."""
        h, w = self.alpha.shape
        n = self.finer
        alpha = self.alpha.reshape(h // n, n, w // n, n).mean((1, 3))
        color = (self.color * self.alpha[..., None]).reshape(h // n, n, w // n, n, 3).mean((1, 3))
        color = color / np.maximum(alpha, 1e-5)[..., None]
        holes = alpha < 0.01
        if holes.any() and not holes.all():
            weight = np.where(holes, 0.0, np.minimum(alpha * 4, 1))
            total, seen = color * weight[..., None], weight
            for radius in (2, 6, 20):
                wide = blurred(seen, radius)
                spread = np.stack([blurred(total[..., i], radius) for i in range(3)], -1)
                near = holes & (wide > 0.02)
                color[near] = np.clip(spread[near] / wide[near][:, None], 0, 1)
                holes = holes & ~near
            color[holes] = (color * weight[..., None]).sum((0, 1)) / weight.sum()
        out = np.concatenate([color, alpha[..., None]], -1)
        return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")
