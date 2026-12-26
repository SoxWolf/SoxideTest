"""What a person does in a square, as clips of an `actor`: walking, sitting,
taking something from the ground, reaching up, warming the hands. The person
looks along +Z and stands, or sits, at the origin.
"""
import numpy as np

from .creature import matrix, turned
from .poses import SIDES, Pose, cycle, standing
from .shapes import unit

# Where the ankle is over one round of a leg, from the moment its heel lands:
# ahead of the hips, above its place at rest, and how far the toes point down.
AHEAD = cycle((0, 0.35), (0.15, 0.175), (0.30, 0.0), (0.45, -0.175), (0.60, -0.33), (0.72, -0.18), (0.85, 0.22), (0.94, 0.36))
RAISED = cycle((0, 0.025), (0.08, 0.0), (0.30, 0.0), (0.42, 0.02), (0.60, 0.13), (0.72, 0.16), (0.85, 0.07), (0.95, 0.04))
POINTED = cycle((0, -20), (0.08, 0), (0.36, 2), (0.50, 22), (0.62, 48), (0.74, 32), (0.88, -8), (0.96, -20))


def rest_of(rig, bone):
    return rig.bones[rig.index[bone]][2]


def flat(p, n, pitch=0.0, yaw=0.0):
    """Holds a foot as it stands at rest, the toes `pitch` degrees down."""
    rest = unit(np.subtract(*p.rig.ends[f"foot_{n}"][::-1]))
    p.aim(f"foot_{n}", matrix(turned([0, 1, 0], yaw)) @ matrix(turned([1, 0, 0], pitch)) @ rest)


def walk(rig):
    def pose(t):
        p = Pose(rig)
        swing = np.cos(2 * np.pi * t)
        p.moved = np.array([0.016 * np.sin(2 * np.pi * t + 0.4), -0.035 - 0.014 * np.cos(4 * np.pi * t), 0])
        p.lean("pelvis", [0, 1, 0], -5 * swing)
        p.lean("spine_01", [1, 0, 0], 2)
        p.lean("spine_02", [0, 1, 0], 10 * swing)
        p.lean("head", [0, 1, 0], -5 * swing)
        for (n, s), at in zip(SIDES, (t, t + 0.5)):
            foot = rest_of(rig, f"foot_{n}") * [0.72, 1, 1] + [0, RAISED(at), AHEAD(at)]
            p.reach(f"thigh_{n}", f"calf_{n}", f"foot_{n}", foot, (0.08 * s, 0, 1))
            flat(p, n, POINTED(at))
            if 0.36 < at % 1 < 0.66:
                p.lean(f"ball_{n}", [1, 0, 0], -0.8 * max(0, POINTED(at)))
            a = np.radians(24 * np.cos(2 * np.pi * (at + 0.5)) - 6)
            p.aim(f"upperarm_{n}", (0.18 * s, -np.cos(a), np.sin(a)))
            a += np.radians(26)
            p.aim(f"lowerarm_{n}", (-0.02 * s, -np.cos(a), np.sin(a)))
            p.aim(f"hand_{n}", (-0.06 * s, -np.cos(a), np.sin(a)))
        return p
    return pose


def seated(rig, height=0.48, back=0.0):
    """On something `height` above the ground, the hands on the thighs."""
    def pose(t):
        p = Pose(rig)
        breath = np.sin(2 * np.pi * t)
        hips = rest_of(rig, "pelvis")
        p.moved = np.array([0, height + 0.10 - hips[1], back])
        p.lean("pelvis", [1, 0, 0], -8)
        p.lean("spine_01", [1, 0, 0], 7)
        p.lean("spine_02", [1, 0, 0], 5 + 1.0 * breath)
        p.lean("head", [0, 1, 0], 16 * np.sin(2 * np.pi * t + 0.6))
        for n, s in SIDES:
            rest = rest_of(rig, f"foot_{n}")
            foot = np.array([0.14 * s, rest[1], back + 0.42 + 0.05 * s])
            p.reach(f"thigh_{n}", f"calf_{n}", f"foot_{n}", foot, (0.12 * s, 1, 0.6))
            flat(p, n, yaw=8 * s)
            knee = p.at(f"calf_{n}")
            p.reach(f"upperarm_{n}", f"lowerarm_{n}", f"hand_{n}", knee + [0.01 * s, 0.115, -0.13], (0.8 * s, -0.7, -0.6))
            p.aim(f"hand_{n}", (-0.12 * s, -0.16, 1))
        return p
    return pose


