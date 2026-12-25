"""What moves and what is used: crates, balls, coins, the door, the ferry..."""

import math

import numpy as np

from .canvas import Canvas, curve, mix, rgb, smooth
from .noise import noise

OAK, DARK_OAK, PALE = rgb("a8764a"), rgb("6d4a35"), rgb("cda16c")
IRON, BRASS = rgb("56566a"), rgb("d9a441")


def centered(width, height, finer=3):
    return Canvas(width, height, (-width / 2, -height / 2), finer=finer)


def grain(canvas, seed, along=(3, 40), strength=0.2):
    """Wood, its fibres along x for `(many, few)` lumps down and across."""
    h, w = canvas.alpha.shape
    return noise(seed, (h, w), along, 4, 0.6) * strength


def board(c, x, y, w, h, color, seed, upright=False, round_by=0.03, corner=0.015):
    mask = c.box(x, y, w, h, corner)
    lumps = (4, max(6, int(c.alpha.shape[1] / 24))) if upright else (max(6, int(c.alpha.shape[0] / 24)), 4)
    c.solid(mask, color, round_by, texture=grain(c, seed, lumps, 0.24))
    return mask


def nail(c, x, y, r=0.018):
    c.solid(c.ellipse(x, y, r), IRON, 0.012)


def crate():
    c = centered(1.0, 1.0)
    c.put(c.box(-0.47, -0.47, 0.94, 0.94, 0.02), rgb("3a2620"))
    for i in range(5):
        board(c, -0.45, -0.445 + i * 0.18, 0.90, 0.168, mix(OAK, PALE, (i * 0.37) % 1 * 0.45), 200 + i)
    # The brace across, and what it throws on the boards.
    corners = [(-0.40, -0.27), (-0.27, -0.40), (0.40, 0.27), (0.27, 0.40)]
    brace = c.polygon(corners)
    c.shadow(brace, (0.02, -0.03), 0.025, 0.55)
    c.solid(brace, mix(OAK, DARK_OAK, 0.15), 0.03, texture=grain(c, 210, (14, 14), 0.2))
    frame = [(-0.5, -0.5, 1.0, 0.15), (-0.5, 0.35, 1.0, 0.15), (-0.5, -0.5, 0.15, 1.0), (0.35, -0.5, 0.15, 1.0)]
    whole = np.maximum.reduce([c.box(*f, 0.02) for f in frame])
    c.shadow(whole, (0.02, -0.03), 0.03, 0.55)
    for i, f in enumerate(frame):
        board(c, *f, mix(OAK, PALE, 0.25), 220 + i, upright=i > 1, corner=0.025)
    for x in (-0.425, 0.425):
        for y in (-0.425, 0.425):
            # Iron on the corners.
            sx, sy = math.copysign(1, x), math.copysign(1, y)
            plate = c.polygon([(sx * 0.5, sy * 0.5), (sx * 0.27, sy * 0.5), (sx * 0.27, sy * 0.44),
                               (sx * 0.44, sy * 0.27), (sx * 0.5, sy * 0.27)])
            c.solid(plate, IRON, 0.02)
            nail(c, sx * 0.32, sy * 0.47, 0.014)
            nail(c, sx * 0.47, sy * 0.32, 0.014)
    return c


def ball():
    """A leather ball of six panels, two colors. Its own light is even: it turns."""
    c = centered(0.5, 0.5, 4)
    x, y = c.grid()
    disc = c.ellipse(0, 0, 0.246)
    a = np.arctan2(y, x) + np.hypot(x, y) * 1.6
    panel = np.floor((a / math.tau * 6) % 6)
    c.put(disc, rgb("8f2f2c"))
    paint = np.where((panel % 2 == 0)[..., None], rgb("d2473c"), rgb("f4e3c0"))
    paint = paint * (1 + noise(300, x.shape, (12, 12), 4) * 0.10)[..., None]
    c.put(c.ellipse(0, 0, 0.236), paint)
    seam = np.abs((a / math.tau * 6) % 1 - 0.5)
    c.tint(disc * smooth(0.455, 0.49, seam), rgb("5b2422"), 0.75)
    r = np.hypot(x, y) / 0.246
    c.tint(disc, rgb("30121c"), smooth(0.62, 1.05, r) * 0.6)
    c.tint(disc, rgb("fff3d0"), smooth(0.75, 0.0, r) * 0.22)
    c.solid(c.ellipse(0, 0, 0.045), BRASS, 0.02)
    return c


