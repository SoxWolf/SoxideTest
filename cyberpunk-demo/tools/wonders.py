"""Smoke, fire, running water, cloth, ropes and the robot dog: what is
simulated rather than played back."""
import shutil

import numpy as np

from demo_kit import city, street
from demo_kit.shapes import turn
from demo_kit.scene import place, spin
from ground import FIXED, KERB, cuboid, mesh

ALLEY = (16.0, 1.0)  # its middle, between two houses of the east block


def steam(s, store):
    s.add("air of the alley", place((13.6, KERB + 2.7, 1.0)), "gas_volume: Some((size: (9.6, 5.4, 6.0), cell: 0.15, thickness: 2.2, soot: (0.06, 0.055, 0.05), vapour: (0.80, 0.82, 0.86), fade: 7.0))")
    s.add("steam from below", place((9.6, KERB + 0.25, 2.2)), "gas_emitter: Some((radius: 0.35, smoke: 0.0, vapour: 2.6, heat: 0.20, speed: 1.3))")
    s.add("steam of the pots", place((10.5, KERB + 1.5, -0.4)), "gas_emitter: Some((radius: 0.22, smoke: 0.0, vapour: 2.2, heat: 0.22, speed: 0.7))")


def fire(s, store):
    """A drum somebody warms their hands at, under a sheet against the rain."""
    x, z = 16.6, 2.4
    s.mesh("burning drum", *store.get("drum", street.drum), (x, KERB, z), 0, 1.0, FIXED,
           "collider: Some((shape: Compound([(translation: (0.0, 0.3, 0.0), rotation: (0.0, 0.0, 0.0, 1.0), shape: Cuboid(half_extents: (0.26, 0.3, 0.26)))]), restitution: 0.05, friction: 0.7))")
    s.add("fire", place((x, KERB + 0.86, z), scale=(0.44, 0.22, 0.44)), FIXED, cuboid((1, 1, 1)), "flammable: Some((cell: 0.12, resistance: 2.0, burn_seconds: 0.0, lit: true, light: 1.4))")
    s.mesh("sheet of iron", *store.get("sheet of iron", sheet), (x, 3.4, z - 0.6), 0, 1.0, FIXED, cuboid((4.4, 0.05, 3.0)))


def sheet():
    m = city.new()
    for k in range(18):
        m.box("steel worn", (-2.08 + 0.245 * k, 0.02 * (k % 2), 0), (0.25, 0.012, 3.0))
    for x in (-2.1, 2.1):
        m.box("iron dark", (x, -0.04, 0), (0.06, 0.06, 3.0))
    return m


def water(s, store):
    """A pipe that has burst: what comes out runs over the pavement."""
    x, z = 18.4, -0.9
    m = lambda: pipes()
    s.mesh("burst pipe", *store.get("burst pipe", m), (x, KERB, -1.35), 0)
    s.add("puddle", place((x - 0.4, KERB + 1.35, z + 0.85)), "liquid_volume: Some((size: (4.8, 2.7, 3.6), cell: 0.1, fill_to: (0.0, 0.0, 0.0), max_particles: 45000, walls: false, color: (0.01, 0.05, 0.06), foam: 0.8))")
    s.add("leak", place((x, KERB + 2.1, z - 0.1), spin(180, 62)), "liquid_tap: Some((open: true, action: Pour(flow: 26.0, speed: 3.4), radius: 0.06))")


def pipes():
    m = city.new()
    m.tube("pipe", [(-1.6, 0.4, 0.0), (-1.6, 2.1, 0.0), (1.8, 2.1, 0.0), (1.8, 5.5, 0.0)], 0.13, 12)
    m.lathe("steel worn", [(0.0, 0.0), (0.17, 0.0), (0.17, 0.1), (0.0, 0.1)], (0.0, 2.1, 0.12), 16, turn(90, "x"))
    m.tube("pipe", [(0.0, 2.1, 0.0), (0.0, 2.1, 0.32)], 0.07, 10)
    return m


