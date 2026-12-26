#!/usr/bin/env python3
"""Writes the plain, its river, and the animals the script lets loose on it.

    python3 tools/make_plain.py            # everything
    python3 tools/make_plain.py --scene    # all but the textures

Needs numpy and Pillow. Run it again after changing a number here or in
`../../tools/demo_kit`; what was changed in the editor is then written over.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import grazers, nature, palette, planting, savanna, surfaces  # noqa: E402
from demo_kit.scene import Scene, looking, material, number, place  # noqa: E402

CONTENTS = HERE.parent / "contents"
WIDTH = 30.0    # half the width of the herd
LEVEL = -0.10   # of the river
FIXED = "rigid_body: Some((kind: Fixed, mass: 0.0))"


# `migration.rhai` has these two as well: the animals follow them.
def way(x):
    """Where the middle of the herd passes."""
    return 17.0 * np.sin(x * 0.0205)


def ground(x, z):
    swell = 0.75 + 0.45 * np.sin(x * 0.031 + 1.3) * np.sin(z * 0.043 + 0.4) + 0.25 * np.sin(x * 0.071 + z * 0.02)
    bed = np.exp(-(((x - 9.0 * np.sin(z * 0.028)) / 13.0) ** 4))
    return swell + (-0.52 - swell) * bed


def land(x, z):
    """The same, and hills far away."""
    away = np.hypot(np.maximum(np.abs(x) - 270, 0), np.maximum(np.abs(z) - 120, 0))
    river = np.exp(-(((x - 9.0 * np.sin(z * 0.028)) / 60.0) ** 2))
    hills = (34 + 30 * nature.bumps(x, z, 260, 5)) * surfaces.smooth(away, 20, 420) * (1 - 0.9 * river)
    kopjes = 26 * np.clip(nature.bumps(x, z, 150, 8) - 0.45, 0, 1) * surfaces.smooth(away, 20, 90) * (1 - river)
    return ground(x, z) + hills + kopjes


def trodden(x, z):
    d = np.abs(z - way(x)) / (WIDTH + 5 * nature.bumps(x, z, 26, 4))
    return np.clip(1.25 - d ** 3, 0, 1) + 0.28 * nature.bumps(x, z, 5, 2)


def wet(x, z):
    return ground(x, z) < LEVEL + 0.12


@nature.surfaces_by(["track", "dry meadow", "river sand", "dry hills"])
def surface(x, y, z):
    far = (np.abs(z) > 170) | (np.abs(x) > 300)
    near = np.where(ground(x, z) < LEVEL + 0.28, 2, np.where(trodden(x, z) > 0.6, 0, 1))
    return np.where(far, 3, near)


def build(textures):
    s = Scene()
    eye, aim = (-52.0, 17.0, 62.0), (4.0, 0.0, 0.0)
    s.add("camera", place(eye, looking(eye, aim)),
          "camera3d: Some((active: true, fov_y_radians: 0.80, z_near: 0.1, z_far: 1800.0, clear_color: (0.8, 0.6, 0.4, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (-0.8, -0.35, 0.45), color: (1.0, 0.80, 0.55), intensity: 3.4, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 17.0, day_length_minutes: 0.0, latitude_deg: -2.0, north_deg: 118.0, haze: 0.55, clouds: (coverage: 0.30)))")

    xs, zs = nature.lines(1000, (-300, 300), 2.0, 34), nature.lines(900, (-170, 170), 2.0, 34)
    m = nature.land(land, xs, zs, surface)
    m.write(CONTENTS / "meshes" / "plain.glb")
    s.mesh("plain", "meshes/plain.glb", m.materials(), (0, 0, 0), 0, 1, FIXED, "collider: Some((shape: Mesh(convex: false), restitution: 0.0, friction: 0.8))")
    s.add("river", place((0, LEVEL, 0)),
          "water_surface: Some((size: (62.0, 500.0), height: 0.0, depth: 0.7, wave_height: 0.03, wave_length: 2.6, ripples: 0.8, "
          "clarity: 0.8, color: (0.060, 0.050, 0.028), foam: 0.25))")

    # --- The animals: the script takes as many as it wants ---
    for kind in grazers.KINDS:
        rig = grazers.grazer(kind)
        rig.write(CONTENTS / "meshes" / f"{kind}.glb")
        (CONTENTS / "meshes" / f"{kind}.soxmesh").write_text(
            f'(\n    source: "{kind}.glb",\n    // Less and less of it the smaller it is on the screen.\n'
            "    lods: [(ratio: 0.35, screen: 0.20), (ratio: 0.12, screen: 0.075), (ratio: 0.04, screen: 0.030)],\n)\n")
        if textures or not (CONTENTS / "textures" / f"{kind}_coat_color.jpg").exists():
            grazers.looks(CONTENTS, kind)
        herd = Scene()
        herd.mesh(kind, f"meshes/{kind}.soxmesh", rig.materials(), (0, 0, 0), 0, 1,
                  'animation_player: Some((clip: "walk", root_motion: true))', "crowd_animation: Some((near: 14.0))")
        (CONTENTS / "entities").mkdir(parents=True, exist_ok=True)
        herd.write_entity(herd.things[0], CONTENTS / "entities" / f"{kind}.soxentity")

    # --- Dust over the track, spray in the ford ---
    for i, x in enumerate((-190, -135, -80, 80, 135, 190)):
        s.add(f"dust {i + 1}", place((x, float(ground(np.array(x), way(x))) + 0.3, way(x))), 'fx_emitter: Some((fx_path: "effects/dust.soxfx"))')
    s.add("spray", place((0, LEVEL + 0.05, 0)), 'fx_emitter: Some((fx_path: "effects/spray.soxfx"))')

    # --- Plants ---
    savanna.dry_grass(CONTENTS)
    savanna.acacia(CONTENTS)
    planting.KINDS["dry_grass"] = planting.KINDS["tall_grass"]
    clumps = planting.patches(21, 9.0, 0.62, 512.0)
    open_ = lambda x, z: np.clip((0.55 - trodden(x, z)) * 3, 0, 1) * ~wet(x, z)
    planting.layer(s, "grass", "dry_grass", 5.0, lambda x, z: open_(x, z) * (0.25 + 0.75 * clumps(x, z)) * (np.abs(z) < 125), 224, 3, 2)
    sway = "wind: Some((strength: 0.10, frequency: 0.3, direction: (1.0, 0.0), bend_by_height: 0.0, branch: 0.04, flutter: 0.02, gusts: 0.6))"
    looks = ("min_scale: 0.8, max_scale: 1.25, max_slope: 30.0, ground_offset: 0.05, translucency: 0.4, inner_shade: 0.45, two_sided: true, "
             f"shadow_distance: 160.0, impostor: Some((distance: 110.0, resolution: 256)), {sway}")
    for i, (x, z, half_x, half_z, many) in enumerate([(-150, -105, 110, 38, 26), (150, -105, 110, 38, 24), (-150, 108, 110, 38, 18), (150, 108, 110, 38, 20)]):
        s.add(f"acacias {i + 1}", place((x, 0, z)), f'foliage: Some((mesh_path: "meshes/acacia.glb", count: {many}, seed: {5 + i}, half_extents: ({number(half_x)}, {number(half_z)}), {looks}))')
    for i, (x, z) in enumerate([(-34, 52), (31, 62), (-26, -56), (48, -50)]):
        s.add(f"acacia {i + 1}", place((x, float(land(np.array(x), np.array(z))), z)), f'foliage: Some((mesh_path: "meshes/acacia.glb", count: 1, seed: {i + 1}, half_extents: (0.1, 0.1), {looks}))')
    for i, (x, z, size) in enumerate([(-18, 44, 2.4), (-16.0, 46.4, 1.3), (22, -47, 2.8), (17, 50, 1.6), (-24, -42, 1.8)]):
        name = f"boulder {i + 1}"
        r = nature.rock((size, size * 0.62, size * 0.8), 20 + i, "stone")
        r.write(CONTENTS / "meshes" / f"{name}.glb")
        s.mesh(name, f"meshes/{name}.glb", r.materials(), (x, float(land(np.array(x), np.array(z))) + size * 0.12, z), i * 70)
    s.write(CONTENTS / "scenes" / "plain.soxscene")


OWN = {
    "track": dict(surface="track"), "dry meadow": dict(color=(1.0, 0.78, 0.46), surface="savanna"),
    "river sand": dict(color=(0.82, 0.68, 0.50), surface="sand"), "dry hills": dict(color=(1.0, 0.74, 0.42), surface="savanna"),
}


def dry_ground(folder, name="savanna", metres=6.0, n=1024, seed=86):
    """Yellow stubble with bare soil between."""
    patch, tufts, blades = surfaces.noise(n, seed, 7, 1.0), surfaces.noise(n, seed + 1, 80, 0.6), surfaces.noise(n, seed + 2, 300, 0.1)
    straw, soil = np.array([0.52, 0.43, 0.235]), np.array([0.40, 0.30, 0.20])
    color = (straw + (soil - straw) * surfaces.smooth(patch + 0.5 * tufts, 0.3, 1.6)[..., None]) * (1 + 0.15 * tufts + 0.20 * blades)[..., None]
    surfaces.save(folder, name, color, 0.009 * tufts + 0.003 * blades, metres, 0.96)


def trampled(folder, name="track", metres=6.0, n=1024, seed=93):
    """Soil that thousands of hooves have gone over."""
    patch, clods, grain = surfaces.noise(n, seed, 6, 1.0), surfaces.noise(n, seed + 1, 60, 0.7), surfaces.noise(n, seed + 2, 260, 0.2)
    prints = surfaces.smooth(-surfaces.noise(n, seed + 3, 46, 1.6), 0.9, 1.9)
    color = np.array([0.435, 0.335, 0.215]) * (1 + 0.07 * patch + 0.09 * clods + 0.12 * grain - 0.20 * prints)[..., None]
    surfaces.save(folder, name, color, 0.005 * clods + 0.002 * grain - 0.014 * prints, metres, 0.96)


if __name__ == "__main__":
    fresh = "--scene" not in sys.argv
    palette.MATERIALS.update(OWN)
    palette.DRAWN.update(savanna=dry_ground, track=trampled)
    build(fresh)
    needed = palette.used_by([CONTENTS / "scenes" / "plain.soxscene", *(CONTENTS / "entities").glob("*.soxentity")])
    palette.write(CONTENTS, needed, redraw=fresh)
