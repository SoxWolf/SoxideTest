"""What ends up in a scrapyard: gutted cars, rims, tyres, buckets, chairs, and
the giant toys of a fun fair that closed."""
import numpy as np

from .bodywork import Shell, around_wheel, below, curve, facing, grown, outline, rim, tyre
from .sculpt import grain, normals_of, wrapped
from .shapes import Mesh, turn, unit
from .skin import join, meet, without
from .village import SIZES

SIZES.update({"rust red": 1.5, "rust blue": 1.5, "rust cream": 1.5, "rust green": 1.5, "car red": 1.5, "car blue": 1.5, "car cream": 1.5, "crane paint": 1.5, "belt": 1.2, "sheet": 1.6})


def new(seed=1):
    return Mesh(SIZES, seed)


# --- Cars -----------------------------------------------------------------------

AXLES = (-1.22, 1.24)
SIDE = outline((-0.62, 0.36), (-0.28, 0.66), (0.98, 0.66), (1.30, 0.36), round=0.03)
FRONT = outline((-0.56, 0.37), (-0.46, 0.66), (0.46, 0.66), (0.56, 0.37), round=0.04)
POST = outline((0.22, 0.30), (0.22, 0.75), (0.30, 0.75), (0.30, 0.30), round=0.01)
DOOR = outline((-0.60, 0.34), (-0.60, -0.24), (0.24, -0.24), (0.26, 0.34), round=0.04)
BONNET = outline((-0.62, -0.80), (-0.60, -1.96), (0.60, -1.96), (0.62, -0.80), round=0.06)
BOOT = outline((-0.58, 1.52), (-0.58, 1.98), (0.58, 1.98), (0.58, 1.52), round=0.06)


def saloon_field(p):
    """A square family car of the seventies, its belly at -0.34."""
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
    top = curve((-2.12, 0.18), (-1.95, 0.24), (-0.9, 0.31), (0.2, 0.34), (1.4, 0.34), (2.02, 0.31), (2.12, 0.26))
    hull = meet(below(top, z, y + 0.05 * x * x), x - 0.80 + 0.10 * (y - 0.05) ** 2, 0.10)
    hull = meet(hull, np.maximum(-2.10 - z, z - 2.10) + 0.04 * x * x, 0.09)
    hull = meet(hull, -0.34 - y, 0.07)
    roof = curve((-0.92, 0.28), (-0.70, 0.36), (-0.28, 0.70), (0.0, 0.745), (0.8, 0.745), (1.05, 0.71), (1.45, 0.36), (1.6, 0.28))
    cabin = meet(below(roof, z, y + 0.05 * x * x), x + 0.38 * (y - 0.32) - 0.73, 0.08)
    cabin = meet(cabin, np.maximum(np.maximum(0.1 - y, -0.95 - z), z - 1.6), 0.03)
    body = join(hull, cabin, 0.04)
    for axle in AXLES:
        body = without(body, np.maximum(around_wheel(p, axle, -0.24, 0.37), 0.52 - x), 0.03)
    return body


def saloon(cell=0.042):
    """Without wheels, glass and lamps; its skin is "rust red" until a scene
    gives that slot another material."""
    shell = Shell(saloon_field, (-0.95, -0.45, -2.25), (0.95, 0.85, 2.25), cell, "rust red")
    outer, high = lambda p: np.abs(p[:, 0]) > 0.45, lambda p: p[:, 1] > 0.33
    for by, material in ((0.022, "trim"), (0.0, "gap")):
        shell.paint(material, "side", grown(SIDE, by), "sides", 0.55, high)
        shell.paint(material, "front", grown(FRONT, by), "front", 0.2, lambda p: (p[:, 2] < 0) & high(p))
        shell.paint(material, "front", grown(FRONT, by), "back", 0.1, lambda p: (p[:, 2] > 0.9) & high(p))
    shell.paint("rust red", "side", POST, "sides", 0.55, high)
    shell.line("gap", "side", DOOR, "sides", 0.25, outer, 0.006)
    for drawing in (BONNET, BOOT):
        shell.line("gap", "top", drawing, "top", 0.3, lambda p: p[:, 1] < 0.4, 0.006)
    for x in (-0.60, 0.60):
        eye = lambda a, b, x=x: np.hypot(a - x, b - 0.07) - 0.105
        shell.paint("chrome", "front", grown(eye, 0.018), "front", 0.4)
        shell.paint("gap", "front", eye, "front", 0.4)
        tail = lambda a, b, x=x: np.maximum(np.abs(a - x) - 0.12, np.abs(b - 0.08) - 0.06)
        shell.paint("tail lamp", "front", tail, "back", 0.4)
    grille = lambda a, b: np.maximum(np.abs(a) - 0.42, np.abs(b - 0.07) - 0.075)
    shell.paint("trim", "front", grille, "front", 0.4)
    m = from_shell(shell)
    for z in (-2.13, 2.13):
        m.box("alloy", (0, -0.14, z), (1.62, 0.13, 0.08), bevel=0.03)
    return m


