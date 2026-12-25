"""Geckos that crawl, and butterflies. They look along +Z. Metres.

A gecko stands on y = 0, its middle above the origin; a butterfly has its
body there."""
import numpy as np

from .creature import Flesh, Rig, turned
from .poses import SIDES, Pose
from .shapes import Mesh, unit
from .wildlife import coats, eyes, named

LEGS = (("front", 0.075, 0.0), ("hind", -0.085, 0.5))  # where along the body, and when in the step
STRIDE = 0.15  # metres a foot goes back while it holds


def spots(points, color, seed):
    """Which places a pattern of `color` covers."""
    rng = np.random.default_rng(seed)
    if color == "bands":
        return np.sin(points[:, 2] * 95 + 1.2 * np.sin(points[:, 0] * 60)) > 0.45
    at = np.column_stack([rng.uniform(-0.032, 0.032, 60), np.full(60, 0.075), rng.uniform(-0.32, 0.20, 60)])
    r = rng.uniform(0.0035, 0.0075, 60)
    return (np.linalg.norm((points[:, None] - at) * (1, 0.35, 1), axis=2) < r).any(1)


def gecko(colors, pattern="spots", seed=1):
    """`colors`: back, pattern and belly. About 0.6 m from nose to tail."""
    back, marks, belly = colors
    rig = Rig("gecko")
    h = 0.050
    rig.bone("root", None, (0, h, 0), (0, h + 0.03, 0))
    rig.bone("hips", "root", (0, h, -0.01), (0, h, -0.10))
    rig.bone("chest", "root", (0, h, -0.01), (0, h, 0.09))
    rig.bone("head", "chest", (0, h + 0.004, 0.105), (0, h + 0.008, 0.195))
    names, z = [], -0.10
    for i, long in enumerate((0.07, 0.07, 0.07, 0.07)):
        rig.bone(f"tail_{i}", names[-1] if names else "hips", (0, h - 0.008 * i, z), (0, h - 0.008 * (i + 1), z - long))
        names.append(f"tail_{i}")
        z -= long
    for leg, z, _ in LEGS:
        for n, s in SIDES:
            out = 0.012 if leg == "front" else -0.012
            rig.bone(f"{leg}_upper_{n}", "chest" if leg == "front" else "hips", (0.028 * s, h, z), (0.078 * s, h + 0.012, z + out))
            rig.bone(f"{leg}_lower_{n}", f"{leg}_upper_{n}", (0.078 * s, h + 0.012, z + out), (0.118 * s, 0.010, z + 2.2 * out))
            rig.bone(f"{leg}_foot_{n}", f"{leg}_lower_{n}", (0.118 * s, 0.010, z + 2.2 * out), (0.145 * s, 0.006, z + 2.6 * out))
    f = Flesh(rig, 0.022)
    f.limb("chest", (0, h, 0.0), (0, h + 0.002, 0.085), 0.033, 0.026, 1.25)
    f.limb("hips", (0, h, 0.0), (0, h, -0.10), 0.034, 0.024, 1.25)
    f.limb("chest", (0, h + 0.002, 0.085), (0, h + 0.004, 0.115), 0.024, 0.021, 1.15)
    f.limb("head", (0, h + 0.006, 0.130), (0, h + 0.004, 0.158), 0.029, 0.024, 1.3)
    f.limb("head", (0, h + 0.003, 0.155), (0, h - 0.002, 0.196), 0.022, 0.011, 1.45, 0.015)
    for i, (name, r) in enumerate(zip(names, (0.022, 0.019, 0.014, 0.009))):
        f.around(name, r, (0.019, 0.014, 0.009, 0.003)[i], 1.15)
    for leg, _, _ in LEGS:
        for n, s in SIDES:
            f.around(f"{leg}_upper_{n}", 0.014, 0.011, melt=0.012)
            f.around(f"{leg}_lower_{n}", 0.0105, 0.008, melt=0.010)
            heel, tip = rig.ends[f"{leg}_foot_{n}"]
            f.limb(f"{leg}_foot_{n}", heel, heel + (tip - heel) * 0.3, 0.010, 0.009, melt=0.008)
            for toe in range(5):
                a = np.radians(-72 + 36 * toe + (8 if leg == "front" else -8))
                way = np.array([s * np.cos(a), 0, np.sin(a)])
                end = np.array([heel[0], 0.006, heel[2]]) + way * 0.034
                f.limb(f"{leg}_foot_{n}", heel, end, 0.0045, 0.0045, melt=0.006)
                f.limb(f"{leg}_foot_{n}", end, end + way * 0.004, 0.0075, 0.0075, melt=0.005)

    @named(back, marks, belly)
    def color(c):
        low = (c[:, 1] < h - 0.012 - 0.15 * np.clip(-0.10 - c[:, 2], 0, 1)) & (np.abs(c[:, 0]) < 0.040)
        return np.where(low, 2, np.where(spots(c, pattern, seed) & (c[:, 1] > h - 0.005) & (np.abs(c[:, 0]) < 0.05), 1, 0))
    coats(rig, f, 0.0036, color)
    eyes(rig, "head", (0.029, h + 0.018, 0.152), 0.0088)

    def crawl(t, reach):
        p, a = Pose(rig), 2 * np.pi * t
        bend = 13 * reach
        p.lean("chest", (0, 1, 0), bend * np.cos(a))
        p.lean("hips", (0, 1, 0), -bend * np.cos(a))
        p.lean("head", (0, 1, 0), -0.8 * bend * np.cos(a))
        for i, name in enumerate(names):
            p.lean(name, (0, 1, 0), (9 + 5 * i) * (0.25 + 0.75 * reach) * np.sin(a - 0.8 * i - 0.6))
        for leg, _, late in LEGS:
            for n, s in SIDES:
                at = (t + late + (0.5 if s < 0 else 0.0)) % 1
                rest = rig.ends[f"{leg}_foot_{n}"][0]
                # It holds for 0.6 of the step, and swings for the rest.
                swing = np.clip((at - 0.6) / 0.4, 0, 1)
                z = 0.5 - at / 0.6 if at < 0.6 else -0.5 + (1 - np.cos(np.pi * swing)) / 2
                foot = rest + (0.006 * s * np.sin(np.pi * swing), 0.030 * reach * np.sin(np.pi * swing), z * STRIDE * 0.62 * reach)
                p.reach(f"{leg}_upper_{n}", f"{leg}_lower_{n}", f"{leg}_foot_{n}", foot, (0.3 * s, 1, 0))
                # The sole stays flat on what it holds.
                p.aim(f"{leg}_foot_{n}", rig.ends[f"{leg}_foot_{n}"][1] - rest)
        return p

    def rest(t):
        p, a = crawl(0.3, 0.12), 2 * np.pi * t
        p.lean("head", (0, 1, 0), 14 * np.sin(a) * abs(np.sin(a)))
        p.lean("head", (1, 0, 0), -5 - 4 * np.cos(2 * a))
        return p
    # One step of the clip covers what the feet go back over the 0.6 of it
    # that they hold: STRIDE * 0.62 / 0.6 metres.
    ground = STRIDE * 0.62 / 0.6
    rig.clip("creep", ground / 0.4, lambda t: crawl(t, 1.0), 25)
    rig.clip("run", ground / 1.6, lambda t: crawl(t, 1.0), 25)
    rig.clip("rest", 3.0, rest, 41)
    return rig


