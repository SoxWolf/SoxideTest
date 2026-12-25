"""The hero: a child in a teal coat with a long red scarf, posed limb by limb."""

import math

import numpy as np

from .canvas import Canvas, mix, rgb
from .noise import noise

SIZE = 1.5
FEET = -0.5
COAT, TROUSERS, BOOT = rgb("2f7f86"), rgb("4a4560"), rgb("6b4129")
SKIN, HAIR, SCARF = rgb("f0bd96"), rgb("7a3f22"), rgb("d8412f")
THIGH, SHIN, ARM = 0.125, 0.135, 0.115


class Pose:
    """Angles in degrees, 0 hangs down, forwards is positive."""

    def __init__(self, legs, arms, lean=4.0, lift=0.0, head=0.0, wind=0.0, blow=0.6, blink=False):
        self.legs, self.arms = legs, arms
        self.lean, self.lift, self.head = lean, lift, head
        self.wind, self.blow, self.blink = wind, blow, blink


def _limb(start, angles, lengths):
    points, (x, y) = [start], start
    for angle, length in zip(angles, lengths):
        a = math.radians(angle)
        x, y = x + math.sin(a) * length, y - math.cos(a) * length
        points.append((x, y))
    return points


def draw(pose):
    c = Canvas(SIZE, SIZE, (-SIZE / 2, -0.62), finer=4)
    legs = [_limb((0, 0), (thigh, thigh - knee), (THIGH, SHIN)) for thigh, knee in pose.legs]
    lowest = min(leg[-1][1] for leg in legs)
    hip = (-0.01, FEET + 0.045 - lowest + pose.lift)
    lean = math.radians(pose.lean)
    chest = (hip[0] + math.sin(lean) * 0.23, hip[1] + math.cos(lean) * 0.23)
    neck = (hip[0] + math.sin(lean) * 0.28, hip[1] + math.cos(lean) * 0.28)
    head = (neck[0] + 0.025 + math.sin(lean) * 0.05, neck[1] + 0.135 + pose.head)
    cloth = noise(400, c.alpha.shape, (30, 30), 3) * 0.08
    dim = lambda color: mix(color, rgb("231f38"), 0.42)

    def leg(i, tone):
        pts = [(hip[0] + x + (0.02 if i else -0.015), hip[1] + y) for x, y in legs[i]]
        c.solid(c.line(pts, 0.088, 0.066), tone(TROUSERS), 0.03)
        turn = math.radians(pose.legs[i][0] - pose.legs[i][1])
        toe = max(min(turn * 0.9, 0.7), -0.9)
        ankle = pts[-1]
        shin = [(ankle[0] - math.sin(turn) * 0.05, ankle[1] + math.cos(turn) * 0.05), ankle]
        c.solid(c.line(shin, 0.084), tone(BOOT), 0.03)
        foot = [(ankle[0] - 0.015, ankle[1] - 0.004),
                (ankle[0] + math.cos(toe) * 0.062, ankle[1] - 0.012 + math.sin(toe) * 0.062)]
        c.solid(c.line(foot, 0.075, 0.062), tone(BOOT), 0.028)

    def arm(i, tone):
        shoulder = (chest[0] + (0.012 if i else -0.022), chest[1] - 0.005)
        pts = [(shoulder[0] + x, shoulder[1] + y)
               for x, y in _limb((0, 0), (pose.arms[i][0], pose.arms[i][0] + pose.arms[i][1]), (ARM, ARM * 0.9))]
        c.solid(c.ellipse(*pts[-1], 0.036), tone(SKIN), 0.02)
        c.solid(c.line(pts[:2] + [tuple(np.add(pts[1], np.subtract(pts[2], pts[1]) * 0.75))], 0.080, 0.066),
                tone(COAT), 0.03, texture=cloth)

    def tail(shift, length, tone, thick):
        pts = []
        for k in range(9):
            t = k / 8
            sway = math.sin(pose.wind * math.tau - t * 4.2 + shift) * 0.055 * t
            hang = (1 - pose.blow) * t * length * 0.95
            pts.append((neck[0] - 0.05 - t * length * (0.25 + 0.75 * pose.blow), neck[1] + 0.02 + sway - hang + 0.02 * pose.blow))
        c.solid(c.line(pts, thick, thick * 0.75), tone, 0.025)

    arm(0, dim)
    leg(0, dim)
    tail(0.9, 0.34, mix(SCARF, rgb("3a1428"), 0.35), 0.065)
    tail(0.0, 0.44, SCARF, 0.075)
    leg(1, lambda color: color)

    # The coat, wider at the hem.
    side = (math.cos(lean), -math.sin(lean))
    at = lambda along, across: (hip[0] + math.sin(lean) * along + side[0] * across,
                                hip[1] + math.cos(lean) * along + side[1] * across)
    coat = c.blob([at(-0.055, -0.115), at(-0.07, 0.0), at(-0.05, 0.115), at(0.10, 0.098), at(0.24, 0.075), at(0.285, 0.0),
                   at(0.25, -0.082), at(0.10, -0.095)])
    c.solid(coat, COAT, 0.06, texture=cloth)
    c.tint(coat * c.line([at(-0.045, -0.12), at(-0.06, 0.0), at(-0.04, 0.12)], 0.030), rgb("e0b45c"), 0.85)
    c.tint(coat * c.line([at(0.055, -0.12), at(0.05, 0.12)], 0.030), rgb("5b3826"))
    c.solid(c.box(at(0.05, 0.062)[0] - 0.02, at(0.05, 0.062)[1] - 0.018, 0.04, 0.036, 0.008), rgb("e7bf5f"), 0.012)

    _head(c, head, pose)
    # The scarf goes round the neck, over the coat and the chin.
    wrap = c.line([(neck[0] - 0.075, neck[1] + 0.012), (neck[0], neck[1] - 0.012), (neck[0] + 0.085, neck[1] + 0.014)], 0.085)
    c.shadow(wrap * coat, (0.0, -0.03), 0.025, 0.4)
    c.solid(wrap, SCARF, 0.035)
    c.tint(c.line([(neck[0] - 0.06, neck[1] + 0.005), (neck[0] + 0.07, neck[1] + 0.0)], 0.008), rgb("8f1f22"), 0.6)
    arm(1, lambda color: color)
    return c


