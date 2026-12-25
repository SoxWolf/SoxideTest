#!/usr/bin/env python3
"""Writes the pasture: a girl, a horse and a Highland cow on a windy hill.

    python3 tools/make_pasture.py people            # everything
    python3 tools/make_pasture.py people --scene    # the scene alone

Needs numpy and Pillow, and `people`: the folder `package/assets` of
`npm pack ara3d-data`. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
Hairstyles are not made here: they are `contents/hair/*.soxhair`, by hand.
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import nature, palette, pasture, planting, shaggy, surfaces  # noqa: E402
from demo_kit.actor import actor, cloth, looks, picture  # noqa: E402
from demo_kit.poses import standing  # noqa: E402
from demo_kit.scene import Scene, looking, material, number, place  # noqa: E402

CONTENTS = HERE.parent / "contents"
PLANTS = HERE.parent.parent / "foliage-demo" / "contents" / "meshes"
GIRL, HORSE, COW = (0.0, 0.0), (-8.5, -1.0), (8.0, -4.5)
RING = (-8.5, 6.0, 7.0)  # where the horse gallops: the middle and how far around
WALL = -13.0             # the dry wall behind them
EDGE = 48.0              # half the ground one can walk on


def ground(x, z):
    """A soft shoulder of the hill, a valley in front, mountains behind."""
    near = 0.35 * nature.bumps(x, z, 26, 3) * surfaces.smooth(np.hypot(x, z + 1), 12, 26)
    away = np.hypot(np.maximum(np.abs(x) - 34, 0), np.maximum(np.abs(z) - 26, 0))
    behind = surfaces.smooth(-z, -40, 120)
    hills = (12 + 105 * behind + 26 * nature.bumps(x, z, 150, 5)) * surfaces.smooth(away, 0, 260) + 5 * nature.bumps(x, z, 45, 6) * surfaces.smooth(away, 5, 70)
    return near + hills + (75 * surfaces.smooth(z, 200, 420) - 26 * surfaces.smooth(z, 40, 160)) * (1 - behind)


def trodden(x, z):
    """1 where the horse has worn the grass off."""
    ring = np.exp(-((np.hypot(x - RING[0], z - RING[1]) - RING[2]) / 0.75) ** 2)
    return ring * 0.9 + 0.35 * nature.bumps(x, z, 2.7, 4)


@nature.surfaces_by(["earth", "meadow", "hills"])
def surface(x, y, z):
    far = np.maximum(np.abs(x), np.abs(z)) > EDGE + 6
    return np.where(far, 2, np.where(trodden(x, z) > 0.62, 0, 1))


def scalp(p):
    """Where hair grows on her head: a hairline over the forehead, down before
    the ears, around them and to the nape."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    line = np.interp(y, [1.525, 1.56, 1.585, 1.62, 1.65, 1.675, 1.692], [0.012, 0.022, 0.066, 0.078, 0.100, 0.122, 0.20])
    ear = (y < 1.618) & (x > 0.0735) & (z > 0.0)
    return (y > 1.53) & (z < line) & ~ear


def girl(people):
    rig = actor("girl", people, {
        "macrodetails/caucasian-female-young": 1.0, "macrodetails/universal-female-young-averagemuscle-averageweight": 1.0,
        "macrodetails/height/female-young-averagemuscle-averageweight-maxheight": 0.15,
        "macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions": 0.8,
        "expression/units/caucasian/mouth-corner-puller": 0.5},
        {"dress": "outfit_toigo_halter_dress_midi", "eyes": "eyes_high-poly", "brows": "eyebrows_eyebrow001", "lashes": "eyelashes_eyelashes01"}, "girl ")
    rig.split("girl skin", "girl scalp", scalp)
    rig.clip("idle", 8.0, standing(rig), 65)
    looks(CONTENTS, people, "girl ", "skin_young_caucasian_female.jpg", (0.80, 0.665, 0.60), eyes="eyes_brownlight.png")
    for unused in ("materials/girl hair.soxmaterial", "textures/girl hair.png"):
        (CONTENTS / unused).unlink()
    material(CONTENTS / "materials", "girl scalp", (0.62, 0.50, 0.44), rough=0.8, base_color_texture=picture("girl skin.jpg"))
    cloth(CONTENTS, people, "girl dress", "outfit_toigo_halter_dress_midi_solid.jpg", (0.52, 0.10, 0.085), rough=0.85)
    return rig


