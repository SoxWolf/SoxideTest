"""Poses of a `creature.Rig`, and the clips of a person: jogging and sitting
at a wheel. The person looks along +Z, its bones are those of `actor`.
"""
import numpy as np

from .creature import inverse, matrix, mul, turned
from .shapes import unit

SIDES = (("l", 1), ("r", -1))


def between(a, b):
    """The shortest turn from one direction to another."""
    a, b = unit(a), unit(b)
    if a @ b < -0.9999:
        return turned(np.cross(a, [0.3, 0.9, 0.2]), 180)
    return unit(np.array([*np.cross(a, b), 1 + a @ b]))


class Pose:
    """How a rig stands at one moment: turns of bones on top of what their
    parent does, and how far the whole has moved."""

    def __init__(self, rig):
        self.rig, self.turns, self.moved = rig, {}, np.zeros(3)

    def lean(self, bone, axis, degrees):
        """Turn a bone about an axis of the room, as its parent carries it."""
        self.turns[bone] = mul(turned(axis, degrees), self.turns.get(bone, np.array([0, 0, 0, 1.0])))

    def turn(self, i):
        """Everything bone number `i` has turned since the rest pose."""
        name, up, _, _ = self.rig.bones[i]
        own = self.turns.get(name, np.array([0, 0, 0, 1.0]))
        return own if up is None else mul(self.turn(up), own)

    def at(self, bone, end=0):
        """Where a bone begins, or with `end=1` ends."""
        i = self.rig.index[bone]
        name, up, rest, _ = self.rig.bones[i]
        here = rest + self.moved if up is None else self.at(self.rig.bones[up][0]) + matrix(self.turn(up)) @ (rest - self.rig.bones[up][2])
        return here + matrix(self.turn(i)) @ (self.rig.ends[name][1] - rest) if end else here

    def aim(self, bone, way):
        """Point a bone along `way`, whatever its parents do."""
        i = self.rig.index[bone]
        a, b = self.rig.ends[bone]
        up = self.turn(self.rig.bones[i][1])
        self.turns[bone] = between(b - a, matrix(inverse(up)) @ np.asarray(way, float))

    def reach(self, upper, lower, last, target, bend):
        """Two bones that bring the start of `last` to `target`; the joint
        between them bends towards `bend`."""
        rest = lambda b: self.rig.bones[self.rig.index[b]][2]
        a, b = np.linalg.norm(rest(lower) - rest(upper)), np.linalg.norm(rest(last) - rest(lower))
        start = self.at(upper)
        way = np.asarray(target, float) - start
        far = min(np.linalg.norm(way), (a + b) * 0.998)
        way = unit(way)
        side = np.asarray(bend, float)
        side = unit(side - way * (side @ way))
        along = (a * a - b * b + far * far) / (2 * far)
        joint = start + way * along + side * np.sqrt(max(a * a - along * along, 0))
        self.aim(upper, joint - start)
        self.aim(lower, start + way * far - joint)


def cycle(*points):
    """A smooth line through `(share of the cycle, value)` that repeats."""
    at, value = np.array(points, float).T
    at, value = np.concatenate([at - 1, at, at + 1]), np.tile(value, 3)

    def read(t):
        i = np.searchsorted(at, t % 1, "right")
        p0, p1, p2, p3 = value[i - 2:i + 2]
        u = (t % 1 - at[i - 1]) / (at[i] - at[i - 1])
        return 0.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u**3)
    return read


# Degrees over one round of a leg, from the moment its foot lands.
HIP = cycle((0, 32), (0.18, 12), (0.36, -16), (0.48, -14), (0.66, 18), (0.82, 40), (0.93, 38))
KNEE = cycle((0, 16), (0.12, 36), (0.24, 28), (0.36, 14), (0.50, 48), (0.64, 92), (0.78, 74), (0.92, 24))
FOOT = cycle((0, 8), (0.08, 0), (0.24, -4), (0.36, -40), (0.50, -58), (0.68, -40), (0.88, 6))


def jog(rig):
    def pose(t):
        p = Pose(rig)
        p.lean("pelvis", [1, 0, 0], 4)
        p.lean("pelvis", [0, 1, 0], -6 * np.cos(2 * np.pi * t))
        p.lean("spine_01", [1, 0, 0], 3)
        p.lean("spine_02", [0, 1, 0], 13 * np.cos(2 * np.pi * t))
        p.lean("head", [0, 1, 0], -7 * np.cos(2 * np.pi * t))
        p.lean("head", [1, 0, 0], -6)
        lowest = 9
        for (n, s), at in zip(SIDES, (t, t + 0.5)):
            hip, knee, foot = HIP(at), KNEE(at), FOOT(at)
            down = lambda a: (0, -np.cos(np.radians(a)), np.sin(np.radians(a)))
            p.aim(f"thigh_{n}", np.add(down(hip), (0.05 * s, 0, 0)))
            p.aim(f"calf_{n}", down(hip - knee))
            rest = unit(np.subtract(*rig.ends[f"foot_{n}"][::-1]))
            p.aim(f"foot_{n}", matrix(turned([1, 0, 0], -foot)) @ rest)
            toes = min(38, max(0, -foot - 8)) if at % 1 < 0.45 else 0
            p.lean(f"ball_{n}", [1, 0, 0], -toes)
            lowest = min(lowest, *(p.at(b)[1] - rig.bones[rig.index[b]][2][1] for b in (f"foot_{n}", f"ball_{n}")))
            swing = 34 * np.cos(2 * np.pi * (at + 0.5))
            p.aim(f"upperarm_{n}", np.add(down(swing - 14), (0.22 * s, 0, 0)))
            fore = np.radians(swing - 14 + 88)
            p.aim(f"lowerarm_{n}", (-0.22 * s, -np.cos(fore), np.sin(fore)))
        # The foot that stands is on the ground, and between steps none is.
        p.moved[1] = -lowest + 0.035 * max(0, np.cos(4 * np.pi * (t - 0.44))) ** 2
        return p
    return pose


def sit(rig, hips, wheel, r, feet):
    """At a steering wheel: `hips`, the middle of the `wheel` and the `feet`
    (of the left leg) are points of the room, `r` how far out the hands hold."""
    def pose(t):
        p = Pose(rig)
        p.moved = np.asarray(hips, float) - rig.bones[rig.index["pelvis"]][2]
        p.lean("pelvis", [1, 0, 0], -24)
        p.lean("spine_01", [1, 0, 0], 6)
        p.lean("spine_02", [1, 0, 0], 10 + 0.8 * np.sin(2 * np.pi * t))
        p.lean("neck", [1, 0, 0], 4)
        p.lean("head", [0, 1, 0], 5 * np.sin(2 * np.pi * t))
        for n, s in SIDES:
            foot = np.multiply(feet, (s, 1, 1))
            p.reach(f"thigh_{n}", f"calf_{n}", f"foot_{n}", foot, (0.35 * s, 1, 0.1))
            rest = unit(np.subtract(*rig.ends[f"foot_{n}"][::-1]))
            p.aim(f"foot_{n}", matrix(turned([1, 0, 0], -48)) @ rest)
            hand = np.add(wheel, (s * r, 0.02, -0.075))
            p.reach(f"upperarm_{n}", f"lowerarm_{n}", f"hand_{n}", hand, (0.9 * s, -1, -0.2))
            p.aim(f"hand_{n}", (-0.25 * s, 0.25, 1))
        return p
    return pose
