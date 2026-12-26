"""What stands on the pavements: rails, signals, machines, bins, a food stall,
and the plaza with its basin."""
import numpy as np

from demo_kit import street
from demo_kit.scene import number, place, spin, triple
from ground import FIXED, KERB, cuboid, mesh, panel


def breaks(inside, pieces, strength, crumbs, seed, held="Bottom", density=700.0):
    return (f'breakable: Some((pieces: {pieces}, seed: {seed}, inside: "materials/{inside}.soxmaterial", strength: {number(strength)}, '
            f"density: {number(density)}, held_by: {held}, crumbs: {crumbs}, debris_seconds: 60.0))")


def built(half, up):
    """A box for bodies to meet, its foot at the entity."""
    return (f"collider: Some((shape: Compound([(translation: {triple((0, up, 0))}, rotation: (0.0, 0.0, 0.0, 1.0), shape: Cuboid(half_extents: {triple(half)}))]), "
            "restitution: 0.05, friction: 0.7))")


def machines(s, store):
    front = store.get("vending machine", street.vending)
    rows = [(11.9, 22.6, -90), (11.9, 21.4, -90), (11.9, 4.2, -90), (-11.9, 20.6, 90), (-11.9, -26.2, 90), (-14.6, 10.4, 180), (-15.8, 10.4, 180), (-44.9, 9.9, 90), (11.9, -20.0, -90), (-11.9, 39.2, 90)]
    for k, (x, z, yaw) in enumerate(rows):
        s.mesh(f"vending machine {k + 1}", *front, (x, KERB, z), yaw, 1.0, FIXED, "collider: Some((shape: Compound([(translation: (0.0, 0.95, -0.38), rotation: (0.0, 0.0, 0.0, 1.0), "
               "shape: Cuboid(half_extents: (0.5, 0.92, 0.38)))]), restitution: 0.05, friction: 0.7))", breaks("steel worn", 26, 30.0, 30, k % 3, density=250.0))
        a = np.radians(yaw)
        s.add(f"vending light {k + 1}", place((x + 0.06 * np.sin(a), KERB + 1.2, z + 0.06 * np.cos(a)), spin(yaw + 180)), panel((0.9, 1.2), (0.62, 0.84, 1.0), 3.0, 7.0))


def pavement(s, store):
    rail = store.get("rail", street.rail)
    k = 0
    for x, zs in ((7.45, (44, 36, 28, 8, 0, -8, -16, -24, -34, -42)), (-7.45, (44, 36, 28, 20, 8, -28, -36, -44))):
        for z in zs:
            k += 1
            s.mesh(f"rail {k}", *rail, (x, KERB, z), 90, 1.0, FIXED, built((2.0, 0.5, 0.05), 0.5))
    planter = store.get("planter", street.planter)
    for i, (x, z) in enumerate([(-8.6, 4.5), (-8.6, 1.5), (-8.6, -12.0), (-8.6, -15.0), (-8.6, -18.0), (-16.5, -24.2), (-22, -24.2), (-27.5, -24.2), (-22, 8.6), (-27.5, 8.6)]):
        s.mesh(f"planter {i + 1}", *planter, (x, KERB, z), 90 if x > -10 else 0, 1.0, FIXED, built((0.95, 0.45, 0.32), 0.45), breaks("concrete dark", 22, 45.0, 40, i % 3, density=2200.0))
    bags = store.get("bins", street.bin_and_bags)
    for i, (x, z, yaw) in enumerate([(11.6, 40.2, -90), (18.5, 3.2, 180), (-11.6, 20.8 + 1.8, 90), (11.6, -38.6, -90), (-43.6, -26.0, 90)]):
        s.mesh(f"bins {i + 1}", *bags, (x, KERB, z), yaw, 1.0, FIXED, built((0.8, 0.55, 0.42), 0.55))
    crate = store.get("crate", street.crate)
    rng = np.random.default_rng(2)
    piles = [(10.9, 5.6), (13.6, 2.7), (-13.4, 8.6), (10.8, 24.0), (-20.0, -23.0)]
    n = 0
    for x, z in piles:
        for c in range(6):
            n += 1
            s.mesh(f"crate {n}", *crate, (x + (c % 3) * 0.02 + (0.66 if c in (3, 4) else 0), KERB + 0.01 + 0.365 * (c % 3 if c < 3 else c - 3), z + (0.6 if c == 5 else 0)), rng.uniform(-9, 9), 1.0,
                   "rigid_body: Some((kind: Dynamic, mass: 3.0))", built((0.29, 0.17, 0.215), 0.18), breaks("crate blue", 9, 9.0, 6, n % 3, "Nothing", 300.0))
    signal = store.get("signal", street.signal)
    for i, (x, z, yaw) in enumerate([(7.9, 58.5, 180 + 180), (-7.9, -58.5, 180), (7.9, -58.5, 0), (-7.9, 58.5, 180)]):
        s.mesh(f"signal {i + 1}", *signal, (x, KERB, z), yaw)
    grate = store.get("grate", street.grate)
    for i, (x, z) in enumerate([(9.3, 2.0), (-4.0, -8.0), (4.6, 26.0)]):
        s.mesh(f"grate {i + 1}", *grate, (x, KERB if abs(x) > 7 else 0.0, z), 90)


