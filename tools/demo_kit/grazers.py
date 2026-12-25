"""Animals of the plain, gnus and zebras: they walk, gallop and graze. They
look along +Z, their feet at y = 0. Metres."""
import numpy as np

from . import surfaces
from .creature import Flesh, Rig, three_views
from .poses import SIDES, Pose
from .scene import material
from .shapes import Mesh
from .wildlife import eyes

BACK = 1.02  # the height of the middle of the body
LEGS = (("fore", 0.40), ("hind", -0.50))
LOW, HIGH = np.array([-0.46, 0.0, -1.0]), np.array([0.46, 1.95, 1.50])
WALK = {"hind_l": 0.0, "fore_l": 0.25, "hind_r": 0.5, "fore_r": 0.75}
GALLOP = {"hind_l": 0.0, "hind_r": 0.10, "fore_l": 0.46, "fore_r": 0.58}
AT_WALK, AT_GALLOP = 1.3, 7.5  # metres a second, which the clips travel

# Where neck and head go, how wide the body is, what is on the head.
KINDS = {
    "gnu": dict(neck=((0, 1.16, 0.56), (0, 1.24, 0.98)), head=(0, 0.86, 1.28), body=0.27, hump=0.09, legs=0.92),
    "zebra": dict(neck=((0, 1.14, 0.52), (0, 1.56, 0.94)), head=(0, 1.33, 1.33), body=0.30, hump=0.02, legs=1.0),
}


def grazer(kind, seed=1, cell=0.030, look=None):
    """`look`: the shape of a kind that is not in `KINDS`. It gets no hair of
    its own, nor horns."""
    look = look or KINDS[kind]
    nape, poll = (np.array(p, float) for p in look["neck"])
    nose, r = np.array(look["head"], float), look["body"]
    rig = Rig(kind)
    rig.bone("root", None, (0, BACK, 0), (0, BACK + 0.05, 0))
    rig.bone("hips", "root", (0, BACK, -0.04), (0, BACK, -0.60))
    rig.bone("chest", "root", (0, BACK, -0.04), (0, BACK + 0.02, 0.50))
    rig.bone("neck", "chest", nape, poll)
    rig.bone("head", "neck", poll, nose)
    rig.bone("tail", "hips", (0, BACK + 0.12, -0.70), (0, BACK - 0.20, -0.84))
    rig.bone("tuft", "tail", (0, BACK - 0.20, -0.84), (0, BACK - 0.52, -0.86))
    for n, s in SIDES:
        rig.bone(f"ear_{n}", "head", poll + (0.07 * s, 0.05, -0.01), poll + (0.19 * s, 0.12, -0.05))
        for leg, z in LEGS:
            back = -0.075 if leg == "hind" else 0.02
            x = look.get("stance", 0.145)
            rig.bone(f"{leg}_upper_{n}", "chest" if leg == "fore" else "hips", (x * s, 0.80, z), (x * s, 0.46, z + back))
            rig.bone(f"{leg}_lower_{n}", f"{leg}_upper_{n}", (x * s, 0.46, z + back), (x * s, 0.085, z))
            rig.bone(f"{leg}_foot_{n}", f"{leg}_lower_{n}", (x * s, 0.085, z), (x * s, 0.0, z + 0.035))
    f = Flesh(rig, 0.09)
    f.limb("chest", (0, BACK - 0.02, 0.0), (0, BACK + 0.00, 0.36), r, r * 0.98, 0.92)
    f.limb("chest", (0, BACK + 0.10, 0.20), (0, BACK + 0.10 + look["hump"], 0.44), r * 0.70, r * 0.66, 0.80)
    f.limb("hips", (0, BACK - 0.01, 0.0), (0, BACK + 0.03, -0.46), r * 0.97, r * 0.96, 0.95)
    thick = look.get("throat", 0.135)
    f.limb("neck", nape - (0, 0.03, 0.05), nape * 0.4 + poll * 0.6, 0.20, thick, 0.72)
    f.limb("neck", nape * 0.4 + poll * 0.6, poll, thick, 0.105, 0.75)
    way = nose - poll
    skull, jaw, bridge, muzzle = look.get("face", (0.105, 0.088, 0.080, 0.068 if kind == "gnu" else 0.058))
    f.limb("head", poll, poll + way * 0.42, skull, jaw, look.get("forehead", 0.88), 0.04)
    f.limb("head", poll + way * 0.42, poll + way * 0.98, bridge, muzzle, look.get("nose", 1.0), 0.04)
    f.limb("tail", *rig.ends["tail"], 0.034, 0.022, melt=0.03)
    for n, s in SIDES:
        f.around(f"ear_{n}", 0.034, 0.016, melt=0.02)
        for leg, _ in LEGS:
            fat = look["legs"]
            f.around(f"{leg}_upper_{n}", (0.125 if leg == "fore" else 0.165) * fat, 0.056 * fat, 0.82, melt=0.07)
            f.around(f"{leg}_lower_{n}", 0.050 * fat, 0.031 * fat, melt=0.02)
            f.around(f"{leg}_foot_{n}", 0.037 * fat, 0.044 * fat, melt=0.015)
    points, normals, faces = f.skin(cell)
    follows = f.follows(points, 0.05)
    which, uv, faces = three_views(points, normals, faces, LOW, HIGH)
    # The front view shows the rump as well, so the face takes the side's.
    face = (uv[:, 1] > 2 / 3) & (points[which][:, 2] > 0.95)
    p = (points[which][face] - LOW) / (HIGH - LOW)
    uv[face] = np.stack([0.02 + 0.96 * (1 - p[:, 2]), (0.02 + 0.96 * (1 - p[:, 1])) / 3], 1)
    rig.add(f"{kind} coat", points[which], normals[which], uv, faces, follows[which])
    eyes(rig, "head", poll + way * 0.30 + (look.get("eye", 0.088 if kind == "gnu" else 0.080), 0.045, 0.01), 0.021)
    if kind in KINDS:
        hair(rig, kind, nape, poll, nose, np.random.default_rng(seed))
    if kind == "gnu":
        horns(rig, poll)
    clips(rig)
    return rig