def models(people):
    """Whoever wears hair, and the names of their materials."""
    out = CONTENTS / "meshes"
    out.mkdir(parents=True, exist_ok=True)
    shaggy.looks(CONTENTS)
    for rig in (girl(people), shaggy.horse(), shaggy.cow()):
        rig.write(out / f"{rig.name}.glb")


WEARS = {
    "girl": (GIRL, 8, 1.0, "idle", ["girl dress", "girl eyes", "girl brows", "girl lashes", "girl skin", "girl scalp"], ["loose"]),
    "horse": (HORSE, 270, 1.16, "stand", ["horse coat", "bird eye", "nostril"], ["mane", "tail", "feathers"]),
    "cow": (COW, -32, 1.0, "stand", ["cow coat", "bird eye", "pale horn", "horn tip", "nostril"], ["cow coat", "cow fringe", "cow tail"]),
}
HAIR = {"chestnut": ((0.085, 0.041, 0.021), 0.34), "copper": ((0.30, 0.095, 0.030), 0.32), "blond": ((0.50, 0.34, 0.17), 0.33), "black": ((0.020, 0.016, 0.014), 0.28),
        "flaxen": ((0.52, 0.38, 0.22), 0.55), "ginger": ((1.0, 0.92, 0.85), 0.55)}