def from_shell(shell):
    """The skin with pictures laid on from three sides, so that rust does not
    smear down its flanks."""
    m = new()
    for i, name in enumerate(shell.names):
        mine = shell.faces[shell.kind == i]
        if len(mine):
            wrapped(name, shell.points, mine, m)
    return smooth(m, shell.points, shell.normals)


def smooth(m, points, normals):
    """Takes over the normals of a whole skin where its parts were cut apart."""
    order = np.lexsort(points.T)
    key = lambda p: np.round(p * 1e5).astype(np.int64)
    known = {tuple(k): n for k, n in zip(key(points[order]), normals[order])}
    for part in m.parts.values():
        part.normals = [np.array([known.get(tuple(k), n) for k, n in zip(key(p), ns)]) for p, ns in zip(part.points, part.normals)]
    return m


def crushed(mesh, tall=0.42, seed=1):
    """What the press leaves of a car: flat and full of folds, its lowest point
    at 0."""
    out = new()
    low = min(np.concatenate(p.points)[:, 1].min() for p in mesh.parts.values())
    for name, part in mesh.parts.items():
        p, faces = np.concatenate(part.points), np.concatenate(part.faces)
        up = p[:, 1] - low
        fold = 0.10 * grain(p, 0.55, 3, seed) + 0.05 * np.sin(p[:, 2] * 9 + 4 * grain(p, 1.2, 2, seed + 5))
        q = p.copy()
        q[:, 1] = np.maximum(np.minimum(up, 0.5) * tall + np.maximum(up - 0.5, 0) * 0.12 + fold * np.clip(up * 4, 0, 1), 0)
        q[:, 0] *= 1.05 + 0.05 * grain(p, 0.8, 2, seed + 2)
        q[:, 2] += 0.06 * grain(p, 0.7, 2, seed + 3)
        out.add(name, q, normals_of(q, faces), np.concatenate(part.uvs) * SIZES.get(name, 1.0), faces)
    return out


# --- Small things, each around its middle ------------------------------------------

def old_tyre():
    m = new()
    tyre(m, 0.33, 0.20, 0.20)
    m.lathe("rubber", [(0.31, 0.06), (0.205, 0.075), (0.20, 0.08)], (0, 0, 0), 40, turn(90, "z"))
    m.lathe("rubber", [(0.20, -0.08), (0.205, -0.075), (0.31, -0.06), (0.31, 0.06)], (0, 0, 0), 40, turn(90, "z"))
    return flat(m)


def old_rim():
    m = new()
    rim(m, 0.21, 0.18, 6, "alloy", dish=0.45)
    return flat(m)


def flat(m):
    """A wheel laid down."""
    out = new()
    out.put(m, rotation=turn(90, "z"))
    return out


def bucket(tall=0.32, r=0.17):
    m, h = new(3), tall / 2
    skin = [(0.0, -h), (r * 0.70, -h), (r * 0.72, -h + 0.01), (r * 0.98, h - 0.012), (r * 1.05, h - 0.010), (r * 1.05, h), (r * 0.96, h),
            (r * 0.68, -h + 0.02), (0.0, -h + 0.02)]
    m.lathe("alloy", skin, sides=32, crease=30)
    for side in (-1, 1):
        m.box("alloy", (side * r * 1.03, h - 0.04, 0), (0.02, 0.045, 0.05), bevel=0.005)
    a = np.linspace(0, np.pi, 15)
    m.tube("frame metal", np.column_stack([np.cos(a) * r * 1.05, h - 0.04 + np.sin(a) * 0.09, np.sin(a) * r * 0.9]), 0.005, 6)
    return m


def chair():
    """Tubes and two boards, as in every school; 0.8 m tall."""
    m = new(5)
    for s in (-1, 1):
        x = s * 0.19
        m.tube("frame metal", [(x, -0.40, 0.20), (x, 0.0, 0.17), (x, 0.03, 0.14), (x, 0.03, -0.14), (x, 0.0, -0.17), (x, -0.40, -0.20)], 0.012, 8)
        m.tube("frame metal", [(x, 0.02, 0.15), (x, 0.10, 0.19), (x, 0.40, 0.25)], 0.012, 8)
        m.tube("frame metal", [(x, -0.22, 0.187), (x, -0.22, -0.187)], 0.008, 6)
    m.box("varnish", (0, 0.05, 0), (0.42, 0.018, 0.40), bevel=0.008)
    m.box("varnish", (0, 0.32, 0.225), (0.42, 0.17, 0.016), turn(11, "x"), 0.007)
    return m