def hair(rig, kind, nape, poll, nose, rng):
    """Mane, beard and tuft: narrow locks, two crossed leaves each."""
    name = f"{kind} hair"

    def lock(m, at, way, long, wide, side):
        at, way, side = np.asarray(at, float), np.asarray(way, float), np.asarray(side, float)
        tip = at + way * long
        middle = (at + tip) / 2
        across = np.cross(way, side)
        for d in (side, across):
            n = np.cross(way, d)
            rows = np.array([at - d * wide / 2, at + d * wide / 2, middle + d * wide / 2.4, middle - d * wide / 2.4, tip])
            m.add(name, rows, np.tile(n, (5, 1)), np.zeros((5, 2)), [[0, 1, 2], [0, 2, 3], [3, 2, 4]])

    long_, tall = (0.17, 0.075) if kind == "gnu" else (0.11, 0.085)
    for bone, a, b, count in (("chest", nape + (0, 0.16, -0.26), nape + (0, 0.15, 0.0), 6 if kind == "gnu" else 0), ("neck", nape + (0, 0.13, 0.02), poll + (0, 0.085, -0.02), 15)):
        m = Mesh()
        for t in np.linspace(0, 1, count):
            way = np.array([rng.uniform(-0.45, 0.45) * (kind == "gnu"), 1.0, -0.35])
            lock(m, a + (b - a) * t, way / np.linalg.norm(way), long_ * rng.uniform(0.7, 1.1), tall * 1.5, (0, 0, 1))
        rig.put(name, m, bone)
    if kind == "gnu":
        m = Mesh()
        for t in np.linspace(0.1, 1.0, 11):
            under = nape + (poll - nape) * t + (0, -0.15 + 0.03 * t, 0.02)
            lock(m, under, (rng.uniform(-0.15, 0.15), -1, 0.1), rng.uniform(0.13, 0.21), 0.075, (0, 0, 1))
        rig.put(name, m, "neck")
    m = Mesh()
    top = rig.ends["tuft"][0]
    for _ in range(9):
        lock(m, top + (0, rng.uniform(-0.12, 0.06), 0), (rng.uniform(-0.14, 0.14), -1, rng.uniform(-0.22, 0.10)), rng.uniform(0.28, 0.44), 0.045, (1, 0, 0))
    rig.put(name, m, "tuft")


def horns(rig, poll):
    """Out, down a little, then up and in."""
    m = Mesh()
    for _, s in SIDES:
        path = [(0.03, 0.075, 0.02), (0.13, 0.075, 0.035), (0.225, 0.045, 0.045), (0.285, 0.075, 0.045), (0.295, 0.155, 0.03), (0.250, 0.235, 0.01), (0.215, 0.275, 0.0)]
        m.tube("horn", [poll + np.multiply(p, (s, 1, 1)) for p in path], [0.044, 0.040, 0.034, 0.028, 0.021, 0.012, 0.003], 7)
    rig.put("horn", m, "head")


