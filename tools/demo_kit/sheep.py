"""Sheep that graze, walk and run. They look along +Z, their feet at y = 0.
Metres."""
import numpy as np

from .creature import Flesh, Rig
from .poses import SIDES, Pose
from .shapes import unit
from .wildlife import coats, eyes, named

BACK = 0.50  # the height of the middle of the body
LEGS = (("fore", 0.23), ("hind", -0.27))
# When each foot comes down, in shares of a step: one after the other when it
# walks, across when it runs.
WALK = {"hind_l": 0.0, "fore_l": 0.25, "hind_r": 0.5, "fore_r": 0.75}
TROT = {"hind_l": 0.0, "fore_r": 0.0, "hind_r": 0.5, "fore_l": 0.5}
AT_WALK, AT_TROT = 0.9, 2.6  # metres a second at which the clips fit


def sheep(coat=("fleece", "sheep dark"), seed=1, cell=0.017):
    """`coat`: its wool, and its face and legs."""
    rig, rng = Rig("sheep"), np.random.default_rng(seed)
    rig.bone("root", None, (0, BACK, 0), (0, BACK + 0.05, 0))
    rig.bone("hips", "root", (0, BACK, -0.02), (0, BACK, -0.32))
    rig.bone("chest", "root", (0, BACK, -0.02), (0, BACK + 0.01, 0.28))
    rig.bone("neck", "chest", (0, BACK + 0.07, 0.27), (0, BACK + 0.23, 0.43))
    rig.bone("head", "neck", (0, BACK + 0.23, 0.43), (0, BACK + 0.13, 0.64))
    rig.bone("tail", "hips", (0, BACK + 0.06, -0.38), (0, BACK - 0.12, -0.45))
    for n, s in SIDES:
        rig.bone(f"ear_{n}", "head", (0.045 * s, BACK + 0.245, 0.46), (0.150 * s, BACK + 0.215, 0.45))
        for leg, z in LEGS:
            back = -0.035 if leg == "hind" else 0.012
            rig.bone(f"{leg}_upper_{n}", "chest" if leg == "fore" else "hips", (0.095 * s, 0.38, z), (0.098 * s, 0.215, z + back))
            rig.bone(f"{leg}_lower_{n}", f"{leg}_upper_{n}", (0.098 * s, 0.215, z + back), (0.098 * s, 0.045, z))
            rig.bone(f"{leg}_foot_{n}", f"{leg}_lower_{n}", (0.098 * s, 0.045, z), (0.098 * s, 0.0, z + 0.02))
    f = Flesh(rig, 0.05)
    f.limb("chest", (0, BACK, 0.0), (0, BACK + 0.01, 0.20), 0.185, 0.165, 1.08)
    f.limb("hips", (0, BACK, 0.0), (0, BACK + 0.01, -0.24), 0.185, 0.175, 1.10)
    f.limb("neck", (0, BACK + 0.06, 0.25), (0, BACK + 0.19, 0.39), 0.135, 0.088)
    f.limb("tail", *rig.ends["tail"], 0.045, 0.032)
    # Locks of wool: balls half sunk into the body.
    for _ in range(330):
        way = unit(rng.normal(size=3))
        z = rng.uniform(-0.30, 0.27)
        ring = unit(np.array([way[0], way[1], 0.0])) * (0.182 - 0.05 * max(z - 0.12, 0) / 0.15)
        ends = np.array([0, 0, np.sign(z) * 0.10 * abs(way[2])]) if abs(z) > 0.22 else 0
        at = np.array([0, BACK + 0.005, z]) + ring * (1.08, 1, 1) + ends
        f.limb("chest" if z > 0 else "hips", at, at, *(rng.uniform(0.026, 0.040),) * 2, melt=0.014)
    for z, way, bone, count in ((-0.24, -1, "hips", 90), (0.20, 1, "chest", 40)):
        for _ in range(count):
            out = unit(rng.normal(size=3) * (1, 1, 0.8))
            at = np.array([0, BACK + 0.01, z]) + out * (0.185, 0.170, way * np.sign(out[2]) * 0.170)
            f.limb(bone, at, at, *(rng.uniform(0.026, 0.040),) * 2, melt=0.014)
    for _ in range(60):
        t, a = rng.uniform(0, 1), rng.uniform(0, 2 * np.pi)
        middle, r = np.array([0, BACK + 0.06, 0.25]) * (1 - t) + np.array([0, BACK + 0.19, 0.39]) * t, 0.130 - 0.045 * t
        at = middle + r * (np.cos(a) * np.array([1, 0, 0]) + np.sin(a) * np.array([0, 0.73, -0.68]))
        f.limb("neck", at, at, *(rng.uniform(0.022, 0.032),) * 2, melt=0.012)
    f.limb("head", (0, BACK + 0.215, 0.445), (0, BACK + 0.165, 0.56), 0.068, 0.050, 1.0, 0.02)
    f.limb("head", (0, BACK + 0.165, 0.56), (0, BACK + 0.135, 0.625), 0.048, 0.036, 1.08, 0.02)
    for n, s in SIDES:
        f.around(f"ear_{n}", 0.022, 0.012, melt=0.015)
        for leg, _ in LEGS:
            f.around(f"{leg}_upper_{n}", 0.062 if leg == "fore" else 0.078, 0.036, melt=0.03)
            f.around(f"{leg}_lower_{n}", 0.030, 0.021, melt=0.015)
            f.around(f"{leg}_foot_{n}", 0.026, 0.024, melt=0.012)

    @named(*coat)
    def color(c):
        head = (c[:, 2] > 0.440) & (c[:, 1] > BACK + 0.05) | (np.abs(c[:, 0]) > 0.075) & (c[:, 2] > 0.40)
        return (head | (c[:, 1] < 0.262)).astype(int)
    coats(rig, f, cell, color)
    eyes(rig, "head", (0.052, BACK + 0.205, 0.515), 0.0125)

    def step(t, beats, holds, stride, lift, bounce, nod):
        """Every foot holds for `holds` of a step, and goes back `stride` metres
        meanwhile."""
        p, a = Pose(rig), 2 * np.pi * t
        p.moved = np.array([0, bounce * np.cos(2 * a), 0])
        p.lean("neck", (1, 0, 0), nod * np.sin(2 * a))
        p.lean("head", (1, 0, 0), -0.7 * nod * np.sin(2 * a))
        p.lean("tail", (0, 1, 0), 9 * np.sin(2 * a))
        p.lean("hips", (0, 1, 0), 2.5 * np.sin(a))
        p.lean("chest", (0, 1, 0), 2.0 * np.sin(a))
        for leg, _ in LEGS:
            for n, _ in SIDES:
                name = f"{leg}_{n}"
                at = (t - beats[name]) % 1
                swing = np.clip((at - holds) / (1 - holds), 0, 1)
                along = 0.5 - at / holds if at < holds else -0.5 + (1 - np.cos(np.pi * swing)) / 2
                foot = rig.ends[f"{leg}_foot_{n}"][0] + (0, lift * np.sin(np.pi * swing), along * stride)
                # The knee points forward, the hock backward.
                p.reach(f"{leg}_upper_{n}", f"{leg}_lower_{n}", f"{leg}_foot_{n}", foot, (0, 0, 1 if leg == "fore" else -1))
                p.aim(f"{leg}_foot_{n}", (0, -0.045 + 0.02 * np.sin(np.pi * swing), 0.02 - 0.05 * np.sin(np.pi * swing)))
        return p

    def graze(t):
        """The nose in the grass, now and then a step aside with the head."""
        p, a = Pose(rig), 2 * np.pi * t
        p.lean("neck", (1, 0, 0), 92 + 3 * np.sin(5 * a))
        p.lean("head", (1, 0, 0), -34 + 7 * np.sin(9 * a))
        p.lean("neck", (0, 1, 0), 16 * np.sin(a))
        p.lean("tail", (0, 1, 0), 20 * np.sin(6 * a) * max(np.sin(a), 0))
        for n, s in SIDES:
            p.lean(f"ear_{n}", (0, 0, 1), 12 * s * max(np.sin(7 * a), 0))
        return p

    def look(t):
        p, a = Pose(rig), 2 * np.pi * t
        p.lean("neck", (0, 1, 0), 24 * np.sin(a) * abs(np.sin(a)))
        p.lean("neck", (1, 0, 0), -4 + 2 * np.sin(2 * a))
        p.lean("head", (1, 0, 0), 3 * np.sin(8 * a))
        p.lean("tail", (0, 1, 0), 14 * np.sin(5 * a))
        return p

    def clip(name, speed, holds, stride, *more):
        rig.clip(name, stride / holds / speed, lambda t: step(t, *more[:1], holds, stride, *more[1:]), 25)
    clip("walk", AT_WALK, 0.62, 0.34, WALK, 0.055, 0.006, 5)
    clip("trot", AT_TROT, 0.46, 0.46, TROT, 0.085, 0.022, 3)
    rig.clip("graze", 7.0, graze, 57)
    rig.clip("look", 5.0, look, 33)
    return rig


def graph(path):
    """It goes by its speed, and lowers its head a moment after it stopped."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"""(
    parameters: {{"speed": (source: Some(Speed), smooth_secs: 0.15)}},
    layers: [(
        name: "Body",
        states: [
            (name: "Graze", motion: Clip("graze"), transitions: [(to: "Go", when: [Greater("speed", 0.25)], blend_secs: 0.35)]),
            (
                name: "Look",
                motion: Clip("look"),
                looping: false,
                transitions: [
                    (to: "Go", when: [Greater("speed", 0.25)], blend_secs: 0.2),
                    (to: "Graze", exit_time: Some(0.9), blend_secs: 0.8),
                ],
            ),
            (
                name: "Go",
                motion: Blend1D(parameter: "speed", points: [(at: {AT_WALK}, clip: "walk"), (at: {AT_TROT}, clip: "trot")]),
                transitions: [(to: "Look", when: [Less("speed", 0.12)], blend_secs: 0.3)],
            ),
        ],
    )],
)
""")
