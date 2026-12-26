"""Who and what moves: citizens, traffic on the ground and in the air, the
train, drones, the robot dog, the holograms, and you."""
import json
import struct

import numpy as np

from demo_kit import citizens, cybercars, street
from demo_kit.scene import Scene, number, place, spin, triple
from ground import FIXED, KERB, mesh

PAINTS = ["car graphite", "car silver", "car orange", "car magenta", "car teal", "car yellow"]


def dressed(contents, name, end="soxmesh"):
    """The mesh of somebody `make_people.py` has written."""
    data = (contents / "meshes" / f"{name}.glb").read_bytes()
    parts = json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])["materials"]
    return f"meshes/{name}.{end}", [m["name"] for m in parts]


def entity(contents, name, *components, children=()):
    s = Scene()
    s.add(name, place(), *components)
    if children:
        inside = Scene()
        inside.things = list(children)
        s.things = [(name, s.things[0][1], inside)]
    path = contents / "entities" / f"{name}.soxentity"
    path.parent.mkdir(exist_ok=True)
    s.write_entity(s.things[0], path)
    return f"entities/{name}.soxentity"


def child(name, *components):
    return (name, [c for c in components if c], None)


def people(contents):
    for name in citizens.PEOPLE:
        body = child("body", place((0, -0.9, 0), spin(180)), mesh(*dressed(contents, name)), 'animation_player: Some((clip: "walk"))', "crowd_animation: Some((near: 9.0))")
        entity(contents, name, 'tags: ["Citizen"]', "character_mover: Some((settings: (max_speed: 1.3, acceleration: 20.0, deceleration: 20.0)))",
               "nav_agent: Some((lookahead: 1.2, slowdown_radius: 1.0, stop_radius: 0.6))", "avoidance: Some((radius: 0.32, neighbor_dist: 2.0, time_horizon: 0.5))", children=[body])
        entity(contents, f"{name} at rest", mesh(*dressed(contents, name)), 'animation_player: Some((clip: "idle"))', "crowd_animation: Some((near: 9.0))")


def cars(contents, store):
    wheel = store.get("street wheel", cybercars.wheel)
    bodies = {"wedge": store.get("wedge", cybercars.wedge), "van": store.get("van", cybercars.van)}
    kinds = [("wedge", paint) for paint in PAINTS] + [("van", "van paint")]
    for k, (body, paint) in enumerate(kinds):
        path, materials = bodies[body]
        materials = [paint if m in ("car paint", "van paint") else m for m in materials]
        wheels = []
        for name, x, z, more in (("front left", -0.84, -1.42, "steers: 1.0"), ("front right", 0.84, -1.42, "steers: 1.0"), ("rear left", -0.84, 1.42, "drives: true, handbrake: true"),
                                 ("rear right", 0.84, 1.42, "drives: true, handbrake: true")):
            wheels.append(child(f"Wheel {name}", place((x, -0.21, z)), mesh(*wheel), f"wheel: Some(({more}))"))
        for x in (-0.62, 0.62):
            wheels.append(child("headlight", place((x, 0.05, -2.32), spin(0, -7)), "spot_light: Some((color: (0.80, 0.90, 1.0), intensity: 60.0, range: 26.0, inner_angle_deg: 12.0, outer_angle_deg: 30.0))"))
        tall, up = (0.30, 0.04) if body == "wedge" else (0.72, 0.52)
        mass = 1350.0 if body == "wedge" else 2100.0
        entity(contents, f"car {k + 1}", 'tags: ["Vehicle"]', mesh(path, materials), f"rigid_body: Some((kind: Dynamic, mass: {mass}))",
               f"collider: Some((shape: Compound([(translation: (0.0, {up}, 0.0), rotation: (0.0, 0.0, 0.0, 1.0), shape: Cuboid(half_extents: (0.92, {tall}, 2.2)))]), restitution: 0.0, friction: 0.5))",
               "vehicle: Some((engine: (torque: 440.0, max_rpm: 7500.0, peak_rpm: 4500.0), drag: 0.42, downforce: 0.4))",
               'audio_source: Some((clip_path: "sounds/motor.ogg", volume: 0.55, looping: true, min_distance: 3.0, max_distance: 45.0, doppler: 1.0, output: "Street"))', children=wheels)