def clips(rig):
    def step(t, beats, holds, stride, lift, bounce, nod, rock, speed, low=0.0):
        """Every foot holds for `holds` of a step; the whole goes `stride`
        metres on meanwhile."""
        p, a = Pose(rig), 2 * np.pi * t
        go = np.array([0, 0, t * stride / holds])
        fast = rock > 0
        p.moved = go + (0, bounce * np.cos(a + 0.6) if fast else bounce * np.cos(2 * a), 0)
        p.lean("root", (1, 0, 0), rock * np.sin(a + 0.4))
        p.lean("neck", (1, 0, 0), low - 0.6 * rock * np.sin(a + 0.4) + nod * np.sin(a if fast else 2 * a))
        p.lean("head", (1, 0, 0), -0.5 * nod * np.sin(a if fast else 2 * a) - 0.6 * low)
        p.lean("tail", (1, 0, 0), 38 + 8 * np.sin(a) if fast else 4 * np.sin(2 * a))
        p.lean("tuft", (1, 0, 0) if fast else (0, 1, 0), 14 * np.sin(a - 0.8))
        if fast:
            p.lean("hips", (1, 0, 0), -7 * np.sin(a - 0.5))
        else:
            p.lean("tail", (0, 0, 1), 8 * np.sin(a))
            p.lean("hips", (0, 1, 0), 2.2 * np.sin(a))
            p.lean("chest", (0, 1, 0), 1.8 * np.sin(a))
        for leg, _ in LEGS:
            for n, _ in SIDES:
                name = f"{leg}_{n}"
                at = (t - beats[name]) % 1
                swing = np.clip((at - holds) / (1 - holds), 0, 1)
                along = 0.5 - at / holds if at < holds else -0.5 + (1 - np.cos(np.pi * swing)) / 2
                foot = rig.ends[f"{leg}_foot_{n}"][0] + go + (0, lift * np.sin(np.pi * swing) ** 0.8, along * stride)
                p.reach(f"{leg}_upper_{n}", f"{leg}_lower_{n}", f"{leg}_foot_{n}", foot, (0, 0, 1 if leg == "fore" else -1))
                p.aim(f"{leg}_foot_{n}", (0, -0.085 + 0.05 * np.sin(np.pi * swing), 0.035 - 0.12 * np.sin(np.pi * swing)))
        return p

    def graze(t):
        p, a = Pose(rig), 2 * np.pi * t
        p.lean("neck", (1, 0, 0), 62 + 3 * np.sin(5 * a))
        p.lean("head", (1, 0, 0), -26 + 6 * np.sin(9 * a))
        p.lean("neck", (0, 1, 0), 14 * np.sin(a))
        p.lean("tail", (0, 0, 1), 26 * np.sin(7 * a) * max(np.sin(a), 0))
        for n, s in SIDES:
            p.lean(f"ear_{n}", (0, 0, 1), 14 * s * max(np.sin(6 * a), 0))
        return p

    def clip(name, speed, beats, holds, stride, *more):
        rig.clip(name, stride / holds / speed, lambda t: step(t, beats, holds, stride, *more[:4], speed, *more[4:]), 25)
    clip("walk", AT_WALK, WALK, 0.62, 0.66, 0.11, 0.012, 4, 0, 8)
    clip("gallop", AT_GALLOP, GALLOP, 0.24, 1.06, 0.26, 0.060, 5, 5, 4)
    rig.clip("graze", 8.0, graze, 65)


def coat(contents, kind, n=1024, look=None, paint=None):
    """The picture of the hide, seen from the side, from above and in front.
    `paint` colors a kind that is not in `KINDS`."""
    third, step = n // 3, surfaces.smooth
    down, right = (np.mgrid[0:third, 0:n] + 0.5) / [[[third]], [[n]]]
    patch, grain = surfaces.noise(n, 5, 9), surfaces.noise(n, 6, 160, 0.4)
    color = np.zeros((n, n, 3))
    look = look or KINDS[kind]
    paint = paint or (gnu if kind == "gnu" else zebra)
    nape, poll, nose = np.array(look["neck"][0]), np.array(look["neck"][1]), np.array(look["head"])
    for view in range(3):
        here = slice(view * third, (view + 1) * third)
        spread = patch[here]
        a, b = np.clip((right - 0.02) / 0.96, 0, 1), np.clip((down - 0.02) / 0.96, 0, 1)
        z = HIGH[2] - a * (HIGH[2] - LOW[2]) if view != 2 else np.full_like(a, 0.62)
        y = HIGH[1] - b * (HIGH[1] - LOW[1]) if view != 1 else 1.22 + 0.3 * step(z, 0.6, 0.95) * (kind == "zebra")
        x = {0: 0.2, 1: b * HIGH[0], 2: a * HIGH[0]}[view]
        z, y = z + 0.012 * spread, y + 0.012 * spread
        color[here] = paint(x, y, z, view, step, nape, poll, nose) * (1 + 0.10 * grain[here] + 0.05 * spread)[..., None]
    surfaces.save(contents / "textures", f"{kind}_coat", color, 0.0006 * grain, 2.4, 0.86)
    material(contents / "materials", f"{kind} coat", surface=f"{kind}_coat", metal=0.0)


