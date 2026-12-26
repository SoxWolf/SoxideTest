"""A horse and a Highland cow, bare: their mane, tail and coat are strands of
hair the engine grows (`.soxhair`). They look along +Z, their feet at y = 0,
and walk, gallop and graze like the other `grazers`. Metres."""
import numpy as np

from . import grazers
from .poses import SIDES, Pose
from .scene import material
from .shapes import Mesh, unit
from .wildlife import eyes

HORSE = dict(neck=((0, 1.16, 0.50), (0, 1.60, 0.84)), head=(0, 1.23, 1.21), body=0.30, hump=0.05, legs=1.08,
             face=(0.118, 0.112, 0.080, 0.064), throat=0.150, forehead=0.80, eye=0.076)
COW = dict(neck=((0, 1.14, 0.54), (0, 1.18, 0.92)), head=(0, 0.90, 1.22), body=0.37, hump=0.05, legs=1.35, stance=0.185,
           face=(0.130, 0.115, 0.098, 0.088), throat=0.180, forehead=1.05, nose=1.12, eye=0.108)


def horse():
    rig = grazers.grazer("horse", 1, 0.024, HORSE)
    nostrils(rig, HORSE, 0.036, 0.041, 0.013)
    rig.clip("stand", 9.0, stand(rig, 9), 73)
    return rig


def cow():
    rig = grazers.grazer("cow", 1, 0.026, COW)
    horns(rig, np.array(COW["neck"][1], float))
    nostrils(rig, COW, 0.070, 0.044, 0.017)
    rig.clip("stand", 11.0, stand(rig, 5), 89)
    return rig


def stand(rig, looks):
    """At rest: breathing, a look around of `looks` degrees, a flick of an ear
    and of the tail, a shake of the head now and then."""
    def pose(t):
        p, a = Pose(rig), 2 * np.pi * t
        shake = np.exp(-((t - 0.62) / 0.045) ** 2)
        p.lean("neck", (0, 1, 0), looks * np.sin(a) + 5 * shake * np.sin(26 * a))
        p.lean("neck", (1, 0, 0), 3 * np.sin(2 * a + 0.7))
        p.lean("head", (0, 0, 1), 13 * shake * np.sin(26 * a + 0.8))
        p.lean("chest", (1, 0, 0), 0.35 * np.sin(6 * a))
        p.lean("tail", (0, 0, 1), 5 * np.sin(2 * a) + 24 * np.exp(-((t - 0.3) / 0.05) ** 2) * np.sin(12 * a))
        for n, s in SIDES:
            p.lean(f"ear_{n}", (0, 0, 1), 16 * s * max(np.sin(5 * a + s), 0) ** 4)
        return p
    return pose


def nostrils(rig, look, ahead, apart, r):
    poll, nose = np.array(look["neck"][1], float), np.array(look["head"], float)
    eyes(rig, "head", nose + unit(nose - poll) * ahead + (apart, 0.012, 0.0), r, "nostril")


def horns(rig, poll):
    """Long ones, out and then up, dark at the tips."""
    pale, dark = Mesh(), Mesh()
    for _, s in SIDES:
        path = [poll + np.multiply(p, (s, 1, 1)) for p in
                [(0.05, 0.085, 0.01), (0.17, 0.100, 0.03), (0.31, 0.098, 0.075), (0.43, 0.130, 0.110), (0.51, 0.210, 0.115), (0.55, 0.310, 0.095), (0.565, 0.395, 0.065)]]
        pale.tube("pale horn", path[:6], [0.040, 0.037, 0.033, 0.028, 0.022, 0.0135], 12)
        dark.tube("horn tip", path[5:], [0.0135, 0.002], 12)
    rig.put("pale horn", pale, "head")
    rig.put("horn tip", dark, "head")


def chestnut(x, y, z, view, step, nape, poll, nose):
    """Red brown, paler below, a star on the forehead and white socks."""
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float))
    x = np.broadcast_to(x, y.shape)
    base = np.broadcast_to([0.29, 0.145, 0.070], (*y.shape, 3))
    belly = (1 - step(y, 0.72, 0.95)) * step(y, 0.60, 0.72)
    legs = 1 - step(y, 0.45, 0.75)
    socks = 1 - step(y, 0.27, 0.31)
    hoof = 1 - step(y, 0.060, 0.075)
    star = (view == 2) * (1 - step(np.hypot(x, (y - 1.56) * 0.7), 0.022, 0.034))
    muzzle = step(z, nose[2] - 0.055, nose[2] + 0.02) if view != 2 else 1 - step(y, 1.16, 1.24)
    return grazers.mix(base, (belly * 0.45, (0.46, 0.27, 0.15)), (legs * 0.5, (0.21, 0.095, 0.045)), (socks, (0.74, 0.70, 0.62)),
                       (star, (0.80, 0.76, 0.70)), (muzzle * 0.75, (0.20, 0.125, 0.095)), (hoof, (0.115, 0.095, 0.075)))


def ginger(x, y, z, view, step, nape, poll, nose):
    """All of one red, a pink nose."""
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float))
    base = np.broadcast_to([0.37, 0.195, 0.070], (*y.shape, 3))
    belly = 1 - step(y, 0.62, 0.95)
    muzzle = step(z, nose[2] - 0.02, nose[2] + 0.02) if view != 2 else (1 - step(y, 0.90, 0.94)) * step(y, 0.76, 0.80)
    hoof = 1 - step(y, 0.055, 0.075)
    return grazers.mix(base, (belly * 0.5, (0.25, 0.120, 0.045)), (muzzle * 0.9, (0.52, 0.31, 0.25)), (hoof, (0.07, 0.055, 0.045)))


def looks(contents):
    grazers.coat(contents, "horse", 1024, HORSE, chestnut)
    grazers.coat(contents, "cow", 1024, COW, ginger)
    make = lambda name, color, rough: material(contents / "materials", name, color, rough=rough)
    make("nostril", (0.045, 0.025, 0.02), 0.7)
    make("pale horn", (0.56, 0.46, 0.33), 0.42)
    make("horn tip", (0.07, 0.055, 0.045), 0.35)
