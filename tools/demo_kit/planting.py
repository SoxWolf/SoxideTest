"""Layers of plants painted onto the land: how dense, place by place."""
import re

import numpy as np

from .scene import number, place
from .surfaces import noise

TILE = 16.0  # side of a tile of the engine's foliage paint, with 32 x 32 levels

SWAY = "wind: Some((strength: {0}, frequency: {1}, direction: (1.0, 0.0), bend_by_height: 0.0, branch: {2}, flutter: {3}, gusts: 0.6))"
# What the plants in `foliage-demo/contents/meshes` need to look right.
KINDS = {
    "grass": ("min_scale: 0.75, max_scale: 1.25, align_to_normal: true, max_slope: 50.0, cull_distance: 70.0, shadow_distance: 20.0, "
              "translucency: 0.6, inner_shade: 0.65, two_sided: true", (0.16, 0.7, 0.0, 0.0)),
    "tall_grass": ("min_scale: 0.8, max_scale: 1.3, max_slope: 50.0, cull_distance: 90.0, shadow_distance: 25.0, "
                   "translucency: 0.6, inner_shade: 0.6, two_sided: true", (0.32, 0.55, 0.0, 0.0)),
    "flowers": ("min_scale: 0.8, max_scale: 1.2, align_to_normal: true, max_slope: 40.0, cull_distance: 55.0, shadow_distance: 15.0, "
                "translucency: 0.4, two_sided: true", (0.12, 0.8, 0.0, 0.0)),
    "bush": ("min_scale: 0.8, max_scale: 1.5, max_slope: 40.0, cull_distance: 160.0, shadow_distance: 50.0, "
             "translucency: 0.5, inner_shade: 0.5, two_sided: true", (0.08, 0.6, 0.1, 0.02)),
    "broadleaf": ("min_scale: 0.85, max_scale: 1.35, ground_offset: 0.05, max_slope: 35.0, shadow_distance: 70.0, translucency: 0.35, inner_shade: 0.5, "
                  "two_sided: true, impostor: Some((distance: 60.0, resolution: 128))", (0.22, 0.28, 0.07, 0.03)),
    "pine": ("min_scale: 0.8, max_scale: 1.4, ground_offset: 0.05, max_slope: 40.0, shadow_distance: 70.0, translucency: 0.3, inner_shade: 0.5, "
             "two_sided: true, impostor: Some((distance: 60.0, resolution: 128))", (0.3, 0.3, 0.05, 0.015)),
}
SOLID = "trunk: Some((strength: Some(0.25), density: 550.0, debris_seconds: 60.0))"


def patches(seed, size, share, reach=256.0):
    """Smooth islands about `size` metres large that cover `share` of the
    land, 0 to 1, for a square with sides of `reach` metres."""
    field = noise(512, seed, reach / size, 2.0)
    edge = np.quantile(field, 1 - share)
    return lambda x, z: np.clip((field[(z * 512 / reach).astype(int) % 512, (x * 512 / reach).astype(int) % 512] - edge) * 4 + 0.5, 0, 1)


def paint(density, level, reach, step=1):
    """`level(x, z)` gives 0 to 1 for arrays of places. `step`: texels (half a
    metre each) that share a level, which keeps the file short."""
    tiles, n = [], int(np.ceil(reach / TILE))
    spots = (np.arange(32) // step * step + step / 2) * TILE / 32
    for i in range(-n, n):
        for k in range(-n, n):
            x, z = np.meshgrid(i * TILE + spots, k * TILE + spots)
            rows = np.uint8(np.round(np.clip(level(x, z), 0, 1) * 9))
            if rows.max() == 0:
                continue
            text = [str(rows[0, 0])] if (rows == rows[0, 0]).all() else ["".join(map(str, r)) for r in rows]
            tiles.append(f"({i}, {k}): [" + ", ".join(f'"{r}"' for r in text) + "]")
    return f"Some((density: {number(density)}, tiles: {{" + ", ".join(tiles) + "}))"


def layer(scene, name, kind, density, level, reach=160.0, seed=1, step=1, *more, size=1.0):
    """Plants of a `KINDS`, `size` times as large, painted around the middle
    of the land."""
    looks, wind = KINDS[kind]
    if size != 1.0:
        looks = re.sub(r"(m(?:in|ax)_scale): ([\d.]+)", lambda m: f"{m[1]}: {number(float(m[2]) * size)}", looks)
    parts = [f'mesh_path: "meshes/{kind}.glb"', "count: 1", f"seed: {seed}", "half_extents: (8.0, 8.0)",
             f"paint: {paint(density, level, reach, step)}", looks, SWAY.format(*wind), *more]
    scene.add(name, place(), "foliage: Some((" + ", ".join(parts) + "))")