def mix(base, *layers):
    c = np.array(base, float)
    for amount, to in layers:
        c = c + (np.array(to, float) - c) * np.clip(amount, 0, 1)[..., None]
    return c


def gnu(x, y, z, view, step, nape, poll, nose):
    shape = np.broadcast_shapes(np.shape(y), np.shape(z))
    base = np.broadcast_to([0.255, 0.215, 0.185], (*shape, 3))
    # Dark bands hang from the shoulders and the neck.
    bands = (0.5 + 0.5 * np.sin(z * 46 + 2.0 * np.sin(y * 5))) ** 1.4 * step(z, 0.02, 0.25) * (1 - step(z, 0.95, 1.02)) * step(y, 0.86, 1.02)
    legs = 1 - step(y, 0.58, 0.78)
    face = step(z, 1.02, 1.09)
    belly = (1 - step(y, 0.80, 0.90)) * step(y, 0.66, 0.74) * step(z, -0.35, -0.2) * (1 - step(z, 0.2, 0.35)) if view == 0 else np.zeros(shape)
    return mix(base, (bands * 0.85, (0.055, 0.045, 0.042)), (legs * 0.75, (0.20, 0.135, 0.085)), (belly * 0.6, (0.11, 0.09, 0.08)), (np.broadcast_to(face, shape) * 0.95, (0.028, 0.024, 0.024)))


def zebra(x, y, z, view, step, nape, poll, nose):
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float))
    # How far along the animal: straight down on the trunk, across on the
    # legs, around the neck and the nose, bent over the rump.
    trunk = z * 7.2 + 0.25 * np.sin(y * 6)
    legs = y * 15.0
    rump = (z * 0.55 + y * 1.05) * 5.6
    neck_way = (poll - nape) / np.linalg.norm(poll - nape)
    neck = ((y - nape[1]) * neck_way[1] + (z - nape[2]) * neck_way[2]) * 10.5
    head = ((y - poll[1]) * 0.55 + (z - poll[2]) * 0.85) * 17.0
    where_leg, where_rump = 1 - step(y, 0.70, 0.80), 1 - step(z, -0.42, -0.30)
    where_neck, where_head = step((z - 0.45) + 0.55 * (y - 1.1), 0.08, 0.16), step((z - 0.93) + 0.25 * (y - 1.5), 0.0, 0.05)
    line = lambda phase, wide=0.0: step(np.sin(2 * np.pi * phase) + wide, -0.16, 0.16)
    dark = line(trunk)
    for amount, other in ((where_rump, line(rump, 0.05)), (where_neck, line(neck, 0.05)), (where_head, line(head, 0.0)), (where_leg, line(legs, -0.1))):
        dark = dark + (other - dark) * (amount > 0.5)
    if view == 2:
        dark = line(y * 12.0)
    muzzle = step(z, nose[2] - 0.10, nose[2] - 0.02) if view != 2 else np.zeros_like(y)
    belly = (1 - step(y, 0.78, 0.84)) * step(y, 0.70, 0.74) * step(z, -0.3, -0.2) * (1 - step(z, 0.2, 0.3))
    ridge = step(0.05 - x, 0.0, 0.02) if view == 1 else np.zeros_like(y)
    hoof = 1 - step(y, 0.05, 0.075)
    base = np.broadcast_to([0.80, 0.755, 0.67], (*y.shape, 3))
    ink = (0.030, 0.026, 0.025)
    return mix(base, (dark * (1 - 0.8 * belly), ink), (muzzle, ink), (ridge * (z < 0.5), ink), (hoof, ink))


def looks(contents, kind):
    coat(contents, kind)
    material(contents / "materials", f"{kind} hair", (0.022, 0.018, 0.017) if kind == "gnu" else (0.045, 0.036, 0.032), rough=0.9, double_sided="true")
    if kind == "gnu":
        material(contents / "materials", "horn", (0.10, 0.085, 0.075), rough=0.45)