def squat(rig, hands, down, lean=30, spread=0.05, held=1.0):
    """Down on both knees' bend, both hands at `hands` (of the left one)."""
    def pose(t):
        p = Pose(rig)
        breath = np.sin(2 * np.pi * t)
        p.moved = np.array([0, -down + 0.004 * breath, -0.10 - 0.2 * down])
        p.lean("pelvis", [1, 0, 0], lean * 0.55)
        p.lean("spine_01", [1, 0, 0], lean * 0.45)
        p.lean("spine_02", [1, 0, 0], lean * 0.4 + breath)
        p.lean("head", [1, 0, 0], -lean * 0.45)
        for n, s in SIDES:
            foot = rest_of(rig, f"foot_{n}") + [spread * s, 0.0, 0.10 if s > 0 else -0.12]
            raised = 0.0 if s > 0 else 0.10 * min(down / 0.35, 1)
            p.reach(f"thigh_{n}", f"calf_{n}", f"foot_{n}", foot + [0, raised, 0], (0.35 * s, 0.2, 1))
            flat(p, n, 260 * raised, 10 * s)
            if raised:
                p.lean(f"ball_{n}", [1, 0, 0], -220 * raised)
            hand = np.multiply(hands, (s * held, 1, 1)) + [0, 0.006 * breath, 0]
            p.reach(f"upperarm_{n}", f"lowerarm_{n}", f"hand_{n}", hand, (0.9 * s, -0.5, -0.5))
            p.aim(f"hand_{n}", (-0.15 * s, -0.5, 1))
        return p
    return pose


def reach_up(rig, hand):
    """The right hand up at `hand`, on the toes, the eyes on it."""
    stand = standing(rig)

    def pose(t):
        p = stand(t)
        p.moved = np.array([-0.03, 0.045, 0.02])
        p.lean("spine_01", [0, 0, 1], 4)
        p.lean("spine_02", [0, 0, 1], 6)
        p.lean("spine_02", [1, 0, 0], -7)
        p.lean("head", [1, 0, 0], -26)
        for n, s in SIDES:
            foot = rest_of(rig, f"foot_{n}") + [0, 0.055, 0.0]
            p.reach(f"thigh_{n}", f"calf_{n}", f"foot_{n}", foot, (0.1 * s, 0, 1))
            flat(p, n, 24)
            p.lean(f"ball_{n}", [1, 0, 0], -24)
        at = np.add(hand, (0.012 * np.sin(4 * np.pi * t), 0.012 * np.cos(4 * np.pi * t), 0))
        p.reach("upperarm_r", "lowerarm_r", "hand_r", at, (-1, -0.3, 0.2))
        p.aim("hand_r", (0.1, 0.9, 0.45))
        return p
    return pose


def warm_hands(rig, out=0.42, high=1.06):
    """Both palms towards a fire."""
    stand = standing(rig)

    def pose(t):
        p = stand(t)
        p.lean("spine_01", [1, 0, 0], 6)
        p.lean("spine_02", [1, 0, 0], 5)
        p.lean("head", [1, 0, 0], 10)
        for n, s in SIDES:
            hand = (0.13 * s, high + 0.012 * np.sin(2 * np.pi * t + s), out)
            p.reach(f"upperarm_{n}", f"lowerarm_{n}", f"hand_{n}", hand, (0.5 * s, -1, -0.4))
            p.aim(f"hand_{n}", (0.03 * s, 0.75, 0.6))
        return p
    return pose
