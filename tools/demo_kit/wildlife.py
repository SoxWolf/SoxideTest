"""Gulls, an eagle and carps, each with a clip: `fly`, `swim`. They look along
+Z, their middle at the origin. Metres."""
import numpy as np

from .creature import Flesh, Rig, turned
from .poses import Pose
from .shapes import Mesh, unit


def coats(rig, flesh, cell, color):
    """The skin in pieces: `color(points)` names a number per face, from
    `color.names`."""
    points, normals, faces = flesh.skin(cell)
    follows = flesh.follows(points)
    kind = color(points[faces].mean(1))
    for i, name in enumerate(color.names):
        used, back = np.unique(faces[kind == i], return_inverse=True)
        if len(used):
            rig.add(name, points[used], normals[used], points[used][:, [0, 2]], back.reshape(-1, 3), follows[used])


def named(*names):
    def mark(function):
        function.names = names
        return function
    return mark


def eyes(rig, bone, at, r, material="bird eye"):
    small = Mesh()
    for s in (-1, 1):
        small.lathe(material, [(r * np.sin(t), -r * np.cos(t)) for t in np.linspace(0, np.pi, 9)], np.multiply(at, (s, 1, 1)), 14, crease=80)
    rig.put(material, small, bone)


def wing(rig, side, span, chord, above, below, tip, fingers=0):
    """A thin, bent sheet with a rounded front. Its feathers show as steps at
    the back; `fingers`: how many stand apart at the tip."""
    across, along = 64, 13
    u, v = np.linspace(0, 1, across), np.linspace(0, 1, along)
    sweep = lambda t: 0.10 * chord + 0.55 * chord * np.sin(np.pi * np.clip(t / 0.9, 0, 1)) * 0.5 - 1.05 * chord * np.clip(t - 0.45, 0, 1) ** 1.5
    long = chord * (1 - 0.18 * u - 0.72 * np.clip((u - 0.55) / 0.45, 0, 1) ** 2.2)
    steps = 0.035 * chord * np.abs(((u * 17) % 1) - 0.5) * 2
    if fingers:
        out = np.clip((u - 0.78) / 0.22, 0, 1)
        long = np.where(out > 0, chord * (0.72 - 0.42 * out) * (0.62 + 0.38 * (((out * fingers) % 1) < 0.62)), long)
    grid = np.zeros((2, along, across, 3))
    for i in range(across):
        x = 0.02 + u[i] * span
        front = sweep(u[i]) + 0.32 * chord
        z = front - v * (long[i] - steps[i])
        camber = 0.10 * long[i] * np.sin(np.pi * np.sqrt(v)) + 0.05 * span * np.sin(np.pi * u[i]) - 0.05 * chord * v
        thick = 0.055 * chord * (1 - 0.8 * u[i]) * np.sqrt(v) * (1 - v) * 2.6 + 0.0012
        for k, sign in ((0, 1), (1, -1)):
            grid[k, :, i] = np.column_stack([np.full(along, side * x), camber + sign * thick, z])
    bones = [rig.index[f"{name}_{'l' if side > 0 else 'r'}"] for name in ("arm", "hand")]
    share = np.clip((u - 0.36) / 0.16, 0, 1)
    root = np.clip(1 - u / 0.07, 0, 1) * 0.6
    follows = np.zeros((along * across, len(rig.bones)))
    follows[:, bones[1]] = np.tile(share, along)
    follows[:, bones[0]] = np.tile((1 - share) * (1 - root), along)
    follows[:, rig.index["body"]] = np.tile((1 - share) * root, along)
    index = np.arange(along * across).reshape(along, across)
    a, b, c, d = index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]
    for k, name in ((0, above), (1, below)):
        points = grid[k].reshape(-1, 3)
        normals = np.cross(np.gradient(grid[k], axis=0), np.gradient(grid[k], axis=1)).reshape(-1, 3)
        normals = unit(np.where((normals[:, 1:2] > 0) == (k == 0), normals, -normals))
        faces = np.stack([a, b, c, a, c, d], -1)
        up = np.cross(points[b] - points[a], points[c] - points[a])[..., 1]
        flip = (np.median(up) > 0) != (k == 0)
        dark = np.broadcast_to(u[:-1] > 0.80, a.shape)
        for material, mine in ((name, ~dark), (tip, dark)):
            chosen = faces[mine].reshape(-1, 3)
            rig.add(material, points, normals, points[:, [0, 2]] / chord, chosen[:, ::-1] if flip else chosen, follows)