def coin(turn):
    """One picture of a turning coin, `turn` from 0 to 1 for half a turn."""
    c = centered(1.0, 1.0, 3)
    x, y = c.grid()
    c.put(np.exp(-(np.hypot(x, y) / 0.26) ** 2), rgb("ffe08a"), 0.38)
    wide = math.cos(turn * math.pi)
    rx = max(abs(wide), 0.0) * 0.26
    thick = 0.045 * abs(math.sin(turn * math.pi))
    edge = np.maximum(c.ellipse(-thick, 0, rx + 0.012, 0.27), c.ellipse(thick, 0, rx + 0.012, 0.27))
    edge = np.maximum(edge, c.box(-thick, -0.27, max(thick * 2, 0.001), 0.54))
    c.solid(edge, rgb("a8701f"), 0.03)
    if rx > 0.04:
        face = c.ellipse(thick * np.sign(wide or 1), 0, rx, 0.262)
        c.solid(face, rgb("eab23c"), 0.05, light="fff6c8")
        cx = thick * np.sign(wide or 1)
        ring = c.ellipse(cx, 0, rx * 0.80, 0.21) - c.ellipse(cx, 0, rx * 0.72, 0.19)
        c.tint(np.clip(ring, 0, 1), rgb("a8701f"), 0.7)
        # A leaf struck in the middle.
        leaf = [(cx, -0.13), (cx + rx * 0.42, -0.02), (cx, 0.14), (cx - rx * 0.42, -0.02)]
        c.solid(c.blob(leaf), rgb("ffd768"), 0.02)
        c.tint(c.line([(cx, -0.14), (cx, 0.09)], 0.014), rgb("a8701f"), 0.8)
        shine = np.exp(-((x * 0.7 + y * 0.7 - 0.30 + turn * 0.6) / 0.05) ** 2)
        c.tint(face, rgb("fffbe6"), shine * 0.6)
    return c


def plate():
    """The part of the button that goes down: a stone with a brass sun."""
    c = centered(1.5, 0.25)
    c.solid(c.box(-0.72, -0.11, 1.44, 0.21, 0.05), rgb("c8a24c"), 0.05, texture=grain(c, 330, (3, 20), 0.14))
    c.tint(c.box(-0.66, -0.055, 1.32, 0.035, 0.015), rgb("7a5520"), 0.75)
    for i in range(7):
        c.solid(c.ellipse(-0.54 + i * 0.18, 0.045, 0.026), rgb("ffe08a"), 0.02)
    return c


def plate_bed():
    """The stone the button lies in."""
    c = Canvas(2.4, 0.5, (-1.2, -0.25), finer=3)
    stone = noise(335, c.alpha.shape, (10, 40), 5) * 0.2
    for i, (x, w) in enumerate(((-1.12, 0.36), (0.76, 0.36))):
        c.solid(c.blob([(x, -0.2), (x + w, -0.2), (x + w - 0.03, 0.12), (x + w / 2, 0.17), (x + 0.03, 0.11)]),
                rgb("9c8d82"), 0.07, texture=stone)
    c.solid(c.box(-0.86, -0.25, 1.72, 0.14, 0.03), rgb("7f726c"), 0.05, texture=stone)
    return c


def door():
    c = centered(0.75, 3.0)
    c.put(c.box(-0.26, -1.5, 0.52, 3.0, 0.03), rgb("2d1d1c"))
    for i in range(3):
        board(c, -0.25 + i * 0.168, -1.49, 0.160, 2.98, mix(DARK_OAK, OAK, 0.25 + 0.2 * (i % 2)), 340 + i, upright=True)
    for y in (-1.2, -0.42, 0.42, 1.2):
        band = c.box(-0.31, y - 0.09, 0.62, 0.18, 0.03)
        c.shadow(band, (0.02, -0.04), 0.03, 0.6)
        c.solid(band, IRON, 0.035, texture=noise(350, c.alpha.shape, (40, 10), 4) * 0.16)
        for x in (-0.22, 0.0, 0.22):
            c.solid(c.ellipse(x, y, 0.034), rgb("8a8798"), 0.02)
    ring = np.clip(c.ellipse(0, -0.02, 0.13) - c.ellipse(0, -0.02, 0.09), 0, 1)
    c.shadow(ring, (0.02, -0.03), 0.02, 0.6)
    c.solid(ring, BRASS, 0.02)
    return c