def _head(c, at, pose):
    x, y = at
    back = c.blob([(x - 0.15, y - 0.07), (x - 0.185, y + 0.03), (x - 0.13, y + 0.15), (x + 0.0, y + 0.19), (x + 0.12, y + 0.14),
                   (x + 0.13, y + 0.03), (x + 0.0, y - 0.08)])
    c.solid(back, mix(HAIR, rgb("2a1420"), 0.35), 0.05)
    face = c.blob([(x - 0.09, y - 0.09), (x - 0.10, y + 0.05), (x + 0.0, y + 0.12), (x + 0.115, y + 0.08), (x + 0.135, y - 0.01),
                   (x + 0.115, y - 0.085), (x + 0.03, y - 0.13)])
    c.solid(face, SKIN, 0.06, dark="8a4a4a")
    c.solid(c.ellipse(x + 0.142, y - 0.022, 0.018), mix(SKIN, rgb("e08a6a"), 0.3), 0.012)
    c.tint(c.ellipse(x + 0.075, y - 0.055, 0.030, 0.020), rgb("e8785c"), 0.40)
    c.solid(c.ellipse(x - 0.045, y - 0.028, 0.026, 0.034), mix(SKIN, rgb("c97a5a"), 0.35), 0.015)
    for eye, wide in ((0.050, 0.020), (0.108, 0.016)):
        if pose.blink:
            c.put(c.line([(x + eye - wide, y + 0.004), (x + eye + wide, y + 0.004)], 0.010), rgb("38202a"))
        else:
            c.put(c.ellipse(x + eye, y + 0.006, wide, 0.034), rgb("2a1a2c"))
            c.put(c.ellipse(x + eye + 0.006, y + 0.018, 0.007, 0.010), rgb("ffffff"))
        c.tint(c.line([(x + eye - 0.020, y + 0.058), (x + eye + 0.018, y + 0.062)], 0.011), mix(HAIR, rgb("2a1420"), 0.4))
    c.tint(c.line([(x + 0.075, y - 0.082), (x + 0.10, y - 0.080)], 0.009, 0.005), rgb("8f3f38"), 0.9)
    # Locks over the forehead, and one that never lies flat.
    top = c.blob([(x - 0.17, y - 0.02), (x - 0.19, y + 0.09), (x - 0.12, y + 0.19), (x + 0.02, y + 0.215), (x + 0.14, y + 0.155),
                  (x + 0.155, y + 0.075), (x + 0.10, y + 0.105), (x + 0.055, y + 0.065), (x + 0.01, y + 0.10), (x - 0.035, y + 0.045),
                  (x - 0.07, y + 0.06), (x - 0.085, y - 0.04), (x - 0.125, y - 0.075)])
    c.shadow(top * face, (0.0, -0.02), 0.015, 0.35)
    c.solid(top, HAIR, 0.055)
    flick = math.sin(pose.wind * math.tau) * 0.012
    for dx, dy, ex, ey in ((-0.03, 0.19, -0.10, 0.275), (0.0, 0.20, -0.02, 0.285), (-0.10, 0.16, -0.19, 0.20)):
        c.solid(c.line([(x + dx, y + dy), (x + (dx + ex) / 2 + 0.012, y + (dy + ey) / 2 + 0.012), (x + ex + flick, y + ey)], 0.050, 0.006), HAIR, 0.02)
    for i in range(5):
        a = -0.14 + i * 0.05
        c.tint(top * c.line([(x + a, y + 0.10 - abs(i - 2) * 0.012), (x + a + 0.03, y + 0.175)], 0.010, 0.003), rgb("c98350"), 0.65)


def idle(count=8):
    for i in range(count):
        s = math.sin(i / count * math.tau)
        yield Pose([(7, 2), (-7, 2)], [(-6 + s * 2, 14), (6 - s * 2, 16)], lean=2, head=s * 0.006,
                   wind=i / count, blow=0.28, blink=i == 5)


def run(count=10):
    for i in range(count):
        a = i / count * math.tau
        legs = [(8 + 46 * math.sin(a + p), 14 + 66 * max(0.0, math.cos(a + p + 0.35))) for p in (math.pi, 0)]
        arms = [(48 * math.sin(a + p), 70) for p in (0, math.pi)]
        yield Pose(legs, arms, lean=13, lift=0.028 * abs(math.sin(a + 0.4)), wind=2 * i / count, blow=1.0)


def jump(count=2):
    for i in range(count):
        yield Pose([(-14, 26), (58, 82)], [(-70, 20), (118, 24)], lean=7, lift=0.02, wind=0.5 * i, blow=0.55)


def fall(count=2):
    for i in range(count):
        yield Pose([(-26, 36), (34, 40)], [(-104, -18), (100, 22)], lean=2, lift=0.02, wind=0.5 * i, blow=1.0)


CLIPS = [("idle", idle, 6.0, ()), ("run", run, 16.0, (2, 7)), ("jump", jump, 8.0, ()), ("fall", fall, 8.0, ())]