def scene():
    s = Scene()

    def save(name, mesh):
        mesh.write(CONTENTS / "meshes" / f"{name}.glb")
        return mesh.materials()

    def on(x, z, up=0.0):
        return (x, float(ground(np.array(x), np.array(z))) + up, z)

    # --- Light and air ---
    eye, aim = (0.55, 1.62, 1.25), (0.0, 1.50, 0.0)
    s.add("camera", place(eye, looking(eye, aim)),
          "camera3d: Some((active: true, fov_y_radians: 0.62, z_near: 0.05, z_far: 1500.0, clear_color: (0.45, 0.6, 0.8, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (-0.75, -0.42, -0.2), color: (1.0, 0.90, 0.76), intensity: 3.2, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 16.3, day_length_minutes: 0.0, latitude_deg: 46.0, north_deg: 237.0, haze: 0.25, clouds: (coverage: 0.38, shadows: 0.25)))")
    s.add("breeze", place((0, 4, 0)), "wind_source: Some((kind: Directional((1.0, -0.35)), speed: 4.0, radius: 12.0, active: true))")

    # --- Whoever wears hair ---
    for name, ((color), rough) in HAIR.items():
        material(CONTENTS / "materials", f"hair {name}", color, rough=rough, shading="Hair(specular: 0.45)")
    for name, ((x, z), yaw, size, clip, surface_names, styles) in WEARS.items():
        worn = ", ".join(f'"hair/{style}.soxhair"' for style in styles)
        s.mesh(name, f"meshes/{name}.glb", surface_names, on(x, z), yaw, size, f'animation_player: Some((clip: "{clip}", root_motion: true))', f"hair: Some((styles: [{worn}]))")

    # --- The hill ---
    fixed = ("rigid_body: Some((kind: Fixed, mass: 0.0))", "collider: Some((shape: Mesh(convex: false), restitution: 0.1, friction: 0.7))")
    near = nature.lines(420, (-EDGE, EDGE), 0.75, 40)
    s.mesh("hill", "meshes/hill.glb", save("hill", nature.land(ground, near, near, surface)), (0, 0, 0), 0, 1, *fixed)
    walls = [save(f"wall {i + 1}", pasture.dry_wall(4.0, 1.15, 0.55, 3 + i)) for i in range(3)]
    for i, x in enumerate(np.arange(-34, 34.1, 3.9)):
        z = WALL + 1.3 * np.sin(x * 0.11)
        lean = np.degrees(np.arctan(1.3 * 0.11 * np.cos(x * 0.11)))
        s.mesh(f"wall {i + 1}", f"meshes/wall {i % 3 + 1}.glb", walls[i % 3], on(x, z, -0.05), -lean)
    rack = save("hay rack", pasture.hay_rack())
    s.mesh("hay rack", "meshes/hay rack.glb", rack, on(14.0, -8.8), -25)
    rng = np.random.default_rng(4)
    stones = [save(f"rock {i + 1}", nature.rock((1.3, 0.8, 1.0), 5 + i)) for i in range(3)]
    for i, (x, z, size) in enumerate([(-3.6, -7.5, 0.9), (3.4, -9.2, 1.3), (4.4, -8.6, 0.6), (-16.5, -9.5, 1.5), (17.0, 2.5, 1.1), (-2.2, 14.5, 1.2)]):
        s.mesh(f"rock {i + 1}", f"meshes/rock {i % 3 + 1}.glb", stones[i % 3], on(x, z, -0.12 * size), rng.uniform(0, 360), size)

    # --- Plants ---
    for kind in ("pine", "broadleaf", "grass", "tall_grass", "flowers"):
        shutil.copy(PLANTS / f"{kind}.glb", CONTENTS / "meshes")
    here = lambda x, z: np.clip((40 - np.hypot(x, z)) / 6, 0, 1) * (np.abs(z - WALL - 1.3 * np.sin(x * 0.11)) > 0.5)
    open_ = lambda x, z: here(x, z) * np.clip((0.75 - trodden(x, z)) * 3, 0, 1)
    planting.layer(s, "grass", "grass", 15, open_, 48, 3, 1)
    tufts, islands = planting.patches(7, 6.0, 0.30), planting.patches(9, 5.0, 0.25)
    clear = lambda x, z: np.min([np.hypot(x - a, z - b) for a, b in (GIRL, HORSE, COW)], 0) > 2.6
    planting.layer(s, "tall grass", "tall_grass", 1.6, lambda x, z: open_(x, z) * clear(x, z) * np.maximum(tufts(x, z), np.abs(z - WALL) < 1.6), 48, 5)
    planting.layer(s, "flowers", "flowers", 2.4, lambda x, z: open_(x, z) * islands(x, z), 48, 4)
    sway = "wind: Some((strength: 0.25, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.06, flutter: 0.02, gusts: 0.6))"
    for i, (x, z, half_x, half_z, many) in enumerate([(-70, -105, 95, 50, 900), (95, -95, 60, 50, 480), (-125, 10, 50, 60, 380), (125, 20, 45, 60, 340)]):
        s.add(f"wood {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/pine.glb", count: {many}, seed: {5 + i}, '
              f"half_extents: ({number(half_x)}, {number(half_z)}), min_scale: 0.9, max_scale: 1.7, max_slope: 60.0, ground_offset: 0.2, translucency: 0.3, "
              f"inner_shade: 0.5, two_sided: true, shadow_distance: 70.0, impostor: Some((distance: 50.0, resolution: 128)), {sway}))")
    for i, (x, z) in enumerate([(-20.0, -17.5), (12.5, -19.0), (25.0, -10.0)]):
        s.add(f"tree {i + 1}", place(on(x, z)), f'foliage: Some((mesh_path: "meshes/broadleaf.glb", count: 1, seed: {i + 1}, '
              f"half_extents: (0.1, 0.1), min_scale: 1.0, max_scale: 1.3, translucency: 0.4, inner_shade: 0.5, two_sided: true, {sway}))")
    s.write(CONTENTS / "scenes" / "pasture.soxscene")


if __name__ == "__main__":
    if "--scene" not in sys.argv:
        models(Path(sys.argv[1]))
    scene()
    palette.write(CONTENTS, palette.used_by([CONTENTS / "scenes" / "pasture.soxscene"]), redraw="--scene" not in sys.argv)
