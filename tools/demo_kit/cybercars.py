"""Cars of a city some decades from now: a wedge, a van, and one that flies.

They look along -Z; lamps are bars of light. Wheels sit where the coupe of
`cars.py` has them, a little further apart.
"""
import numpy as np

from .bodywork import Shell, around_wheel, below, new, outline, rim, stroke, tyre
from .shapes import turn
from .skin import join, meet, without

AXLES = (-1.42, 1.42)
WHEEL_Y = -0.21


def wedge_field(p, roof, belt, wide, sharp=0.035):
    """A body folded out of flat sheets: `roof` and `belt` are heights along
    Z, `wide` half the width at the belt."""
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    line = belt(z)
    side = np.maximum(x - wide(z) + 0.10 * np.maximum(line - y, 0), (x - wide(z) + 0.42 * (y - line)) / 1.08)
    hull = meet(below(roof, z, y + 0.02 * x * x), side, sharp)
    return hull


def straight(*points):
    """A line with corners through `(at, value)`."""
    at, value = np.array(points, float).T
    return lambda x: np.interp(x, at, value)


def arches(body, p, r, wide, y=WHEEL_Y, axles=AXLES):
    x = np.abs(p[..., 0])
    for axle in axles:
        near = around_wheel(p, axle, y, r)
        flat = np.maximum(np.abs(p[..., 2] - axle) - r * 0.92, p[..., 1] - y - r * 0.86)
        body = without(body, np.maximum(np.maximum(near - 0.02, flat), wide - x), 0.02)
    return body


# --- The wedge -------------------------------------------------------------------

ROOF = straight((-2.30, -0.02), (-2.18, 0.10), (-0.98, 0.30), (-0.08, 0.80), (0.42, 0.83), (2.10, 0.46), (2.26, 0.34))
BELT = straight((-2.30, 0.02), (-1.0, 0.19), (2.26, 0.27))
WIDE = straight((-2.30, 0.78), (-1.9, 0.92), (1.9, 0.95), (2.26, 0.86))


def wedge_shape(p):
    body = wedge_field(p, ROOF, BELT, WIDE)
    body = meet(body, np.maximum(np.maximum(-2.26 - p[..., 2] - 0.25 * (p[..., 1] - 0.02), p[..., 2] - 2.24 + 0.12 * p[..., 1]), -0.36 - p[..., 1]), 0.03)
    return arches(body, p, 0.42, 0.56)


def bars(shell, front, back, tall=0.018):
    """Lamps right across the nose and the tail."""
    for material, y, facing in (("glow white", front, "front"), ("glow red", back, "back")):
        shell.paint("gap", "front", lambda x, h: np.abs(h - y) - tall * 2.2, facing, 0.35)
        shell.paint(material, "front", lambda x, h: np.maximum(np.abs(h - y) - tall, 0.05 - np.abs(x)), facing, 0.35)


def wedge(paint="car paint"):
    shell = Shell(wedge_shape, (-1.05, -0.45, -2.4), (1.05, 0.95, 2.4), 0.046, paint)
    door = outline((-0.80, 0.22), (-0.92, -0.24), (0.62, -0.24), (0.66, 0.24), round=0.03)
    glass = outline((-0.90, 0.265), (-0.10, 0.715), (0.42, 0.74), (1.55, 0.49), (1.50, 0.32))
    upper = lambda p: p[:, 1] > 0.18
    shell.paint("window", "side", glass, "sides", 0.5, upper)
    shell.paint("window", "top", lambda x, z: np.maximum(np.maximum(np.abs(x) - 0.62, -0.96 - z), z + 0.10), "top", 0.3, upper)
    shell.paint("window", "top", lambda x, z: np.maximum(np.maximum(np.abs(x) - 0.52, 0.02 - z), z - 1.62), "top", 0.3, upper)
    shell.line("gap", "side", door, "sides", 0.4)
    shell.line("gap", "side", stroke([(-2.2, 0.02), (2.2, 0.10)], 0.01), "sides", 0.4)
    shell.paint("carbon", "side", lambda z, y: y + 0.255, "sides", 0.1)
    shell.paint("glow cyan", "side", stroke([(-0.95, -0.275), (0.95, -0.275)], 0.009), "sides", 0.2)
    bars(shell, 0.035, 0.27)
    m = new()
    shell.into(m)
    for s in (-1, 1):
        m.box("carbon", (s * 0.98, 0.33, -0.72), (0.20, 0.05, 0.10), bevel=0.015)
    m.box("carbon", (0, -0.31, 2.16), (1.3, 0.10, 0.16), bevel=0.02)
    m.box("carbon", (0, -0.33, -2.14), (1.5, 0.04, 0.26), bevel=0.01)
    return m