def plank():
    """The beam of the seesaw: 4 x 0.25 is what others stand on."""
    c = centered(4.0, 0.4)
    board(c, -2.0, -0.125, 4.0, 0.25, mix(OAK, PALE, 0.35), 360, round_by=0.05, corner=0.04)
    c.tint(c.line([(-1.9, -0.03), (1.9, -0.02)], 0.010), rgb("5a3a26"), 0.6)
    for x in (-1.78, 1.78):
        strap = c.box(x - 0.09, -0.155, 0.18, 0.31, 0.03)
        c.solid(strap, IRON, 0.03)
        nail(c, x, 0.05, 0.024)
        nail(c, x, -0.05, 0.024)
    for i in range(9):
        c.solid(c.line([(-0.24 + i * 0.06, -0.15), (-0.21 + i * 0.06, 0.15)], 0.045), rgb("d8bd86"), 0.015)
    return c


def wedge():
    """What the seesaw lies on: a block of stone, 1 x 1, pointed."""
    c = centered(1.2, 1.1)
    stone = noise(370, c.alpha.shape, (9, 9), 5) * 0.22
    body = c.polygon([(-0.5, -0.5), (0.5, -0.5), (0.03, 0.47), (-0.03, 0.47)])
    c.solid(body, rgb("a3948a"), 0.10, texture=stone)
    x, y = c.grid()
    c.tint(body * smooth(0.0, 0.25, noise(371, x.shape, (6, 6), 4) - (y + 0.28) * 1.6), rgb("63803f"), 0.75)
    for a, b in (((-0.18, 0.05), (0.12, -0.12)), ((0.12, -0.12), (0.07, -0.36)), ((-0.30, -0.28), (-0.12, -0.20))):
        c.tint(c.line([a, b], 0.018, 0.006), rgb("3c3540"), 0.8)
    c.solid(c.ellipse(0, 0.40, 0.075), IRON, 0.03)
    return c


def raft():
    """The ferry: 3 x 0.5 in the middle of the picture is what carries."""
    c = Canvas(3.6, 1.9, (-1.8, -0.55), finer=3)
    # The post with its lantern stands at the back, out of the way.
    c.solid(c.line([(1.32, 0.2), (1.32, 1.16)], 0.075, 0.06), DARK_OAK, 0.03)
    c.solid(c.line([(1.32, 1.10), (1.05, 1.16)], 0.045), DARK_OAK, 0.02)
    c.put(np.exp(-(np.hypot(c.grid()[0] - 1.06, c.grid()[1] - 0.93) / 0.24) ** 2), rgb("ffd77a"), 0.6)
    c.tint(c.line([(1.07, 1.14), (1.07, 1.05)], 0.018), rgb("3b2a26"))
    c.put(c.box(0.99, 0.84, 0.16, 0.20, 0.03), rgb("fff0b0"))
    for x in (0.985, 1.07, 1.155):
        c.put(c.line([(x, 0.84), (x, 1.04)], 0.016), rgb("3a3540"))
    c.solid(c.box(0.955, 1.03, 0.23, 0.045, 0.02), IRON, 0.02)
    c.solid(c.box(0.955, 0.815, 0.23, 0.04, 0.02), IRON, 0.02)
    # Logs, seen from the end below the deck.
    for i in range(9):
        x = -1.36 + i * 0.34
        c.solid(c.ellipse(x, -0.16, 0.175), mix(DARK_OAK, OAK, 0.3), 0.06)
        c.put(c.ellipse(x, -0.16, 0.13), rgb("d3a873"))
        for r in (0.10, 0.065, 0.03):
            c.tint(np.clip(c.ellipse(x, -0.16, r) - c.ellipse(x, -0.16, r - 0.012), 0, 1), rgb("8f6440"), 0.8)
    board(c, -1.55, 0.0, 3.1, 0.25, OAK, 380, round_by=0.05, corner=0.03)
    for i in range(1, 9):
        x = -1.55 + i * 0.345
        c.tint(c.line([(x, 0.01), (x, 0.24)], 0.014), rgb("3a2620"), 0.85)
        nail(c, x - 0.09, 0.13)
    for x in (-1.36, 1.02):
        for i in range(4):
            c.solid(c.line([(x + i * 0.05, -0.31), (x + 0.03 + i * 0.05, 0.27)], 0.042), rgb("dcc48e"), 0.014)
    return c


