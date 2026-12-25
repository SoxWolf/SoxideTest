#!/usr/bin/env python3
"""Writes the demo's vehicles, track and scene.

    python3 tools/make_track.py            # everything
    python3 tools/make_track.py --scene    # all but the textures

Needs numpy and Pillow, and the people of `make_people.py`. Cars, houses and
hills are made of numbers: change them here or in `../../tools/demo_kit` and
run it again. The `.soxentity` files of the vehicles are written once and then
left alone, so that what is tuned in the editor stays: delete one to get the
original back.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import cars, farm, lorry, nature, palette, planting, racing, surfaces, village as v  # noqa: E402
from demo_kit.bodywork import Shell, outline  # noqa: E402
from demo_kit.scene import Scene, material, number, place, spin, triple  # noqa: E402
from demo_kit.shapes import materials_of, turn  # noqa: E402

CONTENTS = HERE.parent / "contents"
PLANTS = HERE.parent.parent / "foliage-demo" / "contents" / "meshes"
ROAD = 6.0  # half its width
WARM = (1.0, 0.62, 0.30)

# Middle of the road; the paddock lies around the origin.
CORNERS = [(0, 22), (45, 24), (84, 14), (104, -18), (92, -54), (58, -66), (40, -44), (14, -40),
           (-8, -64), (-34, -92), (-72, -88), (-92, -56), (-72, -28), (-84, 6), (-66, 34), (-34, 26)]


# --- The land -------------------------------------------------------------------

def loop(points, steps):
    """A smooth closed line through `points` (Catmull-Rom)."""
    p, out = np.array(points, float), []
    for i in range(len(p)):
        a, b, c, d = (p[(i + k) % len(p)] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, steps, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return np.array(out)


WAY = racing.Way(loop(CORNERS, 16))
START = 9.0  # where the race starts, in metres along the way


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def outside(x, z, low, high):
    """How far places are outside a rectangle."""
    return np.maximum(np.maximum(low[0] - x, x - high[0]), np.maximum(low[1] - z, z - high[1]))


def level(x, z):
    """0 in the paddock, the village and by the workshop, 1 well outside."""
    return smooth(np.minimum(outside(x, z, (-34, -32), (34, 28)) / 22, np.minimum(outside(x, z, (-54, -26), (-30, 12)), outside(x, z, (30, -30), (56, 8))) / 14))


def height(x, z):
    slow = 2.6 * np.sin(x * 0.031 + 0.6) * np.cos(z * 0.027 - 0.4)
    hills = 3.0 * np.sin(x * 0.083 + z * 0.02) * np.sin(z * 0.071 + 1.3) + 1.5
    bumps = 0.28 * np.sin(x * 1.05) * np.sin(z * 0.9 + 0.5 * x)
    rough = smooth((WAY.far(x, z) - ROAD - 2.0) / 16.0)
    far = np.hypot(x, z)
    mountains = (70 + 26 * nature.bumps(x, z, 260, 3)) * smooth((far - 150) / 330)
    return level(x, z) * (slow + rough * (hills + rutted(x, z) * bumps)) + mountains


def rutted(x, z):
    """1 on the bare, bumpy ground for the buggy."""
    return smooth(np.minimum(x + 70.0, -20.0 - x) / 8.0) * smooth(np.minimum(z + 72.0, -34.0 - z) / 8.0)


YARD = outline((-32, -30), (32, -30), (32, 18), (-32, 18), round=1.2)


def land():
    lines = nature.lines(620, (-160, 160), 1.6, 26)

    @nature.surfaces_by(["meadow"])
    def grass(x, y, z):
        return np.zeros(x.shape, int)

    skin = Shell.of(nature.land(height, lines, lines, grass), "meadow")
    skin.paint("hills", "top", lambda x, z: 168 - np.hypot(x, z), "top", -2)
    track = lambda x, z: 0.42 - rutted(x, z) + 0.20 * nature.bumps(x, z, 9, 4)
    skin.paint("earth", "top", track, "top", -2)
    skin.paint("earth", "top", lambda x, z: WAY.far(x, z) - ROAD - 1.0 - 0.35 * nature.bumps(x, z, 6, 5), "top", -2)
    # Trodden ground from the yard to the houses and the workshop.
    for low, high in (((-41, -27), (-31, 13)), ((31, -23), (39, 3))):
        skin.paint("cobbles", "top", outline(low, (high[0], low[1]), high, (low[0], high[1]), round=1.5), "top", -2)
    skin.paint("asphalt", "top", YARD, "top", -2)
    for i in range(8):
        x = -20.0 + i * 5.0
        skin.paint("road paint", "top", outline((x - 0.06, -4), (x + 0.06, -4), (x + 0.06, 5), (x - 0.06, 5)), "top", -2)
    skin.paint("under the road", "top", lambda x, z: WAY.far(x, z) - ROAD + 0.35, "top", -2)
    skin.leave_out("under the road")
    m = v.mesh(1)
    skin.into(m)
    return m


# --- The vehicles ----------------------------------------------------------------

PAINTS = {"car": {"paint": "paint red", "paint stripe": "paint cream"}, "rival": {"paint": "paint cream", "paint stripe": "paint green"},
          "kart": {"paint": "paint yellow", "paint stripe": "paint black"}, "buggy": {"paint": "paint orange", "paint stripe": "paint white", "paint spring": "paint yellow"},
          "truck": {"paint": "paint blue", "paint stripe": "paint cream", "paint wheel": "paint cream"}}
EVERY = {"paint board": "paint white", "paint ink": "paint black"}


def save(name, mesh):
    mesh.write(CONTENTS / "meshes" / f"{name}.glb")


def mesh(name, colors=()):
    swap = {**EVERY, **PAINTS.get(colors, {})}
    names = ", ".join(f'Some("materials/{swap.get(m, m)}.soxmaterial")' for m in materials_of(CONTENTS / "meshes" / f"{name}.glb"))
    return f'mesh3d: Some((mesh_path: Some("meshes/{name}.glb"), materials: [{names}]))'


def vehicle_meshes():
    save("car", cars.coupe("7"))
    save("rival", cars.coupe("4"))
    save("kart", cars.kart("27"))
    save("buggy", cars.buggy())
    save("truck", lorry.lorry())
    save("trailer", lorry.trailer())
    for name, wheel in (("car", cars.coupe_wheel), ("kart", cars.kart_wheel), ("buggy", cars.buggy_wheel), ("truck", lorry.lorry_wheel)):
        save(f"wheel_{name}", wheel())


def entity(name, *parts, children=(), indent=0):
    pad = "    " * (indent + 1)
    lines = [f'name: "{name}"', *parts]
    if children:
        inner = "".join(f"{pad}    {c},\n" for c in children)
        lines.append(f"children: [\n{inner}{pad}]")
    return "(\n" + "".join(f"{pad}{line}\n" if line.startswith("//") else f"{pad}{line},\n" for line in lines) + "    " * indent + ")"


def solid(half, at=(0, 0, 0), friction=0.5):
    nums = lambda v: ", ".join(f"{c:.4g}" if "." in f"{c:.4g}" else f"{c:.1f}" for c in map(float, v))
    shape = f"Cuboid(half_extents: ({nums(half)}))"
    if any(at):
        shape = f"Compound([(translation: ({nums(at)}), rotation: (0.0, 0.0, 0.0, 1.0), shape: {shape})])"
    return f"collider: Some((shape: {shape}, restitution: 0.0, friction: {friction}))"


def wheels(name, spots):
    """`spots`: (label, x, y, z, what the wheel does)."""
    return [entity(f"Wheel {label}", place((x, y, z)), mesh(name, name.removeprefix("wheel_")), f"wheel: Some(({does}))", indent=2)
            for label, x, y, z, does in spots]


def four(x, y, front, rear, steer="steers: 1.0", drive="drives: true, handbrake: true"):
    return [("front left", -x, y, front, steer), ("front right", x, y, front, steer),
            ("rear left", -x, y, rear, drive), ("rear right", x, y, rear, drive)]


def vehicle_files():
    files = {
        "car": entity(
            "Car", 'tags: ["Vehicle"]', place(), mesh("car", "car"),
            "rigid_body: Some((kind: Dynamic, mass: 1250.0))", solid((0.86, 0.32, 2.05), (0, 0.06, 0)),
            "vehicle: Some((engine: (torque: 420.0, max_rpm: 7000.0, peak_rpm: 4500.0), drag: 0.42, downforce: 0.4))",
            children=wheels("wheel_car", four(0.78, -0.24, -1.3, 1.32))),
        "rival": entity(
            "Rival", 'tags: ["Vehicle"]', place(), mesh("rival", "rival"),
            "rigid_body: Some((kind: Dynamic, mass: 1250.0))", solid((0.86, 0.32, 2.05), (0, 0.06, 0)),
            "vehicle: Some((engine: (torque: 420.0, max_rpm: 7000.0, peak_rpm: 4500.0), drag: 0.42, downforce: 0.4))",
            'scripts: Some([(path: "logic/laps.rhai")])',
            children=wheels("wheel_car", four(0.78, -0.24, -1.3, 1.32))),
        "truck": entity(
            "Truck", 'tags: ["Vehicle", "Vehicle.Truck"]', place(), mesh("truck", "truck"),
            "rigid_body: Some((kind: Dynamic, mass: 7500.0))",
            "collider: Some((shape: Compound([(translation: (0.0, 0.7, -2.4), rotation: (0.0, 0.0, 0.0, 1.0), "
            "shape: Cuboid(half_extents: (1.2, 1.15, 0.9))), (translation: (0.0, 0.0, 1.0), rotation: (0.0, 0.0, 0.0, 1.0), "
            "shape: Cuboid(half_extents: (1.2, 0.35, 2.4)))]), restitution: 0.0, friction: 0.5))",
            "vehicle: Some((engine: (torque: 1600.0, idle_rpm: 600.0, peak_rpm: 1400.0, max_rpm: 2600.0), "
            "gearbox: (gears: [7.5, 4.6, 3.0, 2.0, 1.35, 1.0], reverse: 7.0, final_drive: 4.6, shift_secs: 0.35), "
            "suspension: (frequency: 1.6, damping: 0.5, up: 0.15, down: 0.15, anti_roll: 0.5), "
            "tires: (grip: 0.95), steering: (angle: 38.0, secs: 0.5), drag: 4.0, body_roll: 0.35, "
            "seat: (at: (-0.6, 0.9, -2.3), exit: (-2.1, 0.4, -2.3)), camera: (distance: 13.0, height: 2.4)))",
            children=wheels("wheel_truck", four(1.0, -0.5, -2.35, 1.9))),
        "trailer": entity(
            "Trailer", place(), mesh("trailer", "trailer"),
            "rigid_body: Some((kind: Dynamic, mass: 900.0))", solid((1.1, 0.25, 1.9), (0, 0.2, 0)),
            "// No engine: it only rolls and brakes.",
            "vehicle: Some((engine: (torque: 0.0), suspension: (up: 0.1, down: 0.1), drag: 0.6))",
            'joint: Some((kind: Ball, target: Tag("Vehicle.Truck"), local_anchor: (0.0, -0.06, -2.9), target_anchor: (0.0, -0.2, 3.7)))',
            children=wheels("wheel_car", [("left", -1.0, -0.24, 0.35, "handbrake: true"),
                                          ("right", 1.0, -0.24, 0.35, "handbrake: true")])),
        "kart": entity(
            "Kart", 'tags: ["Vehicle"]', place(), mesh("kart", "kart"),
            "rigid_body: Some((kind: Dynamic, mass: 170.0))", solid((0.55, 0.08, 0.95)),
            "vehicle: Some((engine: (torque: 42.0, idle_rpm: 2000.0, peak_rpm: 9000.0, max_rpm: 13000.0), "
            "gearbox: (gears: [1.0], reverse: 1.0, final_drive: 8.0, lock: 1.0), "
            "suspension: (frequency: 4.0, damping: 0.6, up: 0.04, down: 0.04), tires: (grip: 1.5, slip_angle: 6.0), "
            "steering: (angle: 28.0, secs: 0.15), drag: 0.35, body_roll: 0.2, "
            "seat: (at: (0.0, 0.5, 0.2), exit: (-1.4, 0.8, 0.0), visible: true), camera: (distance: 4.0, height: 0.7)))",
            children=wheels("wheel_kart", four(0.62, 0.0, -0.62, 0.62))),
        "buggy": entity(
            "Buggy", 'tags: ["Vehicle"]', place(), mesh("buggy", "buggy"),
            "rigid_body: Some((kind: Dynamic, mass: 750.0))",
            "collider: Some((shape: Compound([(translation: (0.0, 0.08, -0.1), rotation: (0.0, 0.0, 0.0, 1.0), "
            "shape: Cuboid(half_extents: (0.6, 0.22, 1.55))), (translation: (0.0, 0.7, 0.25), rotation: (0.0, 0.0, 0.0, 1.0), "
            "shape: Cuboid(half_extents: (0.55, 0.45, 0.45)))]), restitution: 0.0, friction: 0.5))",
            "// Soft and long springs, all four wheels driven.",
            "vehicle: Some((engine: (torque: 230.0), suspension: (frequency: 1.3, damping: 0.35, up: 0.3, down: 0.25, anti_roll: 0.1), "
            "gearbox: (gears: [3.8, 2.4, 1.6, 1.15], lock: 0.7), tires: (grip: 1.2, slide_grip: 0.9, slip_angle: 12.0), drag: 0.7, "
            "seat: (at: (-0.29, 0.62, 0.2), exit: (-1.7, 0.5, 0.0), visible: true), camera: (distance: 6.0, height: 1.0)))",
            children=wheels("wheel_buggy", four(0.88, -0.14, -1.15, 1.2, "steers: 1.0, drives: true"))),
    }
    for name, text in files.items():
        path = CONTENTS / "entities" / f"{name}.soxentity"
        if not path.exists():
            path.write_text(text + "\n")


# --- The scene -------------------------------------------------------------------

FIXED = "rigid_body: Some((kind: Fixed, mass: 0.0))"
AS_DRAWN = "collider: Some((shape: Mesh(convex: false), restitution: 0.0, friction: 0.5))"


def surroundings(s, thing):
    """The village on one side of the paddock, the workshop on the other."""
    houses = {"gable house": v.house(7.0, 7.0, 2, 3.0, seed=1, dark=0.95), "balcony house": v.house(8.2, 7.0, 2, 3.1, seed=4, braces=False, balcony=True, dark=0.95),
              "tall house": v.house(6.2, 6.6, 3, 2.9, seed=9, dark=0.95)}
    for name, shape in houses.items():
        save(name, shape)
    rows = [("tall house", -41.6, 7.6, 94, "rose", "blue"), ("balcony house", -41.2, -2.0, 88, "cream", "green"),
            ("gable house", -41.8, -11.6, 92, "ochre", "red"), ("tall house", -41.0, -21.4, 85, "white", "green")]
    for i, (kind, x, z, yaw, plaster, shutter) in enumerate(rows):
        s.mesh(f"house {i + 1}", f"meshes/{kind}.glb", v.painted(materials_of(CONTENTS / "meshes" / f"{kind}.glb"), plaster, shutter), (x, 0, z), yaw)
        s.solid(f"house {i + 1} walls", np.array([x, 3.5, z]) + turn(yaw) @ [0, 0, -3.5], (7.0, 7.0, 7.0), yaw)
    tower, nave = v.church()
    for name, shape in (("church tower", tower), ("church nave", nave)):
        save(name, shape)
        x, z = -57.0, -9.0
        s.mesh(name, f"meshes/{name}.glb", v.painted(materials_of(CONTENTS / "meshes" / f"{name}.glb")), (x, float(height(np.array(x), np.array(z))) - 0.6, z), 84)

    save("workshop", racing.workshop())
    at, yaw = np.array([40.0, 0.0, -10.0]), -90
    s.mesh("workshop", "meshes/workshop.glb", v.painted(materials_of(CONTENTS / "meshes" / "workshop.glb"), "ochre"), at, yaw)
    on = lambda x, y, z: at + turn(yaw) @ np.array([x, y, z])
    for name, middle, size in (("back", (0, 1.85, -7.3), (13, 3.7, 0.4)), ("left", (-6.3, 1.85, -3.75), (0.4, 3.7, 7.5)), ("right", (6.3, 1.85, -3.75), (0.4, 3.7, 7.5)),
                               ("post", (0, 1.85, -0.2), (1.1, 3.7, 0.4)), ("end", (-5.7, 1.85, -0.2), (1.6, 3.7, 0.4)), ("other end", (5.7, 1.85, -0.2), (1.6, 3.7, 0.4)),
                               ("bench", (-2.8, 0.45, -6.8), (5.2, 0.9, 0.8)), ("roof", (0, 3.8, -3.75), (13, 0.2, 7.5))):
        s.solid(f"workshop {name}", on(*middle), size, yaw)
    for x in (-2.8, 2.8):
        s.lamp(f"workshop light {'left' if x < 0 else 'right'}", on(x, 3.2, -3.6), WARM, 9.0, 9.0)
    # The mechanic works on a car without its wheel.
    s.mesh("car in repair", "meshes/rival.glb", swap("rival", "car in repair"), on(-2.9, 0.92, -3.4), yaw + 180)
    s.solid("car in repair solid", on(-2.9, 0.95, -3.4), (1.7, 0.8, 4.1), yaw)
    for x, z in ((-0.78, -1.3), (0.78, 1.32), (-0.78, 1.32)):
        s.mesh(f"repair wheel {number(x)} {number(z)}", "meshes/wheel_car.glb", swap("wheel_car", "car"), on(*(np.array([-2.9, 0.68, -3.4]) + [-x, 0, -z])), yaw)
    stands = v.mesh(3)
    for x in (-0.55, 0.55):
        for z in (-1.0, 1.0):
            racing.jack_stand(stands, (x, 0, z), 0.60)
    save("jack stands", stands)
    thing("jack stands", on(-2.9, 0.01, -3.4), yaw)
    s.mesh("lost wheel", "meshes/wheel_car.glb", swap("wheel_car", "car"), on(-1.55, 0.15, -1.9), yaw + 20, 1.0)
    s.things[-1][1][0] = place(on(-1.55, 0.13, -1.75), (0.0, 0.0, 0.7071, 0.7071))
    s.mesh("mechanic", "meshes/mechanic.glb", materials_of(CONTENTS / "meshes" / "mechanic.glb"), on(0.25, 0.01, 0.95), yaw + 12, 1.0, 'animation_player: Some((clip: "idle"))')

    for name, shape in (("tool cart", racing.tool_cart()), ("pump", racing.pump()), ("drum", racing.drum()), ("tyres", racing.tyres(4, 1)), ("tyres low", racing.tyres(2, 5)),
                        ("bench", v.bench()), ("barrel", v.barrel(1)), ("woodpile", v.woodpile())):
        save(name, shape)
    thing("tool cart", on(0.9, 0.01, -1.6), yaw + 70)
    solid = lambda name, at, size, yaw=0.0: s.solid(name, np.add(at, (0, size[1] / 2, 0)), size, yaw)
    thing("pump", (36.6, 0, 2.0), -90)
    solid("pump solid", (36.6, 0, 2.0), (0.7, 1.9, 0.7))
    for i, (kind, x, z, size) in enumerate((("drum", 38.6, 0.4, 0.9), ("drum", 39.3, 0.1, 0.9), ("drum", 38.9, 1.1, 0.9), ("tyres", 38.7, -17.6, 0.8), ("tyres", 38.8, -18.4, 0.8), ("tyres low", 38.0, -18.0, 0.4),
                                           ("barrel", -37.4, 3.1, 0.92), ("barrel", -37.7, 3.9, 0.92))):
        thing(kind, (x, 0, z), 37 * i, f"{kind} {i + 1}")
        solid(f"{kind} {i + 1} solid", (x, 0, z), (0.6, size, 0.6))
    for i, (kind, x, z, yaw, size) in enumerate((("bench", -36.9, -6.8, 90, (1.7, 0.48, 0.4)), ("bench", -36.7, 12.4, 80, (1.7, 0.48, 0.4)), ("woodpile", -37.6, -16.4, 92, (2.3, 1.25, 0.5)))):
        thing(kind, (x, 0, z), yaw, f"{kind} {i + 1}")
        solid(f"{kind} {i + 1} seat", (x, 0, z), size, yaw)


def swap(name, colors):
    colors = {"car in repair": {"paint": "paint green", "paint stripe": "paint cream"}}.get(colors) or PAINTS.get(colors, {})
    return [{**EVERY, **colors}.get(m, m) for m in materials_of(CONTENTS / "meshes" / f"{name}.glb")]


def trials(s, thing, ask):
    """What there is to drive over, up and into."""
    for name, shape in (("sleeper", racing.sleeper()), ("platform", racing.platform()), ("skid pan", racing.skid_pan()), ("ramp", racing.ramp(5.0, 1.3, 7.0)),
                        ("cone", racing.cone()), ("packing crate", farm.packing_crate(1.0, 2)), ("bale", lorry.bale(size=1.9))):
        save(name, shape)
    box = lambda size, friction=0.5: f"collider: Some((shape: Cuboid(half_extents: {triple(np.divide(size, 2))}), restitution: 0.0, friction: {friction}))"
    for i in range(6):
        thing("sleeper", (-27, 0.0, -6 - 2.2 * i), 0, f"sleeper {i}", FIXED, box((6.0, 0.16, 0.5)))
    thing("platform", (-18, 0.0, -20), 0, "platform", FIXED, box((6.0, 0.24, 6.0)))
    thing("skid pan", (13, 0.0, -20), 0, "skid pan", FIXED, box((26.0, 0.04, 14.0), 0.05))
    thing("ramp", (28, 0.0, -2), 0, "ramp up", FIXED, "collider: Some((shape: Mesh(convex: true), restitution: 0.0, friction: 0.5))")
    for i in range(18):
        row = 0 if i < 8 else 1 if i < 14 else 2
        n = [8, 6, 4][row]
        k = i - [0, 8, 14][row]
        at = (-6 + (k - (n - 1) / 2) * 0.82, 0.4 + 0.8 * row, -26)
        s.add(f"crate {i}", place(at, scale=(0.8,) * 3), mesh("packing crate"), "rigid_body: Some((kind: Dynamic, mass: 12.0))", box((1, 1, 1)))
    for i in range(9):
        thing("cone", (-26 + 5.0 * i, 0.31, 13.5), 0, f"cone {i}", "rigid_body: Some((kind: Dynamic, mass: 2.0))", box((0.34, 0.60, 0.34)))
    # Big bales on the outside of the sharp bends, as high as a bumper: small
    # ones would end up under the lorry.
    ss = np.arange(0, WAY.long, 1.95)
    sharp = np.convolve(np.pad(np.abs(WAY.bend(ss)), 3, "wrap"), np.ones(7) / 7, "valid") > 0.040
    for i, a in enumerate(ss[sharp]):
        x, z = WAY.beside(a, -np.sign(WAY.bend(a)) * (ROAD + 2.6))
        h = WAY.heading(a)
        thing("bale", (x, float(height(x, z)) + 0.01, z), np.degrees(np.arctan2(-h[1], h[0])), f"bale {i}", "rigid_body: Some((kind: Dynamic, mass: 60.0))",
              "collider: Some((shape: Compound([(translation: (0.0, 0.38, 0.0), rotation: (0.0, 0.0, 0.0, 1.0), shape: Cuboid(half_extents: (0.9, 0.38, 0.455)))]), restitution: 0.0, friction: 0.9))")


def race(s, thing):
    """The start with its banner, barriers and flags."""
    for name, shape in (("road", racing.road(WAY, height, ROAD, START)), ("gantry", racing.gantry()), ("banner", racing.banner()), ("barrier", racing.barrier()), ("flag pole", racing.flag())):
        save(name, shape)
    thing("road", (0, 0, 0), 0, "road", FIXED, AS_DRAWN)
    x, z = WAY.spot(START)
    h = WAY.heading(START)
    yaw = np.degrees(np.arctan2(-h[0], -h[1]))
    thing("gantry", (x, 0, z), yaw)
    thing("banner", (x, 5.30, z), yaw)
    for side in (-1, 1):
        s.solid(f"gantry post {'left' if side < 0 else 'right'}", np.array([x, 3.0, z]) + turn(yaw) @ [side * 7.5, 0, 0], (0.9, 6.0, 0.9), yaw)
    for i in range(14):
        x, z = WAY.beside(START - 24 + 3.0 * i, 8.6)
        h = WAY.heading(START - 24 + 3.0 * i)
        if i in (3, 4, 9, 10):  # ways in and out
            continue
        thing("barrier", (x, 0, z), np.degrees(np.arctan2(-h[1], h[0])), f"barrier {i}", FIXED,
              "collider: Some((shape: Compound([(translation: (0.0, 0.5, 0.0), rotation: (0.0, 0.0, 0.0, 1.0), shape: Cuboid(half_extents: (1.5, 0.5, 0.1)))]), restitution: 0.0, friction: 0.5))")
    for i in range(8):
        x, z = WAY.beside(START - 26 + 7.0 * i, -8.6)
        place_at = (x, float(height(x, z)), z)
        thing("flag pole", place_at, 25, f"flag {i}", swapped={"flag": ["flag", "canvas", "flag green"][i % 3]})


def plants(s):
    for kind in ("grass", "tall_grass", "flowers", "bush", "broadleaf", "pine"):
        shutil.copy(PLANTS / f"{kind}.glb", CONTENTS / "meshes")
    far, wild = WAY.far, lambda x, z: 1 - smooth(rutted(x, z) * 3)

    def free(x, z, road, built):
        """0 near the road and what is built, 1 beyond."""
        near = np.minimum(outside(x, z, (-51, -31), (34, 20)), outside(x, z, (30, -20), (52, 6)))
        near = np.minimum(near, outside(x, z, (-68, -14), (-50, -4)))
        return smooth((far(x, z) - road) / 1.5) * smooth((near - built) / 1.5)

    lawn, tall, bloom, leafy, woods, firs = (planting.patches(*p) for p in ((41, 12, 0.75), (43, 16, 0.30), (47, 10, 0.20), (53, 14, 0.25), (61, 30, 0.45), (67, 36, 0.45)))
    band = lambda x, z, wide: 1 - smooth((far(x, z) - wide) / 8)
    planting.layer(s, "grass", "grass", 4.5, lambda x, z: (0.4 + lawn(x, z)) * free(x, z, 7.3, 0.2) * wild(x, z) * band(x, z, 22), 128, 7, 4)
    planting.layer(s, "tall grass", "tall_grass", 2.5, lambda x, z: tall(x, z) * free(x, z, 8.6, 1.0) * wild(x, z) * band(x, z, 30), 128, 8, 4)
    planting.layer(s, "flowers", "flowers", 1.2, lambda x, z: bloom(x, z) * free(x, z, 7.8, 0.8) * wild(x, z) * band(x, z, 18), 128, 9, 4)
    planting.layer(s, "bushes", "bush", 0.02, lambda x, z: leafy(x, z) * free(x, z, 11, 3) * wild(x, z), 128, 10, 4)
    planting.layer(s, "broadleaf trees", "broadleaf", 0.009, lambda x, z: woods(x, z) * free(x, z, 14, 6) * wild(x, z), 144, 11, 8, planting.SOLID)
    planting.layer(s, "pines", "pine", 0.012, lambda x, z: firs(x, z) * free(x, z, 14, 8) * wild(x, z), 144, 12, 8, planting.SOLID)
    for i, (x, z, half_x, half_z, count) in enumerate([(-250, 0, 100, 250, 1500), (250, 0, 100, 250, 1500), (0, -250, 150, 100, 900), (0, 250, 150, 100, 900)]):
        s.add(f"far wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {count}, seed: {20 + i}, half_extents: ({number(half_x)}, {number(half_z)}), '
              "min_scale: 0.9, max_scale: 1.7, max_slope: 60.0, ground_offset: 0.2, translucency: 0.3, inner_shade: 0.5, two_sided: true, shadow_distance: 60.0, "
              "impostor: Some((distance: 45.0, resolution: 128)), " + planting.SWAY.format(0.25, 0.3, 0.06, 0.02) + "))")


def scene():
    s = Scene()

    def thing(name, at, yaw=0.0, called=None, *more, swapped=None):
        names = [{**EVERY, **(swapped or {})}.get(m, m) for m in materials_of(CONTENTS / "meshes" / f"{name}.glb")]
        s.mesh(called or name, f"meshes/{name}.glb", names, at, yaw, 1.0, *more)

    def ask(file, name, at, yaw=0.0):
        s.add_file(name, f"entities/{file}.soxentity", place(at, spin(yaw)))

    s.add("camera", place((-6, 4, 16)), "camera3d: Some((active: true, fov_y_radians: 0.95, z_near: 0.1, z_far: 1500.0, clear_color: (0.5, 0.65, 0.8, 1.0)))",
          'camera_rig: Some((look_action: "Look", look_sensitivity: 0.2, arm_length: 5.0, pivot_offset: (0.0, 1.0, 0.0)))')
    s.add("sun", "directional_light: Some((direction: (-0.55, -0.75, -0.42), color: (1.0, 0.93, 0.82), intensity: 3.0, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 16.4, day_length_minutes: 0.0, latitude_deg: 44.0, north_deg: 235.0, clouds: (coverage: 0.35)))")
    save("land", land())
    thing("land", (0, 0, 0), 0, "land", FIXED, AS_DRAWN)
    s.add("controls", "player_controller: Some(())", 'mover_input: Some((move_action: "Move", jump_action: "Jump"))',
          'vehicle_input: Some((throttle_action: "Throttle", brake_action: "Brake"))')
    s.add("Player", 'tags: ["Player"]', place((-12.2, 1.0, 9.5)), "character_mover: Some((settings: (max_speed: 3.6)))")
    body = Scene()
    body.mesh("Player body", "meshes/driver.glb", materials_of(CONTENTS / "meshes" / "driver.glb"), (0, -0.9, 0), 180, 1.0, 'animation_player: Some((clip: "idle"))')
    s.things[-1] = (*s.things[-1][:2], body)

    ask("car", "Red car", (-10, 0.66, 1))
    ask("kart", "Kart", (0, 0.2, 1))
    ask("buggy", "Buggy", (5, 0.7, 1))
    ask("truck", "Truck", (15, 1.05, -2))
    ask("trailer", "Trailer", (15, 0.75, 4.6))
    start, way = WAY.points[4], WAY.points[8] - WAY.points[4]
    ask("rival", "White car", (start[0], 0.7, start[1]), np.degrees(np.arctan2(-way[0], -way[1])))
    # The line the white car follows, a point every 12 m or so.
    count = int(WAY.long // 12)
    for i in range(count):
        x, z = WAY.spot(WAY.long * i / count + WAY.at[4])
        s.add(f"way {i}", place((x, float(height(x, z)) + 0.2, z)))

    race(s, thing)
    trials(s, thing, ask)
    surroundings(s, thing)
    plants(s)
    s.write(CONTENTS / "scenes" / "track.soxscene")


if __name__ == "__main__":
    redraw = "--scene" not in sys.argv
    vehicle_meshes()
    vehicle_files()
    material(CONTENTS / "materials", "banner", (1, 1, 1), rough=0.9, base_color_texture='Some("textures/banner.jpg")')
    material(CONTENTS / "materials", "flag green", (0.05, 0.20, 0.09), rough=0.85, double_sided="true")
    surfaces.race_banner(CONTENTS / "textures" / "banner.jpg", "COPPA SOXIDE")
    scene()
    palette.write(CONTENTS, palette.used_by([CONTENTS / "scenes" / "track.soxscene", *(CONTENTS / "entities").glob("*.soxentity")]), redraw)
