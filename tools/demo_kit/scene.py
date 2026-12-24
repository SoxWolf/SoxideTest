"""Scene and material files, one component per line so that they stay easy to
read and to change by hand."""
from pathlib import Path

import numpy as np


def number(v):
    text = f"{float(v):.4f}".rstrip("0")
    return text + "0" if text.endswith(".") else ("0.0" if text == "-0.0" else text)


def triple(v):
    return "(" + ", ".join(number(c) for c in v) + ")"


def spin(yaw=0.0, pitch=0.0):
    """Quaternion: first tilted up by `pitch`, then turned by `yaw`, degrees."""
    y, p = np.radians(yaw) / 2, np.radians(pitch) / 2
    return (np.cos(y) * np.sin(p), np.sin(y) * np.cos(p), -np.sin(y) * np.sin(p), np.cos(y) * np.cos(p))


def looking(eye, target):
    d = np.subtract(target, eye).astype(float)
    return spin(np.degrees(np.arctan2(-d[0], -d[2])), np.degrees(np.arctan2(d[1], np.hypot(d[0], d[2]))))


def place(at=(0, 0, 0), rotation=(0, 0, 0, 1), scale=(1, 1, 1)):
    return (f"scene_entity: Some((transform: (translation: {triple(at)}, rotation: {triple(rotation)}, "
            f"scale: {triple(scale)})))")


class Scene:
    def __init__(self):
        self.rows = []

    def add(self, name, *components):
        lines = "".join(f"                {c},\n" for c in components if c)
        self.rows.append(f'        (\n            overrides: (\n                name: "{name}",\n{lines}'
                         "            ),\n        ),\n")

    def mesh(self, name, path, materials, at=(0, 0, 0), yaw=0.0, scale=1.0, *more):
        names = ", ".join(f'Some("materials/{m}.soxmaterial")' for m in materials)
        self.add(name, place(at, spin(yaw), (scale,) * 3),
                 f'mesh3d: Some((mesh_path: Some("{path}"), materials: [{names}]))', *more)

    def solid(self, name, at, size, yaw=0.0):
        """What bodies, plants and rain meet, without a picture of its own."""
        self.add(name, place(at, spin(yaw)), "rigid_body: Some((kind: Fixed, mass: 0.0))",
                 f"collider: Some((shape: Cuboid(half_extents: {triple(np.divide(size, 2))}), "
                 "restitution: 0.05, friction: 0.7))")

    def lamp(self, name, at, color, intensity, reach, shadows=False):
        self.add(name, place(at), f"point_light: Some((color: {triple(color)}, intensity: {number(intensity)}, "
                 f"range: {number(reach)}, cast_shadows: {str(shadows).lower()}, source_radius: 0.06))")

    def write(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text("(\n    instances: [\n" + "".join(self.rows) + "    ],\n)\n")


def material(folder, name, color=(1, 1, 1), surface=None, rough=1.0, metal=None, **more):
    """`surface` names the three pictures `surfaces` wrote."""
    lines = [f"base_color: {triple((*color, 1.0) if len(color) == 3 else color)}",
             f"metallic: {number((1.0 if surface else 0.0) if metal is None else metal)}",
             f"roughness: {number(rough)}"]
    if surface:
        for slot, kind in (("base_color", "color"), ("normal", "normal"), ("metallic_roughness", "orm"),
                           ("occlusion", "orm")):
            lines.append(f'{slot}_texture: Some("textures/{surface}_{kind}.jpg")')
    lines += [f"{key}: {value}" for key, value in more.items()]
    Path(folder).mkdir(parents=True, exist_ok=True)
    (Path(folder) / f"{name}.soxmaterial").write_text("(\n" + "".join(f"    {l},\n" for l in lines) + ")\n")