def stall(s, store):
    """The noodle stall at the mouth of the alley, under a sheet of plastic."""
    at = np.array([10.4, KERB, -0.6])
    s.mesh("noodle stall", *store.get("noodle stall", street.noodle_stall), at, -90, 1.0, FIXED, built((1.45, 0.55, 0.6), 0.55))
    for k, z in enumerate((-1.3, 0.0, 1.3)):
        s.lamp(f"stall light {k + 1}", at + [-1.05, 1.95, z], (1.0, 0.30, 0.10), 5.0, 6.0)
    s.lamp("stall lamp", at + [0.2, 2.2, 0.0], (1.0, 0.66, 0.36), 9.0, 7.0, True)


def plaza(s, store):
    """The basin, its water, and a rim one can sit on."""
    x, z = -28.0, -7.5
    wide = 13.0
    s.mesh("basin", *store.get("basin", lambda: street.pool(wide, wide)), (x, KERB, z))
    for k, (dx, dz, w, d) in enumerate(((0, wide / 2 + 0.3, wide + 1.2, 0.6), (0, -wide / 2 - 0.3, wide + 1.2, 0.6), (wide / 2 + 0.3, 0, 0.6, wide), (-wide / 2 - 0.3, 0, 0.6, wide))):
        s.solid(f"basin rim {k + 1}", (x + dx, KERB + 0.25, z + dz), (w, 0.5, d))
    s.add("basin water", place((x, KERB + 0.36, z)),
          f"water_surface: Some((size: ({wide}, {wide}), depth: 0.4, wave_height: 0.02, wave_length: 1.6, ripples: 0.6, clarity: 1.6, color: (0.01, 0.05, 0.09), foam: 0.0, roughness: 0.03))",
          "water_volume: Some((buoyancy: 1.4, drag: 2.0))", f"collider: Some((shape: Cuboid(half_extents: ({wide / 2}, 0.2, {wide / 2})), sensor: true))")
    for k, (dx, dz, color) in enumerate(((-4, -4, (0.1, 0.7, 1.0)), (4, 4, (0.1, 0.7, 1.0)), (-4, 4, (1.0, 0.15, 0.6)), (4, -4, (1.0, 0.15, 0.6)))):
        s.lamp(f"basin light {k + 1}", (x + dx, KERB + 1.2, z + dz), color, 7.0, 9.0)


def build(s, store):
    machines(s, store)
    pavement(s, store)
    stall(s, store)
    plaza(s, store)
