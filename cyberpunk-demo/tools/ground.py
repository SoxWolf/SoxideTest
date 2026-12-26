"""Where things stand: fronts of houses, and meshes that are written once."""
from pathlib import Path

import numpy as np

from demo_kit.scene import number, place, spin, triple
from demo_kit.street import KERB

FIXED = "rigid_body: Some((kind: Fixed, mass: 0.0))"


class Store:
    """The meshes of the demo; each is made at most once."""

    def __init__(self, contents, fresh=True):
        self.folder, self.known, self.fresh = Path(contents) / "meshes", {}, fresh
        self.folder.mkdir(parents=True, exist_ok=True)

    def get(self, name, make, clusters=False):
        """Path and materials. `clusters`: drawn piece by piece, as much as the
        screen can show."""
        if name not in self.known:
            mesh = make()
            mesh.write(self.folder / f"{name}.glb")
            end = "glb"
            if clusters:
                end = "soxmesh"
                (self.folder / f"{name}.soxmesh").write_text(f'(\n    source: "{name}.glb",\n    virtual_geometry: true,\n)\n')
            self.known[name] = (f"meshes/{name}.{end}", mesh.materials(), mesh.triangles())
        return self.known[name][:2]


class Front:
    """The foot of a wall: `at` its middle on the ground, looking to `yaw`
    (0 = +Z, 90 = +X)."""

    def __init__(self, at, yaw):
        self.at, self.yaw = np.array([at[0], KERB, at[1]], float), yaw

    def to(self, along, up, out=0.0):
        a = np.radians(self.yaw)
        return self.at + np.array([np.cos(a), 0, -np.sin(a)]) * along + [0, up, 0] + np.array([np.sin(a), 0, np.cos(a)]) * out


def mesh(path, materials):
    names = ", ".join(f'Some("materials/{m}.soxmaterial")' for m in materials)
    return f'mesh3d: Some((mesh_path: Some("{path}"), materials: [{names}]))'


def panel(size, color, intensity, reach, two_sided=False, shadows=False):
    """The light of a glowing rectangle."""
    return (f"rect_light: Some((color: {triple(color)}, intensity: {number(intensity)}, range: {number(reach)}, width: {number(size[0])}, height: {number(size[1])}, "
            f"two_sided: {str(two_sided).lower()}, cast_shadows: {str(shadows).lower()}))")


def cuboid(size, friction=0.7):
    return f"collider: Some((shape: Cuboid(half_extents: {triple(np.divide(size, 2))}), restitution: 0.05, friction: {number(friction)}))"


def facing(yaw):
    """A `RectLight` shines along -Z: turned to shine out of a wall."""
    return spin(yaw + 180)


__all__ = ["FIXED", "Front", "KERB", "Store", "cuboid", "facing", "mesh", "panel", "place"]