def cloth(s, store):
    for k, (x, y, z, yaw, size, color) in enumerate([(-3.4, 14.2, -27.85, 0, (2.2, 6.0), "cloth red"), (3.4, 14.2, -27.85, 0, (2.2, 6.0), "cloth red"), (12.1, 8.6, 6.2, 90, (1.6, 3.4), "cloth blue"),
                                                      (17.0, 6.4, 1.0, 0, (3.2, 1.8), "cloth pale"), (-12.0, 7.6, -27.2, 90, (1.5, 3.6), "cloth red"), (12.1, 9.4, -20.6, 90, (1.5, 3.8), "cloth blue")]):
        s.add(f"banner {k + 1}", place((x, y - size[1] / 2 + 1.0, z), spin(yaw)), f'cloth: Some((size: ({size[0]}, {size[1]}), cells: ({max(6, int(size[0] * 4))}, {max(6, int(size[1] * 3.4))}), weight: 0.25, material: "materials/{color}.soxmaterial"))')
    s.add("breeze", place((0, 8, 0)), "wind_source: Some((kind: Directional((0.35, 1.0)), speed: 3.0, radius: 12.0, active: true))")


def ropes(s, store):
    """Lanterns on cables over the alley and the plaza; the wind swings them."""
    lamp = store.get("lantern", lantern)
    rng = np.random.default_rng(8)
    lines = [((12.6, 6.2, 3.3), (12.6, 6.4, -1.3)), ((16.0, 6.8, 3.4), (16.0, 6.6, -1.4)), ((20.0, 6.4, 3.4), (20.0, 6.9, -1.4)), ((-13.0, 7.2, 9.4), (-13.0, 7.4, -25.8)), ((-18.0, 7.0, 9.4), (-18.0, 7.2, -25.8))]
    n = 0
    for k, (a, b) in enumerate(lines):
        a, b = np.array(a), np.array(b)
        long = np.linalg.norm(b - a) * 1.03
        s.add(f"cable {k + 1}", place(a), f'rope: Some((length: {long:.2f}, thickness: 0.02, segments: {max(8, int(long * 0.8))}, end: Held(({b[0] - a[0]:.3f}, {b[1] - a[1]:.3f}, {b[2] - a[2]:.3f})), material: "materials/rubber.soxmaterial"))')
        count = max(1, int(long / 4.4))
        for i in range(count):
            n += 1
            t = (i + 0.5) / count
            at = a + (b - a) * t - [0, 0.16 * long * 0.6 * 4 * t * (1 - t) * 0.6 + 0.15, 0]
            s.add(f"lantern cord {n}", place(at), f'rope: Some((length: 0.5, thickness: 0.015, segments: 2, end: Tied(to: Tag("Lantern {n}"), at: (0.0, 0.30, 0.0)), material: "materials/rubber.soxmaterial"))')
            s.mesh(f"lantern {n}", *lamp, at - [0, 0.8, 0], rng.uniform(0, 90), 1.0, f'tags: ["Lantern {n}"]',
                   "rigid_body: Some((kind: Dynamic, mass: 0.6, motion: (linear_damping: 0.6, angular_damping: 1.5)))", "collider: Some((shape: Ball(radius: 0.2), restitution: 0.1, friction: 0.5))",
                   "point_light: Some((color: (1.0, 0.20, 0.06), intensity: 5.0, range: 7.0))")


def lantern():
    m = city.new()
    city.lantern(m, (0, 0, 0), 0.21)
    return m


def dog(s, contents):
    """It has learned to walk (`robot-demo`), and patrols the plaza."""
    source = contents.parent.parent / "robot-demo" / "contents"
    names = ["robot paint", "robot dark", "gap", "trim", "window", "alloy", "robot eye", "chrome", "robot light", "frame metal", "iron dark", "rubber"]
    for name in names:
        if not (contents / "materials" / f"{name}.soxmaterial").exists():
            shutil.copy(source / "materials" / f"{name}.soxmaterial", contents / "materials")
    s.add("robot dog", place((-16.0, KERB, 2.0), spin(0)), mesh("meshes/robot.glb", names), 'physical_body: Some((brain: "robot.soxbrain", mass: 32.0))', 'scripts: Some([(path: "logic/patrol.rhai")])')
    s.add("robot dog lamp", place((-16.0, 1.4, 2.0)), "point_light: Some((color: (1.0, 0.25, 0.1), intensity: 4.0, range: 5.0))")


def sounds(s):
    for name, path in (("music", "music/night.soxmusic"), ("rain", "sounds/rain.soxsound"), ("hum", "sounds/hum.soxsound")):
        s.add(f"sound of {name}" if name != "music" else name, place(), f'audio_source: Some((clip_path: "{path}", spatial: false))')


def build(s, store, contents):
    sounds(s)
    steam(s, store)
    fire(s, store)
    water(s, store)
    cloth(s, store)
    ropes(s, store)
    dog(s, contents)