def tail(rig, at, wide, long, material):
    n = 25
    a = np.linspace(-1, 1, n)
    points, faces = [], []
    for k, sign in ((0, 1), (1, -1)):
        front = [(0.25 * wide * t, at[1] + sign * 0.006, at[2]) for t in a]
        back = [(wide * t, at[1] + sign * 0.001, at[2] - long * (1 - 0.18 * t * t - 0.03 * (i % 3 == 0))) for i, t in enumerate(a)]
        first = len(points)
        points += front + back
        for i in range(n - 1):
            p, q, r, s = first + i, first + i + 1, first + n + i + 1, first + n + i
            quad = [(p, q, r), (p, r, s)]
            faces += quad if k == 0 else [f[::-1] for f in quad]
    points = np.array(points)
    normals = np.repeat([[0, 1, 0], [0, -1, 0]], 2 * n, 0).astype(float)
    up = np.cross(points[faces[0][1]] - points[faces[0][0]], points[faces[0][2]] - points[faces[0][0]])[1]
    faces = np.array(faces)[:, ::1 if up > 0 else -1]
    follows = np.zeros((len(points), len(rig.bones)))
    follows[:, rig.index["tail"]] = 1
    rig.add(material, points, normals, points[:, [0, 2]], faces, follows)


def bird(name, span, looks, beak, fingers=0, stout=1.0):
    """`looks`: the materials of head, back, belly, upper wing, under wing,
    wing tip and tail. `span`: metres of one wing."""
    head, back, belly, above, below, tip, rear = looks
    k = span / 0.62
    p = lambda *v: np.multiply(v, k)
    rig = Rig(name)
    rig.bone("root", None, p(0, 0, 0), p(0, 0.05, 0))
    rig.bone("body", "root", p(0, 0, -0.10), p(0, 0, 0.10))
    rig.bone("head", "body", p(0, 0.02, 0.17), p(0, 0.03, 0.25))
    rig.bone("tail", "body", p(0, 0.005, -0.18), p(0, 0.005, -0.30))
    for n, s in (("l", 1), ("r", -1)):
        rig.bone(f"arm_{n}", "body", p(0.03 * s, 0.02, 0.06), p(0.27 * s, 0.03, 0.08))
        rig.bone(f"hand_{n}", f"arm_{n}", p(0.27 * s, 0.03, 0.08), p(0.62 * s, 0.02, 0.0))
    f = Flesh(rig, 0.05 * k)
    f.limb("body", p(0, 0.0, 0.09), p(0, 0.0, -0.05), 0.066 * k * stout, 0.060 * k * stout, 1.05)
    f.limb("body", p(0, 0.0, -0.05), p(0, 0.006, -0.22), 0.058 * k * stout, 0.018 * k, 1.15)
    f.limb("head", p(0, 0.018, 0.13), p(0, 0.032, 0.215), 0.046 * k, 0.037 * k)
    f.limb("head", p(0, 0.030, 0.215), p(0, 0.026, 0.245), 0.032 * k, 0.020 * k, 1.0, 0.02 * k)

    @named(head, back, belly)
    def color(c):
        front = c[:, 2] > (0.115 + 0.02 * np.sin(c[:, 0] * 90 / k)) * k
        return np.where(front, 0, np.where(c[:, 1] > 0.022 * k, 1, 2))
    coats(rig, f, 0.0065 * k, color)
    hook = Mesh()
    path = [p(0, 0.028, 0.245), p(0, 0.027, 0.275), p(0, 0.022, 0.298), p(0, 0.008, 0.308)]
    hook.tube(beak, path, np.multiply([0.014, 0.0115, 0.008, 0.002], k), 12)
    rig.put(beak, hook, "head")
    eyes(rig, "head", p(0.030, 0.040, 0.222), 0.0062 * k)
    for side in (1, -1):
        wing(rig, side, span, 0.21 * k, above, below, tip, fingers)
    tail(rig, p(0, 0.008, -0.17), 0.085 * k, 0.17 * k, rear)

    def flap(t, reach):
        pose, a = Pose(rig), 2 * np.pi * t
        up, late = np.sin(a), np.sin(a - 1.0)
        for n, s in (("l", 1), ("r", -1)):
            arm = turned([0, 0, 1], s * (6 + 30 * up) * reach)
            hand = turned([0, 0, 1], s * (-4 + 30 * up + 22 * late) * reach)
            pose.turns[f"arm_{n}"], pose.turns[f"hand_{n}"] = arm, hand
        pose.moved = np.array([0, -0.028 * k * up * reach, 0])
        return pose
    rig.clip("fly", 0.62, lambda t: flap(t, 1.0), 21)
    rig.clip("glide", 2.4, lambda t: flap(t, 0.10), 25)
    return rig