def gas_bottle(material="cone"):
    m, r = new(6), 0.12
    dome = [(r * np.cos(a), 0.27 + r * np.sin(a)) for a in np.linspace(0.0, 1.35, 9)]
    m.lathe(material, [(0, -0.40), (r * 0.92, -0.40), (r * 0.94, -0.36), (r * 0.75, -0.355), (r * 0.9, -0.34), (r, -0.30), *dome], sides=28, crease=40)
    m.lathe("brass", [(0.028, 0.385), (0.028, 0.43), (0.02, 0.45), (0.0, 0.452)], sides=14)
    m.tube(material, [(np.cos(a) * 0.085, 0.45, np.sin(a) * 0.085) for a in np.linspace(0.6, 5.7, 18)], 0.008, 6)
    for a in (0.6, 3.1, 5.7):
        m.tube(material, [(np.cos(a) * 0.085, 0.36, np.sin(a) * 0.085), (np.cos(a) * 0.085, 0.45, np.sin(a) * 0.085)], 0.008, 6)
    return m


def pipe(long=1.3, r=0.055):
    m, h = new(7), long / 2
    m.lathe("rust blue", [(r - 0.008, -h), (r, -h), (r, h), (r - 0.008, h), (r - 0.008, -h)], sides=20, crease=30)
    return m


def steel_ball(r=0.13):
    m = new()
    a = np.linspace(-np.pi / 2, np.pi / 2, 21)
    m.lathe("steel", np.column_stack([np.maximum(np.cos(a), 0) * r, np.sin(a) * r]), sides=36)
    return m


# --- Toys of the fun fair -------------------------------------------------------------

def blob(p, at, size):
    """How far `p` is from an egg, near enough."""
    q = (p - np.asarray(at, float)) / np.asarray(size, float)
    return (np.linalg.norm(q, axis=-1) - 1) * min(size)


def skin(field, low, high, cell, material):
    return Shell(field, low, high, cell, material)


def duck():
    """A rubber duck nearly a metre long, around its middle; looks along -Z."""
    def body(p):
        x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]
        q = np.stack([x, y, z], -1)
        hull = blob(q, (0, -0.14, 0.04), (0.33, 0.24, 0.43))
        hull = join(hull, blob(q, (0, 0.03, 0.44), (0.13, 0.10, 0.17)), 0.20)
        hull = join(hull, blob(q, (0.27, -0.07, 0.10), (0.10, 0.13, 0.25)), 0.05)
        hull = join(hull, blob(q, (0, 0.21, -0.20), (0.235, 0.225, 0.235)), 0.12)
        return meet(hull, -0.36 - y, 0.05)

    beak = lambda p: join(blob(np.abs(p) * [1, 0, 0] + p * [0, 1, 1], (0, 0.185, -0.46), (0.115, 0.030, 0.12)),
                          blob(p, (0, 0.145, -0.44), (0.085, 0.025, 0.09)), 0.03)
    low, high = (-0.5, -0.45, -0.7), (0.5, 0.55, 0.75)
    m = new()
    shell = Shell(body, low, high, 0.026, "rubber duck")
    shell.into(m)
    Shell(beak, (-0.2, 0.05, -0.65), (0.2, 0.28, -0.3), 0.014, "duck beak").into(m)
    for s in (-1, 1):
        at = shell.touch((s * 0.10, 0.29, -0.9), (0, 0, 1))
        out = unit(at - [0, 0.21, -0.20])
        for material, r, lift in (("glazed white", 0.050, 0.0), ("bird eye", 0.032, 0.006)):
            m.lathe(material, [(r, 0.0)] + [(r * np.cos(a), 0.35 * r * np.sin(a)) for a in np.linspace(0.1, np.pi / 2, 7)], at + out * lift, 24, facing(out), crease=80)
    return m


def gummy_bear(material="gummy red"):
    """A metre tall, around its middle; looks along -Z."""
    def body(p):
        q = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)
        b = blob(q, (0, -0.12, 0.02), (0.27, 0.32, 0.22))
        b = join(b, blob(q, (0, 0.27, -0.01), (0.215, 0.20, 0.19)), 0.07)
        b = join(b, blob(q, (0.155, 0.43, 0.0), (0.075, 0.075, 0.055)), 0.03)
        b = join(b, blob(q, (0, 0.225, -0.18), (0.095, 0.072, 0.07)), 0.04)
        b = join(b, blob(q, (0.215, -0.02, -0.15), (0.085, 0.085, 0.14)), 0.06)
        b = join(b, blob(q, (0.165, -0.37, -0.12), (0.115, 0.115, 0.20)), 0.06)
        b = join(b, blob(q, (0.10, -0.42, 0.10), (0.17, 0.12, 0.20)), 0.08)
        b = join(b, blob(q, (0.075, 0.335, -0.165), (0.026, 0.026, 0.026)), 0.012)
        b = join(b, blob(q, (0, 0.255, -0.245), (0.030, 0.022, 0.022)), 0.01)
        return meet(b, -0.48 - q[..., 1], 0.03)

    m = new()
    Shell(body, (-0.5, -0.55, -0.5), (0.5, 0.58, 0.4), 0.026, material).into(m)
    return m