# --- The van ----------------------------------------------------------------------

VAN_ROOF = straight((-2.35, 0.30), (-2.25, 0.50), (-1.35, 1.50), (-0.9, 1.62), (2.35, 1.62), (2.45, 1.50))
VAN_BELT = straight((-2.35, 0.35), (2.45, 0.35))
VAN_WIDE = straight((-2.35, 0.86), (-2.0, 0.96), (2.45, 0.98))


def van_shape(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    body = meet(below(VAN_ROOF, z, y), x - VAN_WIDE(z) + 0.05 * np.maximum(y - 0.35, 0), 0.06)
    body = meet(body, np.maximum(np.maximum(-2.34 - z, z - 2.44), -0.36 - y), 0.05)
    return arches(body, p, 0.43, 0.56)


def van(paint="van paint", sign="screen oxide"):
    shell = Shell(van_shape, (-1.1, -0.45, -2.5), (1.1, 1.75, 2.6), 0.055, paint)
    shell.paint("window", "side", outline((-1.98, 0.62), (-1.36, 1.32), (-0.62, 1.32), (-0.62, 0.62), round=0.04), "sides", 0.5)
    shell.paint("window", "front", outline((-0.82, 0.60), (-0.76, 1.42), (0.76, 1.42), (0.82, 0.60), round=0.05), "front", 0.2, lambda p: p[:, 1] > 0.5)
    shell.line("gap", "side", outline((-0.45, 1.45), (-0.45, -0.22), (0.85, -0.22), (0.85, 1.45), round=0.03), "sides", 0.4)
    shell.paint("carbon", "side", lambda z, y: y + 0.24, "sides", 0.1)
    bars(shell, 0.30, 0.42, 0.022)
    m = new()
    shell.into(m)
    for s in (-1, 1):
        # What it delivers plays on its sides.
        x = s * 0.985
        a, b = (0.95, 2.30) if s < 0 else (2.30, 0.95)
        m.picture(sign, [(x, 0.35, a), (x, 0.35, b), (x, 1.45, b), (x, 1.45, a)])
        m.box("carbon", (s * 1.06, 0.72, -1.55), (0.16, 0.30, 0.08), bevel=0.02)
    m.box("glow warm", (0, 1.66, -0.75), (0.9, 0.05, 0.07), bevel=0.02)
    m.box("carbon", (0, 1.67, 0.9), (1.1, 0.10, 1.4), bevel=0.03)
    return m


# --- One that flies ------------------------------------------------------------------

FLY_ROOF = straight((-2.75, -0.12), (-2.5, 0.0), (-1.35, 0.22), (-0.35, 0.72), (0.35, 0.74), (1.6, 0.46), (2.45, 0.38))
FLY_BELT = straight((-2.75, -0.06), (2.45, 0.12))
FLY_WIDE = straight((-2.75, 0.34), (-1.7, 0.72), (0.2, 0.82), (2.45, 0.70))


def flyer_shape(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    body = wedge_field(p, FLY_ROOF, FLY_BELT, FLY_WIDE)
    body = meet(body, np.maximum(np.maximum(-2.7 - z, z - 2.4), -0.36 - y - 0.06 * z), 0.05)
    for z0, long, out in ((-1.45, 0.62, 1.02), (1.42, 0.80, 1.12)):
        # The nacelles, and the arms that hold them.
        pod = np.maximum(np.maximum(np.abs(x - out) - 0.27, np.abs(y + 0.10) - 0.20), np.abs(z - z0) - long + 0.35 * np.abs(y + 0.10))
        arm = np.maximum(np.maximum(np.abs(y + 0.08) - 0.07, np.abs(z - z0) - 0.24), x - out)
        body = join(join(body, arm, 0.05), pod, 0.03)
    return body


def flyer(paint="flyer paint"):
    shell = Shell(flyer_shape, (-1.5, -0.6, -2.9), (1.5, 0.9, 2.6), 0.055, paint)
    upper = lambda p: (p[:, 1] > 0.05) & (np.abs(p[:, 0]) < 0.8)
    shell.paint("window", "side", outline((-1.22, 0.24), (-0.36, 0.64), (0.34, 0.66), (1.45, 0.42), (1.35, 0.20)), "sides", 0.4, upper)
    shell.paint("window", "top", lambda x, z: np.maximum(np.maximum(np.abs(x) - 0.50, -1.34 - z), z + 0.36), "top", 0.3, upper)
    shell.paint("carbon", "side", lambda z, y: y + 0.24, "sides", 0.1)
    bars(shell, -0.045, 0.28, 0.022)
    m = new()
    shell.into(m)
    for z0, long, out in ((-1.45, 0.62, 1.02), (1.42, 0.80, 1.12)):
        for s in (-1, 1):
            m.box("glow cyan", (s * out, -0.315, z0), (0.34, 0.03, long * 1.3), bevel=0.01)
            m.box("glow red" if z0 > 0 else "glow white", (s * out, -0.10, z0 + (long if z0 > 0 else -long)), (0.36, 0.05, 0.02))
    for s in (-1, 1):
        m.polygon("carbon", [(s * 0.55, 0.35, 1.7), (s * 0.62, 0.86, 2.25), (s * 0.62, 0.86, 2.62), (s * 0.55, 0.30, 2.35)], (s, 0, 0))
        m.polygon("carbon", [(s * 0.55, 0.30, 2.35), (s * 0.62, 0.86, 2.62), (s * 0.62, 0.86, 2.25), (s * 0.55, 0.35, 1.7)], (-s, 0, 0))
        m.box("glow red", (s * 0.62, 0.86, 2.45), (0.03, 0.03, 0.34))
    return m


def wheel(r=0.36):
    """Turned about X; both faces are alike, so that it fits either side."""
    m = new()
    tyre(m, r, 0.24, r * 0.72)
    rim(m, r * 0.72, 0.235, 5, "carbon", dish=0.25)
    for s in (-1, 1):
        ring = [(r * 0.735, 0.0), (r * 0.775, 0.0)] if s < 0 else [(r * 0.775, 0.0), (r * 0.735, 0.0)]
        m.lathe("glow cyan", ring, (s * 0.119, 0, 0), 48, turn(90, "z"))
    return m


def drone():
    """Carries a parcel between four fans."""
    m = new()
    m.box("carbon", (0, 0.05, 0), (0.34, 0.12, 0.46), bevel=0.03)
    m.box("flyer paint", (0, -0.13, 0), (0.30, 0.22, 0.34), bevel=0.02)
    m.box("glow cyan", (0, 0.05, 0.235), (0.22, 0.03, 0.01))
    m.box("glow red", (0, 0.05, -0.235), (0.22, 0.03, 0.01))
    for x in (-1, 1):
        for z in (-1, 1):
            at = np.array([x * 0.40, 0.10, z * 0.40])
            m.beam("carbon", (x * 0.12, 0.07, z * 0.16), at, 0.05, 0.03)
            m.lathe("carbon", [(0.20, -0.03), (0.215, -0.03), (0.215, 0.03), (0.20, 0.03), (0.20, -0.03)], at, 24)
            m.lathe("carbon", [(0.0, -0.03), (0.035, -0.03), (0.035, 0.03), (0.0, 0.03)], at, 10)
            for k in range(3):
                m.box("carbon", at, (0.38, 0.006, 0.03), turn(60 * k + 20, "y"))
    return m
