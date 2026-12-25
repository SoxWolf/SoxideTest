"""A robot on four legs: painted shells over a dark frame, knees that bend
back, round rubber feet. It looks along +Z and has clips to stand and to walk.
"""
import numpy as np

from .bodywork import Shell, bent, facing, grown, outline
from .creature import Rig
from .poses import SIDES, Pose
from .shapes import Mesh, along, turn
from .skin import join, meet

TALL = 0.60   # height of the hips when it stands
HIP = (0.115, TALL, 0.335)
OUT = 0.185   # how far from the middle the legs stand
LONG = 0.335  # of a thigh, and of a shin
FOOT = 0.034


def rounded(p, middle, half, r):
    """A box with round edges."""
    q = np.abs(p - np.asarray(middle, float)) - (np.asarray(half, float) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def capsule(p, a, b, ra, rb):
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = b - a
    t = np.clip((p - a) @ way / (way @ way), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * way, axis=-1) - ra - (rb - ra) * t


def hull(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    # Narrow at the bottom, with a chin that slopes back.
    body = rounded(p, (0, TALL + 0.035, 0), (0.128, 0.098, 0.455), 0.045)
    body = meet(body, (x - 0.128 + 0.45 * (TALL - y)) / 1.1, 0.02)
    body = meet(body, (z - 0.455 + 0.9 * (TALL + 0.01 - y)) / 1.35, 0.03)
    return meet(body, (-z - 0.455 + 0.7 * (TALL - 0.01 - y)) / 1.22, 0.03)


def body(rig):
    shell = Shell(hull, (-0.16, TALL - 0.12, -0.5), (0.16, TALL + 0.17, 0.5), 0.0085, "robot paint")
    top, sides = TALL + 0.13, lambda p: np.abs(p[:, 0]) > 0.06
    band = outline((-0.225, TALL - 0.09), (-0.20, TALL + 0.055), (0.20, TALL + 0.055), (0.225, TALL - 0.09), round=0.02)
    shell.paint("robot dark", "side", band, "sides", 0.2, sides)
    shell.line("gap", "side", band, "sides", 0.2, sides, 0.003)
    shell.paint("robot dark", "side", lambda z, y: y - (TALL - 0.035), "top", -2)
    face = outline((-0.10, TALL - 0.01), (-0.105, TALL + 0.09), (0.105, TALL + 0.09), (0.10, TALL - 0.01), round=0.025)
    shell.paint("trim", "front", grown(face, 0.006), "back", 0.4)
    shell.paint("window", "front", face, "back", 0.4)
    lid = outline((-0.075, -0.30), (0.075, -0.30), (0.075, 0.24), (-0.075, 0.24), round=0.03)
    shell.line("gap", "top", lid, "top", 0.5, None, 0.0028)
    m = Mesh()
    shell.into(m)

    ahead = lambda x, y: shell.touch((x, y, 0.7), (0, 0, -1))
    spin = facing((0, 0, 1))
    for s in (-1, 1):
        at = ahead(0.058 * s, TALL + 0.043)
        m.lathe("alloy", [(0.017, -0.01), (0.0235, -0.01), (0.0245, 0.006), (0.021, 0.009), (0.019, 0.004)], at, 28, spin, crease=50)
        m.lathe("robot eye", [(0.019, 0.003)] + [(0.019 * np.cos(a), 0.003 + 0.007 * np.sin(a)) for a in np.linspace(0.2, 1.57, 6)], at, 28, spin, crease=80)
    for x in np.linspace(-0.020, 0.020, 3):
        m.lathe("chrome", [(0.0, 0.004), (0.0045, 0.004), (0.006, 0.0)], ahead(x, TALL + 0.046), 12, spin)
    m.box("robot light", ahead(0, TALL + 0.079) - [0, 0, 0.001], (0.13, 0.006, 0.008), None, 0.002)

    # Rails to carry things on, a handle behind, and what it senses with.
    for s in (-1, 1):
        m.tube("frame metal", bent([(0.092 * s, top - 0.008, -0.33), (0.092 * s, top + 0.024, -0.31), (0.092 * s, top + 0.024, 0.20), (0.092 * s, top - 0.008, 0.22)]), 0.0075, 10)
        for z in np.linspace(-0.27, 0.16, 4):
            m.lathe("iron dark", [(0.011, -0.008), (0.011, 0.018), (0.0, 0.018)], (0.092 * s, top, z), 10)
        m.box("robot light", (0.1295 * s, TALL + 0.086, 0.0), (0.004, 0.008, 0.20), None, 0.0015)
    m.tube("robot dark", bent([(-0.075, TALL + 0.05, -0.445), (-0.075, TALL + 0.07, -0.505), (0.075, TALL + 0.07, -0.505), (0.075, TALL + 0.05, -0.445)]), 0.011, 12)
    m.lathe("robot dark", [(0.052, -0.006), (0.050, 0.012), (0.041, 0.020), (0.0, 0.020)], (0, top, 0.315), 36, None, 40)
    m.lathe("window", [(0.038, 0.018), (0.038, 0.046)], (0, top, 0.315), 36)
    m.lathe("robot paint", [(0.041, 0.044), (0.042, 0.054), (0.034, 0.062), (0.0, 0.063)], (0, top, 0.315), 36, None, 40)
    m.tube("rubber", bent([(-0.05, top - 0.004, -0.335), (-0.05, top + 0.05, -0.37), (-0.045, top + 0.21, -0.385)]), 0.004, 8)
    m.lathe("robot light", [(0.0, 0.012), (0.007, 0.006), (0.007, -0.006), (0.0, -0.01)], (-0.045, top + 0.215, -0.385), 12)
    m.box("robot dark", (0.0, top + 0.003, -0.06), (0.11, 0.012, 0.24), None, 0.004)
    for z in np.linspace(-0.15, 0.03, 7):
        m.box("frame metal", (0.0, top + 0.012, z), (0.096, 0.010, 0.008), None, 0.003)
    rig.put(None, m, "trunk")


def motor(m, at, way, r, long, cap="robot paint"):
    """A round drive with ribs to cool it."""
    spin = facing(way)
    m.lathe("robot dark", [(0, -long), (r * 0.9, -long), (r, -long + 0.008), (r, 0.0), (r * 0.93, 0.006), (0, 0.006)], at, 40, spin, 40)
    for k in np.linspace(0.25, 0.75, 4):
        m.lathe("frame metal", [(r, -long * k - 0.003), (r + 0.004, -long * k - 0.002), (r + 0.004, -long * k + 0.002), (r, -long * k + 0.003)], at, 40, spin, 30)
    m.lathe(cap, [(r * 0.86, 0.004), (r * 0.84, 0.013), (r * 0.60, 0.018), (0, 0.018)], at, 40, spin, 30)
    m.lathe("gap", [(r * 0.30, 0.0181), (r * 0.30, 0.0186), (0, 0.0186)], at, 24, spin, 30)
    for a in np.arange(6) * np.pi / 3:
        off = spin @ np.array([np.cos(a), 0, np.sin(a)]) * r * 0.66
        m.lathe("chrome", [(0.0045, 0.014), (0.0045, 0.0195), (0, 0.0195)], np.asarray(at) + off, 8, spin, 30)


def leg(rig, n, s, z, name):
    """`z`: 1 for a front leg, -1 for a hind one."""
    x, y, along_z = HIP
    hip, at = np.array([x * s, y, along_z * z]), np.array([OUT * s, y, along_z * z])
    drop = np.array([0, -TALL + FOOT, 0])
    half = np.linalg.norm(drop) / 2
    knee = at + drop / 2 + np.array([0, 0, -np.sqrt(LONG**2 - half**2)])
    foot = at + drop
    rig.bone(f"{name}_hip_{n}", "trunk", hip, at)
    rig.bone(f"{name}_thigh_{n}", f"{name}_hip_{n}", at, knee)
    rig.bone(f"{name}_shin_{n}", f"{name}_thigh_{n}", knee, foot)
    rig.bone(f"{name}_foot_{n}", f"{name}_shin_{n}", foot, foot - [0, FOOT, 0])

    m = Mesh()
    m.lathe("robot dark", [(0, -0.075), (0.050, -0.075), (0.056, -0.066), (0.056, 0.055), (0.050, 0.064), (0, 0.064)], hip + [0.012 * s, 0, 0], 40, facing((0, 0, z)), 40)
    m.lathe("robot paint", [(0.045, 0.062), (0.043, 0.072), (0, 0.074)], hip + [0.012 * s, 0, 0], 32, facing((0, 0, z)), 30)
    rig.put(None, m, f"{name}_hip_{n}")

    way = (knee - at) / LONG
    m = Mesh()
    motor(m, at + [0.040 * s, 0, 0], (s, 0, 0), 0.062, 0.072)
    side = np.array([s, 0, 0])
    # A flat shell that narrows to the knee, hollowed in its middle.
    front = np.cross(way, side)

    def thigh(p):
        q = p.copy()
        q[..., 0] = at[0] + (p[..., 0] - at[0] - 0.008 * s) * 1.45
        shape = capsule(q, at + way * 0.02, knee - way * 0.015, 0.058, 0.040) / 1.2
        return shape

    low, high = np.minimum(at, knee) - 0.09, np.maximum(at, knee) + 0.09
    shell = Shell(thigh, low, high, 0.0075, "robot paint")
    line = lambda a, b, r: (lambda zz, yy: capsule(np.stack([0 * zz, yy, zz], -1), a * [0, 1, 1], b * [0, 1, 1], r, r * 0.8))
    outside = lambda p: (p[:, 0] - at[0]) * s > 0
    shell.paint("robot dark", "side", line(at + way * 0.115, knee - way * 0.075, 0.020), "sides", 0.5, outside)
    shell.paint("robot dark", "top", lambda xx, zz: (xx - at[0]) * s + 0.012, "top", -2)
    shell.into(m)
    motor(m, knee + [0.034 * s, 0, 0], (s, 0, 0), 0.040, 0.066)
    m.beam("frame metal", at + way * 0.05 - side * 0.034 + front * 0.012, knee - way * 0.02 - side * 0.030 + front * 0.012, 0.010, 0.016)
    rig.put(None, m, f"{name}_thigh_{n}")

    way = (foot - knee) / LONG
    m = Mesh()

    def shin(p):
        shape = capsule(p, knee, foot, 0.024, 0.0165)
        return join(shape, capsule(p, knee, knee + way * 0.10 + np.array([0, 0, -0.010]), 0.026, 0.018), 0.02)

    shell = Shell(shin, np.minimum(foot, knee) - 0.05, np.maximum(foot, knee) + 0.05, 0.006, "robot dark")
    shell.into(m)
    m.lathe("robot paint", [(0.0215, -0.030), (0.0235, -0.026), (0.0225, 0.026), (0.0205, 0.030)], knee + way * 0.19, 24, facing(way), 30)
    m.lathe("rubber", [(0.019, -0.055), (0.0235, -0.050), (0.0235, -0.043), (0.0205, -0.040), (0.0205, -0.034), (0.0245, -0.031), (0.0245, -0.024), (0.021, -0.02)], foot, 24, facing(way), 30)
    rig.put(None, m, f"{name}_shin_{n}")

    m = Mesh()
    ball = [(FOOT * np.sin(a) * (1 + 0.012 * (k % 2)), -FOOT * np.cos(a)) for k, a in enumerate(np.linspace(0, np.pi * 0.86, 22))]
    m.lathe("rubber", ball, foot, 32, None, 60)
    rig.put(None, m, f"{name}_foot_{n}")


LEGS = [("fore", 1), ("hind", -1)]
WALK = {("fore", "l"): 0.0, ("hind", "r"): 0.25, ("fore", "r"): 0.5, ("hind", "l"): 0.75}
TROT = {("fore", "l"): 0.0, ("hind", "r"): 0.0, ("fore", "r"): 0.5, ("hind", "l"): 0.5}


def clips(rig):
    def step(t, beats, holds, stride, lift, bounce, sway):
        p, a = Pose(rig), 2 * np.pi * t
        p.moved = np.array([sway * np.sin(a), bounce * np.cos(2 * a) - 0.012, 0])
        p.lean("trunk", (0, 0, 1), -40 * sway * np.sin(a))
        for (name, n), late in beats.items():
            at = (t + late) % 1
            swing = np.clip((at - holds) / (1 - holds), 0, 1)
            along_z = 0.5 - at / holds if at < holds else -0.5 + (1 - np.cos(np.pi * swing)) / 2
            foot = rig.ends[f"{name}_foot_{n}"][0] + (0, lift * np.sin(np.pi * swing) ** 1.3, along_z * stride)
            p.reach(f"{name}_thigh_{n}", f"{name}_shin_{n}", f"{name}_foot_{n}", foot, (0, 0, -1))
        return p

    def stand(t):
        p, a = Pose(rig), 2 * np.pi * t
        p.moved = np.array([0, 0.004 * np.sin(a) - 0.006, 0])
        for name, _ in LEGS:
            for n, _ in SIDES:
                p.reach(f"{name}_thigh_{n}", f"{name}_shin_{n}", f"{name}_foot_{n}", rig.ends[f"{name}_foot_{n}"][0], (0, 0, -1))
        return p

    rig.clip("stand", 4.0, stand, 17)
    rig.clip("walk", 0.95, lambda t: step(t, WALK, 0.70, 0.36, 0.085, 0.004, 0.012), 33)
    rig.clip("trot", 0.52, lambda t: step(t, TROT, 0.54, 0.40, 0.095, 0.010, 0.0), 33)


def robot():
    rig = Rig("robot")
    rig.bone("trunk", None, (0, TALL + 0.03, 0), (0, TALL + 0.03, 0.4))
    put = rig.put

    def each(_, mesh, bone):
        """Every material of a mesh, not one for all."""
        for material, part in mesh.parts.items():
            one = Mesh()
            one.parts = {material: part}
            put(material, one, bone)
    rig.put = each
    body(rig)
    for name, z in LEGS:
        for n, s in SIDES:
            leg(rig, n, s, z, name)
    del rig.put
    clips(rig)
    return rig