def in_the_air(contents, store):
    path, materials = store.get("flyer", cybercars.flyer)
    for k, paint in enumerate(("flyer paint", "flyer police", "flyer red", "car silver")):
        more = []
        if paint == "flyer police":
            more = [child("searchlight", place((0, -0.4, -1.6), spin(0, -62)), "spot_light: Some((color: (0.86, 0.94, 1.0), intensity: 420.0, range: 90.0, inner_angle_deg: 4.0, outer_angle_deg: 8.0, cast_shadows: true, source_radius: 0.15))"),
                    child("blue", place((0, 0.9, 0.2)), "point_light: Some((color: (0.05, 0.2, 1.0), intensity: 20.0, range: 14.0))")]
        entity(contents, f"flyer {k + 1}", mesh(path, [paint if m == "flyer paint" else m for m in materials]), children=more)
    drone = store.get("drone", cybercars.drone)
    entity(contents, "drone", 'tags: ["Drone"]', 'character_mover: Some((mode: "flying", settings: (max_speed: 6.0, acceleration: 6.0, deceleration: 6.0, capsule_radius: 0.35, capsule_half_height: 0.05)))',
           "nav_agent_3d: Some((turn_radius: 2.0, arrive_radius: 1.5))", "avoidance: Some((radius: 0.6, neighbor_dist: 5.0, time_horizon: 1.5))", 'scripts: Some([(path: "logic/drone.rhai")])',
           children=[child("body", place(rotation=spin(180)), mesh(*drone)), child("lamp", place((0, -0.3, 0)), "point_light: Some((color: (0.25, 0.8, 1.0), intensity: 2.5, range: 5.0))")])


def koi(contents):
    for k in (1, 2, 3):
        path, materials = dressed(contents, f"carp {k}", "glb")
        entity(contents, f"koi {k}", 'character_mover: Some((mode: "flying", settings: (max_speed: 1.8, acceleration: 1.5, deceleration: 1.5, capsule_radius: 0.6, capsule_half_height: 0.05)))',
               "nav_agent_3d: Some((turn_radius: 3.0, arrive_radius: 2.0))", "avoidance: Some((radius: 1.2, neighbor_dist: 6.0, time_horizon: 2.0))",
               'scripts: Some([(path: "logic/drone.rhai", values: {"low": 4.5, "high": 14.0, "middle": (-27.0, -7.5), "half": (13.0, 12.0)})])',
               children=[child("body", place(rotation=spin(180), scale=(4.2,) * 3), mesh(path, ["hologram carp"] * len(materials)), 'animation_player: Some((clip: "swim"))')])


def heroine(s, contents):
    """You, and the camera that follows you."""
    s.add("controls", "player_controller: Some(())", 'mover_input: Some((move_action: "Move", jump_action: "Jump"))', 'vehicle_input: Some((throttle_action: "Throttle", brake_action: "Brake"))')
    me = s.group("Player", (3.6 + 5.2, 1.1, 27.0), 0)
    s.things[-1][1].extend(['tags: ["Player"]', "character_mover: Some((settings: (max_speed: 4.2)))", 'scripts: Some([(path: "logic/walker.rhai")])'])
    path, materials = dressed(contents, "heroine", "glb")
    me.add("Player body", place((0, -0.9, 0), spin(180)), mesh(path, materials), 'animation_player: Some((clip: "idle"))', 'hair: Some((styles: ["hair/heroine.soxhair"]))')


def holograms(s, contents):
    """A dancer of light over the basin, and carps that swim in the air."""
    path, materials = dressed(contents, "dancer", "glb")
    s.add("hologram", place((-28.0, 0.9, -7.5), spin(68), (7.5,) * 3), mesh(path, ["hologram"] * len(materials)), 'animation_player: Some((clip: "dance"))')
    s.lamp("hologram glow", (-26.0, 7.5, -6.5), (0.25, 0.65, 1.0), 34.0, 26.0)
    s.add("sky of the carps", place((-27, 9, -7.5)), "nav_volume: Some((half_extents: (15.0, 6.5, 14.5), voxel: 0.5, medium: Air))")


def in_the_streets(s, store):
    s.add("roofs of the drones", place((0, 17, 0)), "nav_volume: Some((half_extents: (12.0, 11.0, 62.0), voxel: 0.6, medium: Air))")
    for x, z, half_x, half_z, name in ((0, 0, 6.9, 77, "avenue"), (80, 0, 6.9, 77, "east street"), (-80, 0, 6.9, 77, "west street"), (0, 70, 87, 6.9, "south street"), (0, -70, 87, 6.9, "north street")):
        # Who walks stays off the roads.
        s.add(f"no walking: {name}", place((x, 0.05, z)), f"nav_obstacle: Some((shape: Box(half_extents: ({number(half_x)}, 0.6, {number(half_z)}), yaw: 0.0)))")
    s.add("no walking: basin", place((-28.0, KERB + 0.3, -7.5)), "nav_obstacle: Some((shape: Box(half_extents: (7.3, 1.0, 7.3), yaw: 0.0)))")
    s.add("traffic", place(), 'scripts: Some([(path: "logic/traffic.rhai")])')
    s.add("crowd", place(), 'scripts: Some([(path: "logic/crowd.rhai")])')
    s.add("air traffic", place(), 'scripts: Some([(path: "logic/air_traffic.rhai")])')
    for k, end in enumerate((-1, 0, 0, 1)):
        s.mesh(f"train {k + 1}", *store.get(f"train car {end}", lambda: street.train_car(end=end)), (-200, 11.0, -70))


def build(s, store, contents):
    people(contents)
    cars(contents, store)
    in_the_air(contents, store)
    koi(contents)
    heroine(s, contents)
    holograms(s, contents)
    in_the_streets(s, store)
