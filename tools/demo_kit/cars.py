"""A small racing coupe of the sixties, a beach buggy and a kart.

They look along -Z. Where the wheels sit is what the entity files say; bodies
leave room for them to move.
"""
import numpy as np

from .bodywork import (Shell, around_wheel, below, bent, curve, digits, facing, grown, knobs, lamp, mirrored, new, outline, oval, rim, seat,
                       steering_wheel, stroke, tube_frame, tyre)
from .shapes import turn, unit
from .skin import join, meet, without


# --- The coupe ----------------------------------------------------------------

COUPE_AXLES = (-1.30, 1.32)


def coupe_field(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    top = curve((-2.08, -0.02), (-1.98, 0.09), (-1.75, 0.175), (-1.3, 0.245), (-0.75, 0.31), (0.2, 0.36), (1.1, 0.36), (1.6, 0.315), (1.9, 0.235), (2.04, 0.13))
    wide = curve((-2.08, 0.42), (-1.98, 0.60), (-1.7, 0.725), (-1.2, 0.775), (-0.4, 0.78), (0.5, 0.785), (1.2, 0.80), (1.7, 0.745), (1.95, 0.64), (2.06, 0.50))
    hull = meet(below(top, z, y + 0.07 * x * x), below(wide, z, x + 0.45 * (y - 0.02) ** 2), 0.16)
    hull = meet(hull, np.maximum(-2.06 - z, z - 2.05) + 0.10 * (y - 0.02) ** 2 + 0.10 * x * x, 0.14)
    hull = meet(hull, -0.35 - y, 0.10)

    def swell(z0, y0, r0, z1, y1, r1, x0, x1):
        t = np.clip((z - z0) / (z1 - z0), 0, 1)
        return np.sqrt((x - x0 - (x1 - x0) * t) ** 2 + (y - y0 - (y1 - y0) * t) ** 2 + (z - z0 - (z1 - z0) * t) ** 2) - (r0 + (r1 - r0) * t)

    # Wings over the front wheels end in the lamps; haunches over the rear ones.
    hull = join(hull, swell(-1.86, 0.045, 0.145, -0.55, 0.20, 0.10, 0.575, 0.62), 0.16)
    hull = join(hull, swell(0.75, 0.20, 0.10, 1.40, 0.215, 0.135, 0.66, 0.65), 0.16)
    hull = join(hull, swell(1.40, 0.215, 0.135, 1.86, 0.14, 0.12, 0.65, 0.56), 0.16)
    roof = curve((-0.86, 0.20), (-0.66, 0.335), (-0.40, 0.505), (-0.14, 0.655), (0.10, 0.715), (0.35, 0.725), (0.70, 0.68), (1.10, 0.565), (1.50, 0.41), (1.80, 0.27))
    broad = curve((-0.86, 0.56), (-0.4, 0.665), (0.2, 0.69), (0.8, 0.665), (1.4, 0.56), (1.8, 0.42))
    cabin = meet(below(roof, z, y + 0.10 * x * x), (x + 0.50 * (y - 0.32) - broad(z)) / 1.12, 0.13)
    cabin = meet(cabin, np.maximum(np.maximum(0.16 - y, -0.80 - z), z - 1.74), 0.04)
    body = join(hull, cabin, 0.07)
    for axle in COUPE_AXLES:
        near = around_wheel(p, axle, -0.21, 0.395)
        lip = np.maximum(np.maximum(near - 0.045, x - 0.85), np.maximum(0.55 - x, -0.33 - y))
        body = join(body, lip, 0.07)
        body = without(body, np.maximum(near, 0.50 - x), 0.035)
    return body


SIDE_GLASS = outline((-0.44, 0.375), (-0.13, 0.615), (0.12, 0.655), (0.40, 0.655), (0.66, 0.615), (0.98, 0.475), (1.06, 0.395), (0.9, 0.375), round=0.03)
DOOR = outline((-0.47, 0.345), (-0.50, -0.02), (-0.44, -0.235), (0.42, -0.235), (0.52, -0.05), (0.52, 0.30), (0.47, 0.345), round=0.05)
BONNET = outline((-0.50, -0.80), (-0.42, -1.55), (-0.24, -1.84), (0.24, -1.84), (0.42, -1.55), (0.50, -0.80), round=0.09)
BOOT = outline((-0.36, 1.58), (-0.40, 1.80), (-0.30, 1.96), (0.30, 1.96), (0.40, 1.80), (0.36, 1.58), round=0.05)


def coupe(number, stripe="paint stripe", board="paint board", ink="paint ink"):
    shell = Shell(coupe_field, (-0.95, -0.5, -2.2), (0.95, 0.85, 2.2), 0.024)
    outer = lambda p: np.abs(p[:, 0]) > 0.5
    # Stripes from nose to tail, then what lies over them.
    for x in (-0.145, 0.145):
        band = lambda a, b, x=x: np.abs(a - x) - 0.075
        shell.paint(stripe, "top", band, "top", 0.3)
        ahead = lambda a, b, x=x: np.maximum(np.abs(a - x) - 0.075, -0.17 - b)
        behind = lambda a, b, x=x: np.maximum(np.abs(a - x) - 0.075, 0.075 - b)
        shell.paint(stripe, "front", ahead, "front", 0.5)
        shell.paint(stripe, "front", behind, "back", 0.5)
    for way in ("left", "right"):
        shell.paint(board, "side", oval((0.02, 0.055), 0.215, 0.215), way, 0.5, outer)
        shell.paint(ink, "side", digits(number, (0.02, 0.055), 0.24, mirrored=way == "right"), way, 0.5, outer)
    shell.line("gap", "side", DOOR, "sides", 0.25, outer)
    shell.line("gap", "top", BONNET, "top", 0.3, lambda p: p[:, 1] < 0.36)
    shell.line("gap", "top", BOOT, "top", 0.2)
    shell.paint("trim", "side", lambda z, y: y + 0.285, "sides", 0.1)

    front, rear = lambda p: p[:, 2] < 0.05, lambda p: p[:, 2] > 0.45
    wind = outline((-0.50, 0.375), (-0.40, 0.655), (0.40, 0.655), (0.50, 0.375), round=0.05)
    back = outline((-0.42, 0.405), (-0.40, 0.625), (0.40, 0.625), (0.42, 0.405), round=0.05)
    for material, by in (("chrome", 0.012), ("trim", 0.004), ("window", -0.006)):
        shell.paint(material, "side", grown(SIDE_GLASS, by), "sides", 0.55, lambda p: p[:, 1] > 0.34)
        shell.paint(material, "front", grown(wind, by), "front", 0.2, front)
        shell.paint(material, "front", grown(back, by), "back", 0.1, rear)
    # The post between door window and quarter light.
    shell.paint("trim", "side", stroke([(0.50, 0.38), (0.47, 0.66)], 0.016), "sides", 0.55, lambda p: p[:, 1] > 0.38)
    mouth = oval((0, -0.055), 0.33, 0.085)
    shell.paint("chrome", "front", grown(mouth, 0.016), "front", 0.3)
    shell.paint("gap", "front", mouth, "front", 0.3)
    m = new()
    shell.into(m)

    for y in (-0.105, -0.075, -0.045, -0.015, 0.015):
        half = 0.32 * np.sqrt(max(0, 1 - ((y + 0.055) / 0.085) ** 2))
        m.tube("chrome", [shell.touch((x, y, -2.4), (0, 0, 1)) + [0, 0, 0.002] for x in np.linspace(-half, half, 13)], 0.006, 6)
    for s in (-1, 1):
        lamp(m, shell.touch((s * 0.575, 0.065, -2.4), (0, 0, 1)) + [0, 0, 0.006], (s * 0.10, 0.10, -1), 0.100, deep=0.09)
        lamp(m, shell.touch((s * 0.27, -0.21, -2.4), (0, 0, 1)) + [0, 0, -0.06], (0, 0, -1), 0.066, "lamp yellow", 0.09)
        spot = shell.touch((s * 0.62, -0.065, -2.4), (0, 0, 1))
        lamp(m, spot, (s * 0.35, 0, -1), 0.028, "amber", 0.03)
        for k, (x, glass) in enumerate(((0.53, "tail lamp"), (0.43, "amber"))):
            lamp(m, shell.touch((s * x, 0.085, 2.4), (0, 0, -1)), (s * 0.12, 0.05, 1), 0.043 if k == 0 else 0.034, glass, 0.03)
        # Bumpers in halves, with a horn of rubber each.
        for z, way in ((-2.4, 1), (2.4, -1)):
            line = [shell.touch((s * x, -0.185, z), (0, 0, way)) + [0, 0, -way * 0.035] for x in (0.40, 0.48, 0.56, 0.62)]
            end = shell.touch((s * 1.2, -0.185, -way * 1.86), (-s, 0, 0)) + [s * 0.02, 0, 0]
            m.tube("chrome", bent([*line, end]), 0.022, 12)
        # Mirror, handle, sill.
        foot = shell.touch((s * 1.2, 0.335, -0.40), (-s, 0, 0))
        m.tube("chrome", bent([foot, foot + [s * 0.05, 0.05, 0], foot + [s * 0.085, 0.085, 0.0]]), 0.007, 8)
        m.lathe("chrome", [(0.0, -0.045), (0.022, -0.040), (0.040, -0.022), (0.049, 0.0), (0.047, 0.006)], foot + [s * 0.10, 0.105, 0.0], 24, facing((0, 0, 1)), crease=70)
        m.lathe("mirror", [(0.047, 0.006), (0.0, 0.006)], foot + [s * 0.10, 0.105, 0.0], 24, facing((0, 0, 1)))
        a, b = (shell.touch((s * 1.2, 0.235, z), (-s, 0, 0)) for z in (0.30, 0.43))
        m.tube("chrome", bent([a, a + [s * 0.024, 0, 0.01], b + [s * 0.024, 0, -0.01], b]), 0.008, 8)
        # Wipers.
        a, b = (shell.touch((x, y, -2.0), (0, -0.25, 1)) + [0, 0.012, -0.012] for x, y in ((s * 0.10 - 0.12, 0.80), (s * 0.10 + 0.24, 0.92)))
        m.tube("trim", [a, b], 0.006, 6)
        m.lathe("chrome", [(0.030, 0.0), (0.034, 0.0), (0.034, 0.16), (0.026, 0.16), (0.026, 0.0)], np.array([s * 0.10 + 0.22, -0.30, 1.92]), 20, facing((0, -0.05, 1)))
    cap = shell.touch((-0.60, 1.0, 0.98), (0.15, -1, 0))
    m.lathe("chrome", [(0.0, -0.02), (0.05, -0.02), (0.052, 0.012), (0.043, 0.022), (0.0, 0.026)], cap, 24, facing((-0.5, 0.85, 0)))
    m.box("paint board", shell.touch((0, -0.02, 2.4), (0, 0, -1)) + [0, 0, 0.012], (0.36, 0.10, 0.012), bevel=0.004)
    # Leather straps over the bonnet.
    for s in (-1, 1):
        a = [shell.touch((s * 0.33, 1.0, z), (0, -1, 0)) + [0, 0.004, 0] for z in np.linspace(-1.62, -1.90, 7)]
        m.grid("leather", [[p + [-0.014, 0, 0], p + [0.014, 0, 0]] for p in a], [[(0, 0), (0.03, 0)]] * 7, normals=[[(0, 1, 0)] * 2] * 7, flip=True)
    return m


def coupe_wheel():
    m = new()
    tyre(m, 0.34, 0.22, 0.215)
    rim(m, 0.205, 0.215, 8, dish=0.30)
    return m


# --- The buggy ------------------------------------------------------------------

BUGGY_AXLES = (-1.15, 1.20)


def buggy_field(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    top = curve((-1.80, 0.16), (-1.62, 0.31), (-1.2, 0.42), (-0.75, 0.47), (-0.45, 0.47), (0.1, 0.42), (0.7, 0.45), (1.0, 0.50), (1.35, 0.46), (1.6, 0.40))
    wide = curve((-1.80, 0.30), (-1.6, 0.42), (-1.1, 0.48), (-0.6, 0.62), (0.0, 0.68), (0.6, 0.66), (1.1, 0.52), (1.6, 0.46))
    tub = meet(below(top, z, y + 0.10 * x * x), below(wide, z, x + 0.30 * (y - 0.2) ** 2), 0.12)
    tub = meet(tub, np.maximum(-1.76 - z, z - 1.28), 0.10)
    tub = meet(tub, -0.20 - y, 0.08)
    # Wings like waves over the wheels, open below.
    for axle, r in ((BUGGY_AXLES[0], 0.56), (BUGGY_AXLES[1], 0.60)):
        ring = around_wheel(p, axle, -0.08, r)
        crown = r + 0.022 * np.cos(np.clip((x - 0.76) / 0.32, -1, 1) * np.pi / 2)
        ring = np.abs(np.hypot(z - axle, y + 0.08) - crown) - 0.022
        wing = meet(meet(ring, np.maximum(x - 1.03, 0.36 - x), 0.03), (0.06 - y), 0.05)
        tub = join(tub, wing, 0.10)
    # Bulge for the lamps, and the open seats.
    cockpit = meet(meet(np.maximum(-0.42 - z, z - 0.72), x - 0.555, 0.18), 0.0 - y, 0.12)
    lowered = np.maximum(np.maximum(np.abs(z - 0.16) - 0.34, 0.28 - y + 0.5 * (z - 0.16) ** 2), 0.4 - x)
    tub = without(tub, cockpit, 0.045)
    return without(tub, lowered, 0.06)


def buggy():
    shell = Shell(buggy_field, (-1.1, -0.35, -1.9), (1.1, 0.75, 2.0), 0.024)
    shell.paint("paint stripe", "top", lambda x, z: np.abs(x) - 0.16, "top", 0.2, lambda p: p[:, 2] < -0.42)
    shell.paint("paint", "top", lambda x, z: np.abs(x) - 0.115, "top", 0.2, lambda p: p[:, 2] < -0.42)
    shell.paint("paint stripe", "top", lambda x, z: np.abs(x) - 0.085, "top", 0.2, lambda p: p[:, 2] < -0.42)
    shell.line("gap", "top", outline((-0.36, -0.75), (-0.32, -1.45), (0.32, -1.45), (0.36, -0.75), round=0.07), "top", 0.3)
    m = new()
    shell.into(m)
    m.box("iron dark", (0, -0.13, 0.15), (1.0, 0.06, 1.0), bevel=0.01)
    for x in (-0.29, 0.29):
        seat(m, (x, 0.0, 0.28), 0.44, 0.60, 16)
    # Dash, wheel, screen.
    m.box("leather", (0, 0.40, -0.40), (1.02, 0.13, 0.10), turn(-12, "x"), 0.03)
    for x in (-0.38, -0.20, 0.0, 0.12):
        lamp(m, (x, 0.415, -0.342), (0, 0.2, 1), 0.040 if x < -0.1 else 0.028, "dial", 0.01)
    way = unit((0, 0.45, 1))
    m.tube("iron dark", [(-0.29, 0.36, -0.36), np.array([-0.29, 0.47, -0.12])], 0.018, 10)
    steering_wheel(m, (-0.29, 0.49, -0.09), way, 0.175)
    frame = [(-0.60, 0.44, -0.50), (-0.53, 0.86, -0.28), (0.53, 0.86, -0.28), (0.60, 0.44, -0.50)]
    m.tube("chrome", frame, 0.016, 10)
    m.tube("chrome", [frame[0], frame[3]], 0.012, 10)
    n = unit(np.cross(np.subtract(frame[3], frame[0]), np.subtract(frame[1], frame[0])))
    m.polygon("screen", [np.array(c) for c in (frame[0], frame[3], frame[2], frame[1])], n * (1 if n[2] < 0 else -1))
    # Roll bar with lamps.
    bar = [(-0.60, 0.05, 0.62), (-0.60, 0.85, 0.60), (-0.50, 1.13, 0.58), (0.50, 1.13, 0.58), (0.60, 0.85, 0.60), (0.60, 0.05, 0.62)]
    tube_frame(m, "chrome", [bar, [(-0.46, 1.11, 0.60), (-0.42, 0.45, 1.18)], [(0.46, 1.11, 0.60), (0.42, 0.45, 1.18)]], 0.026)
    for x in (-0.36, -0.12, 0.12, 0.36):
        m.tube("iron dark", [(x, 1.13, 0.58), (x, 1.22, 0.56)], 0.012, 8)
        m.lathe("iron dark", [(0.0, -0.075), (0.04, -0.07), (0.078, -0.02), (0.08, 0.0)], (x, 1.255, 0.53), 24, facing((0, 0, -1)), crease=60)
        lamp(m, (x, 1.255, 0.53), (0, 0, -1), 0.072, "lamp yellow", 0.02)
    for s in (-1, 1):
        # Lamps on stalks before the screen's foot, like the eyes of a frog.
        at = np.array([s * 0.40, 0.42, -1.50])
        m.lathe("chrome", [(0.0, -0.13), (0.05, -0.12), (0.095, -0.05), (0.104, 0.0)], at, 32, facing((0, 0.03, -1)), crease=60)
        lamp(m, at, (0, 0.03, -1), 0.098, deep=0.02)
        lamp(m, (s * 0.80, 0.24, 1.80), (0, 0, 1), 0.042, "tail lamp", 0.10)
        lamp(m, (s * 0.68, 0.24, 1.79), (0, 0, 1), 0.034, "amber", 0.10)
        for z, y in ((BUGGY_AXLES[0], -0.13), (BUGGY_AXLES[1], -0.13)):
            m.tube("iron dark", [(s * 0.30, y + 0.02, z - 0.12), (s * 0.76, y, z)], 0.024, 10)
            m.tube("iron dark", [(s * 0.30, y + 0.02, z + 0.12), (s * 0.76, y, z)], 0.024, 10)
            spring(m, (s * 0.66, y + 0.02, z + 0.04), (s * 0.44, y + 0.36, z + 0.04))
        # Exhausts of the open engine.
        pipe = [(s * 0.30, 0.10, 1.40), (s * 0.44, 0.02, 1.52), (s * 0.34, 0.02, 1.70), (s * 0.20, 0.12, 1.78), (s * 0.16, 0.34, 1.84)]
        m.tube("chrome", bent(pipe), 0.028, 14)
        m.lathe("chrome", [(0.028, 0), (0.045, 0.03), (0.045, 0.24), (0.034, 0.27), (0.028, 0.27), (0.028, 0.1)], (s * 0.16, 0.34, 1.84), 24, facing((0, 1, 0.12)))
        m.tube("chrome", bent([(s * 0.62, -0.02, -1.93), (s * 0.40, 0.06, -1.96), (0, 0.06, -1.97)]), 0.022, 12)
        m.tube("chrome", [(s * 0.34, 0.06, -1.96), (s * 0.30, 0.08, -1.70)], 0.018, 10)
        m.tube("chrome", bent([(s * 0.62, -0.02, -1.93), (s * 0.40, 0.20, -1.95), (0, 0.23, -1.96)]), 0.018, 12)
    engine(m, (0, 0.10, 1.42))
    return m


def spring(m, a, b, r=0.045, turns=7):
    a, b = np.asarray(a, float), np.asarray(b, float)
    spin = facing(b - a)
    long = np.linalg.norm(b - a)
    t = np.linspace(0, 1, turns * 14 + 1)
    coil = a + (np.stack([r * np.cos(2 * np.pi * turns * t), 0.1 * long + 0.8 * long * t, r * np.sin(2 * np.pi * turns * t)], 1)) @ spin.T
    m.tube("paint spring", coil, 0.008, 8)
    m.tube("iron dark", [a, b], 0.018, 10)


def engine(m, at):
    """An air-cooled flat four with its fan and carburettors."""
    at = np.asarray(at, float)
    m.box("alloy", at + [0, 0, 0], (0.36, 0.30, 0.42), bevel=0.03)
    for s in (-1, 1):
        for z in (-0.11, 0.11):
            for k in range(6):
                m.box("alloy", at + [s * (0.20 + 0.026 * k), -0.03, z], (0.010, 0.19, 0.19), bevel=0.003)
        m.box("iron dark", at + [s * 0.37, -0.03, 0], (0.07, 0.15, 0.42), bevel=0.02)
        m.lathe("chrome", [(0.0, 0), (0.05, 0), (0.05, 0.05), (0.065, 0.06), (0.065, 0.13), (0.0, 0.14)], at + [s * 0.24, 0.14, 0.0], 24)
    m.lathe("alloy", [(0.0, -0.09), (0.15, -0.09), (0.165, -0.06), (0.165, 0.05), (0.15, 0.065), (0.13, 0.065), (0.12, 0.02), (0.0, 0.02)], at + [0, 0.27, 0.10], 36, facing((0, 0, 1)))
    for i in range(12):
        spin = turn(30 * i, "z")
        m.box("iron dark", at + [0, 0.27, 0.145] + spin @ np.array([0.075, 0, 0]), (0.09, 0.028, 0.006), spin @ turn(25, "x"), 0.002)
    m.lathe("chrome", [(0.0, 0.0), (0.05, 0.0), (0.05, 0.02), (0.0, 0.025)], at + [0, 0.27, 0.155], 24, facing((0, 0, 1)))
    m.lathe("rubber", [(0.085, 0.0), (0.095, 0.0), (0.095, 0.02), (0.085, 0.02)], at + [0, -0.02, 0.225], 28, facing((0, 0, 1)))
    m.lathe("alloy", [(0.0, 0.0), (0.085, 0.0), (0.085, 0.018), (0.0, 0.018)], at + [0, -0.02, 0.225], 28, facing((0, 0, 1)))


def buggy_wheel():
    m = new()
    tyre(m, 0.41, 0.30, 0.205, 0.30)
    knobs(m, 0.40, 0.30, 26)
    rim(m, 0.195, 0.29, 5, "chrome", dish=0.45, hub=0.36)
    return m


# --- The kart -------------------------------------------------------------------

def kart_field(p):
    """Nose, side pods and the shield before the wheel, in one."""
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    top = curve((-1.04, 0.02), (-0.98, 0.085), (-0.85, 0.125), (-0.70, 0.13))
    nose = meet(below(top, z, y + 0.10 * x * x), x + 0.55 * (z + 0.72) ** 2 - 0.46, 0.05)
    nose = meet(nose, np.maximum(-1.03 - z + 0.35 * x * x, z + 0.72), 0.04)
    nose = meet(nose, -0.065 - y, 0.03)
    high = curve((-0.40, 0.03), (-0.30, 0.10), (0.0, 0.145), (0.32, 0.15), (0.42, 0.12))
    pod = meet(below(high, z, y + 0.6 * np.clip(x - 0.52, 0, 1) ** 2), np.abs(x - 0.52 + 0.10 * np.clip(-z - 0.1, 0, 1)) - 0.105, 0.06)
    pod = meet(meet(pod, np.maximum(-0.39 - z, z - 0.42), 0.05), -0.07 - y, 0.03)
    return join(nose, pod, 0.01)


def shield_field(p):
    """The board with the number, before the wheel."""
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    lean = np.abs((z + 0.42) - 0.55 * (y - 0.12)) * 0.87 - 0.011
    return meet(lean, np.maximum(x - 0.15 + 0.10 * (y - 0.1), np.maximum(0.07 - y, y - 0.40)), 0.012)


def kart(number="27"):
    shell = Shell(kart_field, (-0.75, -0.12, -1.12), (0.75, 0.3, 0.5), 0.013)
    for way in ("left", "right"):
        shell.paint("paint stripe", "side", outline((-0.33, 0.005), (0.36, 0.045), (0.40, -0.02), (-0.30, -0.03), round=0.01), way, 0.5)
    shield = Shell(shield_field, (-0.2, 0.04, -0.5), (0.2, 0.43, -0.2), 0.006)
    shield.paint("paint board", "front", outline((-0.12, 0.17), (-0.10, 0.375), (0.10, 0.375), (0.12, 0.17), round=0.02), "front", 0.3)
    shield.paint("paint ink", "front", digits(number, (0, 0.275), 0.14, mirrored=True), "front", 0.3)
    shell.paint("paint stripe", "top", lambda x, z: np.abs(np.abs(x) - 0.17) - 0.035, "top", 0.3, lambda p: p[:, 2] < -0.7)
    m = new()
    shell.into(m)
    shield.into(m)
    rail = [(0.30, -0.045, -0.92), (0.33, -0.045, -0.55), (0.36, -0.045, -0.35), (0.33, -0.045, 0.25), (0.33, -0.045, 0.82)]
    for line in (rail, mirrored(rail)):
        m.tube("frame metal", bent(line), 0.016, 12)
    for z in (-0.90, -0.45, 0.12, 0.45, 0.80):
        m.tube("frame metal", [(-0.33, -0.045, z), (0.33, -0.045, z)], 0.015, 12)
    m.box("alloy", (0, -0.055, -0.44), (0.62, 0.006, 0.92), bevel=0.002)
    # Axles, hoops around the pods, bumper behind.
    m.tube("chrome", [(-0.56, 0.0, 0.62), (0.56, 0.0, 0.62)], 0.020, 14)
    for s in (-1, 1):
        m.tube("frame metal", [(s * 0.33, -0.03, -0.62), (s * 0.52, 0.0, -0.62)], 0.016, 12)
        m.tube("chrome", [(s * 0.50, 0.0, -0.66), (s * 0.06, 0.03, -0.62)], 0.008, 8)
        m.tube("frame metal", bent([(s * 0.33, -0.04, -0.25), (s * 0.50, -0.04, -0.24), (s * 0.53, -0.04, 0.0), (s * 0.50, -0.04, 0.28), (s * 0.33, -0.04, 0.30)]), 0.012, 10)
        m.box("iron dark", (s * 0.33, 0.0, 0.62), (0.03, 0.10, 0.08), bevel=0.01)
        # Pedals.
        m.tube("chrome", bent([(s * 0.19, -0.04, -0.64), (s * 0.19, 0.08, -0.66), (s * 0.12, 0.10, -0.66)]), 0.008, 8)
        m.box("iron dark", (s * 0.11, 0.10, -0.655), (0.08, 0.05, 0.012), turn(-15, "x"), 0.004)
    m.tube("chrome", bent([(-0.33, -0.03, 0.82), (-0.45, 0.02, 0.88), (0, 0.02, 0.90), (0.45, 0.02, 0.88), (0.33, -0.03, 0.82)]), 0.014, 12)
    m.tube("frame metal", [(0, -0.03, -0.60), (0, 0.34, -0.13)], 0.014, 12)
    steering_wheel(m, (0, 0.36, -0.10), unit((0, 0.78, 0.62)), 0.155)
    kart_seat(m)
    kart_engine(m)
    return m


def kart_seat(m):
    """A shell of resin, lined with cloth."""
    rows = []
    for t in np.linspace(0, 1, 15):
        # From the front edge of the cushion back and up.
        z, y = (0.02 + 0.30 * min(t / 0.42, 1), 0.02 - 0.05 * np.sin(np.pi * min(t / 0.42, 1)))
        if t > 0.42:
            u = (t - 0.42) / 0.58
            z, y = 0.32 + 0.19 * u, 0.02 + 0.56 * u + 0.02 * np.sin(np.pi * u)
        half, deep = 0.205 + 0.02 * np.sin(np.pi * t), 0.14 + 0.08 * np.sin(np.pi * np.clip(t * 1.2, 0, 1))
        out = unit((-0.95 if t > 0.42 else 0.0, 0.35 if t > 0.42 else 1.0)) if t != 0.42 else (-0.6, 0.8)
        rows.append([(half * np.sin(a) / np.sin(1.25), y + out[1] * deep * (1 - np.cos(a)), z + out[0] * deep * (1 - np.cos(a))) for a in np.linspace(-1.25, 1.25, 17)])
    rows = np.array(rows)
    uvs = [[(c * 0.03, r * 0.05) for c in range(17)] for r in range(15)]
    m.grid("resin", rows, uvs, flip=False)
    m.grid("resin", rows + [0, -0.008, 0.008], uvs, flip=True)
    rimline = np.concatenate([rows[0], rows[1:, -1], rows[-1][::-1][1:], rows[::-1, 0][1:]])
    m.tube("rubber", rimline + [0, -0.004, 0.004], 0.009, 8, False)


def kart_engine(m):
    at = np.array([0.40, 0.06, 0.50])
    m.box("alloy", at, (0.15, 0.15, 0.20), bevel=0.02)
    for k in range(7):
        m.box("alloy", at + [0, 0.095 + 0.020 * k, -0.03], (0.15, 0.010, 0.14), bevel=0.003)
    m.lathe("iron dark", [(0.0, 0.0), (0.022, 0.0), (0.022, 0.03), (0.0, 0.035)], at + [0, 0.235, -0.03], 16)
    m.lathe("alloy", [(0.0, -0.05), (0.05, -0.05), (0.055, 0.0), (0.05, 0.06), (0.0, 0.06)], at + [-0.09, 0.02, 0.05], 24, facing((-1, 0, 0)))
    pipe = [at + p for p in np.array([(0.0, 0.10, 0.06), (0.0, 0.10, 0.18), (-0.12, 0.10, 0.26), (-0.36, 0.10, 0.27), (-0.62, 0.09, 0.27)])]
    line = bent(pipe)
    m.tube("chrome", line, np.interp(np.linspace(0, 1, len(line)), [0, 0.25, 0.5, 0.8, 0.86, 1], [0.020, 0.022, 0.048, 0.048, 0.018, 0.018]), 20)
    m.lathe("rubber", [(0.0, 0.0), (0.035, 0.0), (0.04, 0.05), (0.03, 0.09), (0.0, 0.095)], at + [-0.02, 0.08, -0.17], 20, facing((0, 0.3, -1)))
    # Tank under the wheel.
    m.box("tank", (0, 0.0, -0.36), (0.19, 0.11, 0.16), bevel=0.03)
    m.lathe("gap", [(0.0, 0.0), (0.03, 0.0), (0.03, 0.022), (0.0, 0.022)], (0.04, 0.055, -0.36), 20)


def kart_wheel():
    m = new()
    tyre(m, 0.14, 0.18, 0.066, 0.12)
    rim(m, 0.060, 0.17, 3, dish=0.25, hub=0.42)
    return m