def lift():
    """The platform of the lift, 3 x 0.5, on the ropes of its frame."""
    c = Canvas(3.4, 1.8, (-1.7, -0.3), finer=3)
    for side in (-1, 1):
        c.solid(c.line([(side * 1.38, 0.2), (0, 1.42)], 0.035), rgb("cdb27c"), 0.012)
    c.solid(c.ellipse(0, 1.40, 0.075), IRON, 0.03)
    board(c, -1.5, 0.02, 3.0, 0.23, mix(OAK, PALE, 0.2), 390, round_by=0.05)
    board(c, -1.5, -0.25, 3.0, 0.16, DARK_OAK, 391, round_by=0.04)
    for x in (-1.30, -0.45, 0.45, 1.30):
        board(c, x - 0.09, -0.20, 0.18, 0.26, mix(DARK_OAK, OAK, 0.5), 392, upright=True)
    for i in range(1, 9):
        x = -1.5 + i / 3
        c.tint(c.line([(x, 0.03), (x, 0.24)], 0.014), rgb("3a2620"), 0.85)
    for side in (-1, 1):
        c.solid(c.box(side * 1.38 - 0.10, -0.27, 0.20, 0.54, 0.03), IRON, 0.03)
        nail(c, side * 1.38, 0.12, 0.028)
        nail(c, side * 1.38, -0.14, 0.028)
    return c


def basket(front):
    """A round wicker basket, 2 x 1.5. The front is open work: the balls show."""
    c = Canvas(2.5, 1.9, (-1.25, -0.85), finer=3)
    straw, brown = rgb("dcae62"), rgb("9b6d3b")
    # A hoop seen a little from above: the back of it bulges up, the front down.
    hoop = lambda y, bulge, wide=0.95: [(math.sin(a) * wide, y + math.cos(a) * bulge) for a in np.linspace(-math.pi / 2, math.pi / 2, 31)]
    x, y = c.grid()
    if not front:
        c.put(c.polygon(hoop(0.70, 0.14) + hoop(-0.66, -0.08)[::-1]), rgb("3f2a22"), 0.94)
        for i in range(15):
            c.tint(c.line(hoop(-0.60 + i * 0.09, 0.12), 0.032), rgb("7d5a3a"), 0.55)
        c.solid(c.line(hoop(0.71, 0.14, 0.97), 0.085), mix(straw, brown, 0.35), 0.03)
        return c
    for i in range(13):
        a = -math.pi / 2 + (i + 0.5) / 13 * math.pi
        px, bulge = math.sin(a) * 0.94, math.cos(a)
        c.solid(c.line([(px, -0.66 - 0.08 * bulge), (px, 0.70 - 0.14 * bulge)], 0.030), brown, 0.012)
    for i in range(5):
        for lane in (0.0, 0.05):
            hoops = [(px, py + 0.012 * math.cos(k * math.pi + i * math.pi))
                     for k, (px, py) in enumerate(hoop(-0.52 + i * 0.22 + lane, -0.10))]
            c.solid(c.line(hoops, 0.040), mix(straw, brown, 0.12 + 0.4 * (lane > 0)), 0.016)
    for side in (-1, 1):
        for k in range(2):
            c.solid(c.line([(side * (0.96 - k * 0.05), -0.66), (side * (0.96 - k * 0.05), 0.70)], 0.06), mix(straw, brown, 0.3 * k), 0.02)
        grip = [(side * 0.96, 0.42), (side * 1.12, 0.38), (side * 1.15, 0.18), (side * 1.10, 0.02), (side * 0.96, 0.0)]
        c.solid(c.line(curve(grip), 0.075), mix(straw, brown, 0.2), 0.025)
    ribbon = c.polygon(hoop(0.56, -0.13, 0.98) + hoop(0.38, -0.12, 0.98)[::-1])
    c.solid(ribbon, rgb("c43f38"), 0.03)
    c.tint(c.line(hoop(0.52, -0.13, 0.98), 0.014), rgb("f4d9a0"), 0.8)
    c.tint(c.line(hoop(0.42, -0.12, 0.98), 0.014), rgb("f4d9a0"), 0.8)
    for level, bulge, thick in ((-0.66, -0.08, 0.13), (0.70, -0.14, 0.13)):
        rim = c.line(hoop(level, bulge, 0.98), thick)
        c.shadow(rim, (0.0, -0.05), 0.03, 0.5)
        c.solid(rim, straw, 0.045)
        for px, py in hoop(level, bulge, 0.96):
            c.tint(rim * c.line([(px - 0.03, py - thick / 2), (px + 0.03, py + thick / 2)], 0.014), rgb("6f4a28"), 0.7)
    return c