def graph(path):
    """Which clip a gecko plays: by its speed, so that its feet do not slide."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("""(
    parameters: {"speed": (source: Some(Speed), smooth_secs: 0.06)},
    layers: [(
        name: "Body",
        states: [
            (name: "Rest", motion: Clip("rest"), transitions: [(to: "Crawl", when: [Greater("speed", 0.12)], blend_secs: 0.12)]),
            (
                name: "Crawl",
                motion: Blend1D(parameter: "speed", points: [(at: 0.4, clip: "creep"), (at: 1.6, clip: "run")]),
                transitions: [(to: "Rest", when: [Less("speed", 0.07)], blend_secs: 0.2)],
            ),
        ],
    )],
)
""")


def butterfly(span=0.13, colors=("wing blue", "wing dark")):
    """`span`: metres of one wing; two pairs of wings that beat together."""
    rig, k = Rig("butterfly"), span / 0.13
    rig.bone("root", None, (0, 0, 0), (0, 0.02, 0))
    for n, s in SIDES:
        rig.bone(f"wing_{n}", "root", (0, 0, 0), (span * s, 0, 0))
    # A skin wants four bones to choose from.
    rig.bone("tail", "root", (0, 0, 0), (0, 0, -0.045 * k))
    body = Mesh()
    body.lathe("bird eye", [(0.0, -0.045 * k), (0.005 * k, -0.03 * k), (0.004 * k, 0.0), (0.008 * k, 0.012 * k), (0.006 * k, 0.03 * k), (0.007 * k, 0.038 * k), (0.0, 0.046 * k)],
               sides=10, rotation=np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float), crease=80)
    for s in (-1, 1):
        body.tube("bird eye", [(0.003 * s, 0.004, 0.044 * k), (0.016 * s * k, 0.014 * k, 0.07 * k), (0.028 * s * k, 0.018 * k, 0.085 * k)], 0.0009 * k, 5)
    rig.put("bird eye", body, "root")
    fore = np.array([(0.0, 0.018), (0.35, 0.062), (0.75, 0.098), (0.98, 0.100), (1.0, 0.080), (0.90, 0.045), (0.80, 0.012), (0.45, -0.002), (0.0, 0.0)])
    hind = np.array([(0.0, 0.004), (0.45, 0.0), (0.74, -0.008), (0.80, -0.040), (0.66, -0.078), (0.42, -0.100), (0.22, -0.085), (0.08, -0.045), (0.0, -0.015)])
    for n, s in SIDES:
        follows = lambda c: np.eye(len(rig.bones))[np.full(len(c), rig.index[f"wing_{n}"])]
        for outline, high in ((fore, 0.0015), (hind, 0.0)):
            edge = np.column_stack([outline[:, 0] * span * s, np.full(len(outline), high), outline[:, 1] * k])
            middle = edge.mean(0) * (0.92, 1, 1)
            for name, inner, outer in ((colors[0], 0.0, 0.80), (colors[1], 0.80, 1.0)):
                rows = np.concatenate([middle + (edge - middle) * inner, middle + (edge - middle) * outer])
                m = len(edge)
                quads = [f for i in range(m) for j in [(i + 1) % m] for f in ((i, j, m + j), (i, m + j, m + i))]
                for sign in (1, -1):
                    normal = np.cross(rows[quads[1][1]] - rows[quads[1][0]], rows[quads[1][2]] - rows[quads[1][0]])[1]
                    faces = np.array(quads)[:, ::1 if (normal > 0) == (sign > 0) else -1]
                    rig.add(name, rows + (0, sign * 0.0004, 0), np.tile((0.0, sign, 0.0), (len(rows), 1)), rows[:, [0, 2]], faces, follows(rows))

    def flap(t):
        pose, a = Pose(rig), 2 * np.pi * t
        for n, s in SIDES:
            pose.turns[f"wing_{n}"] = turned((0, 0, 1), s * (18 + 52 * np.sin(a)))
        pose.moved = np.array([0, -0.018 * k * np.sin(a), 0])
        return pose
    rig.clip("flutter", 0.16, flap, 13)
    return rig