def carp(long=0.8, seed=1, colors=("koi white", "koi orange")):
    """A carp with patches of its own."""
    rig = Rig("carp")
    z = lambda t: long * (0.5 - t)
    rig.bone("root", None, [0, 0, z(0.30)], [0, 0.05, z(0.30)])
    rig.bone("front", "root", [0, 0, z(0.30)], [0, 0, z(0.02)])
    names = ["front"]
    for i, (a, b) in enumerate(((0.30, 0.50), (0.50, 0.70), (0.70, 0.86), (0.86, 1.0))):
        up = "root" if i == 0 else names[-1]
        rig.bone(f"back_{i}", up, [0, 0, z(a)], [0, 0, z(b)])
        names.append(f"back_{i}")
    n, around = 70, 28
    t = np.linspace(0, 1, n)
    tall = long * 0.125 * np.interp(t, [0, 0.03, 0.10, 0.22, 0.38, 0.6, 0.78, 0.86], [0.12, 0.42, 0.72, 0.95, 1.0, 0.72, 0.36, 0.30])
    wide = tall * np.interp(t, [0, 0.2, 0.5, 0.86], [0.95, 0.82, 0.68, 0.42])
    a = np.linspace(0, 2 * np.pi, around + 1)
    points = np.stack([np.outer(wide, np.cos(a)), np.outer(tall, np.sin(a)) + 0.01 * long, np.broadcast_to((long * (0.5 - 0.88 * t))[:, None], (n, around + 1))], -1)
    way = np.cross(np.gradient(points, axis=0), np.gradient(points, axis=1))
    way = unit(np.where((way * (points - points.mean(1, keepdims=True))).sum(-1, keepdims=True) > 0, way, -way))
    index = np.arange(n * (around + 1)).reshape(n, around + 1)
    p, q, r, s = index[:-1, :-1], index[:-1, 1:], index[1:, 1:], index[1:, :-1]
    faces = np.stack([p, r, q, p, s, r], -1).reshape(-1, 3)
    flat, normals = points.reshape(-1, 3), way.reshape(-1, 3)
    out = np.cross(flat[faces[:, 1]] - flat[faces[:, 0]], flat[faces[:, 2]] - flat[faces[:, 0]])
    if np.median((out * normals[faces[:, 0]]).sum(1)) < 0:
        faces = faces[:, ::-1]
    middle = flat[faces].mean(1)
    rng = np.random.default_rng(seed)
    spots = rng.uniform((-0.05, 0.02, -0.4), (0.05, 0.12, 0.5), (5, 3)) * long
    near = np.min([np.linalg.norm((middle - c) * (1, 0.7, 0.8), axis=1) / rng.uniform(0.07, 0.15) for c in spots], 0) / long
    marked = near + 0.12 * np.sin(middle @ rng.normal(size=3) * 60 / long) < 1

    def follows(at):
        place = 0.5 - at[:, 2] / long
        centre = np.array([0.15, 0.40, 0.60, 0.78, 0.95])
        near = np.exp(-((place[:, None] - centre) / 0.10) ** 2)
        out = np.zeros((len(at), len(rig.bones)))
        out[:, [rig.index[b] for b in names]] = near / near.sum(1, keepdims=True)
        return out

    for material, mine in zip(colors, (~marked, marked)):
        rig.add(material, flat, normals, flat[:, [2, 1]], faces[mine], follows(flat))

    def fin(outline):
        """A flat fin, both its sides."""
        c = np.asarray(outline, float) * long
        side = unit(np.cross(c[1] - c[0], c[-1] - c[0]))
        for sign in (1, -1):
            f = [(0, i, i + 1)[::sign] for i in range(1, len(c) - 1)]
            rig.add("koi fin", c, np.tile(side * sign, (len(c), 1)), c[:, [2, 1]], f, follows(c))
    fin([(0, 0.01, -0.36), (0, 0.045, -0.40), (0, 0.13, -0.52), (0, 0.15, -0.56), (0, 0.09, -0.52), (0, 0.02, -0.46)])
    fin([(0, 0.0, -0.36), (0, 0.01, -0.46), (0, -0.08, -0.53), (0, -0.13, -0.55), (0, -0.11, -0.51), (0, -0.035, -0.40)])
    fin([(0, 0.11, -0.16), (0, 0.12, 0.13), (0, 0.17, 0.10), (0, 0.19, 0.06), (0, 0.16, -0.06), (0, 0.14, -0.17)])
    for s in (1, -1):
        fin([(0.07 * s, -0.04, 0.27), (0.16 * s, -0.07, 0.24), (0.20 * s, -0.08, 0.19), (0.18 * s, -0.08, 0.15), (0.12 * s, -0.065, 0.17), (0.075 * s, -0.045, 0.22)])
        fin([(0.04 * s, -0.10, 0.02), (0.09 * s, -0.145, -0.01), (0.10 * s, -0.15, -0.05), (0.05 * s, -0.115, -0.03)])
    eyes(rig, "front", (0.052 * long, 0.03 * long, 0.425 * long), 0.013 * long)

    def swim(share):
        pose = Pose(rig)
        a = 2 * np.pi * share
        for i, (bone, reach) in enumerate(zip(names, (-4, 5, 11, 19, 30))):
            pose.turns[bone] = turned([0, 1, 0], reach * np.sin(a - 0.75 * i))
        return pose
    rig.clip("swim", 1.1, swim, 25)
    return rig
