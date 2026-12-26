"""The district itself: two blocks along an avenue, the streets around them,
towers in the mist.

The avenue runs along Z at x = 0. Each block is 66 x 126 meters with its
pavement; the west one has a plaza open to the avenue.
"""
import numpy as np

import looks
from demo_kit import city, palaces, street
from demo_kit.scene import place, spin, triple
from ground import Front, KERB, facing, panel

# name: seed, width, depth, storeys, style, shops, light along the crown
HOUSES = {
    "tiled flats": (1, 18, 20, 11, "flats", ("noodles", "shop", "shutter", "awning"), None),
    "balconies": (2, 18, 20, 15, "balconies", ("shop", "awning", "noodles"), None),
    "honeycomb": (3, 20, 22, 20, "honeycomb", ("shop",), "glow gold"),
    "palace": (4, 18, 20, 8, "palace", ("shop", "shop", "shutter", "shop"), None),
    "facets": (5, 16, 20, 10, "folded", ("shop", "shop", "shop"), "glow warm"),
    "corner palace": (6, 10, 14, 4, "palace", ("shop", "shop"), "glow gold"),
    "brass fins": (7, 18, 20, 17, "fins", ("shop", "shop", "shutter"), "glow gold"),
    "old workshops": (8, 16, 20, 7, "workshops", ("shutter", "shop", "noodles"), None)}

# Fronts on the avenue and the plaza: house, middle of its front, heading.
AVENUE = [
    ("facets", (12.5, 48.5), -90), ("balconies", (12.5, 31.0), -90), ("palace", (12.5, 12.8), -90), ("tiled flats", (12.5, -10.6), -90),
    ("honeycomb", (12.5, -29.8), -90), ("old workshops", (12.5, -48.6), -90),
    ("brass fins", (-12.5, 48.2), 90), ("tiled flats", (-12.5, 30.0), 90), ("corner palace", (-12.5, 15.0), 90),
    ("palace", (-12.5, -34.2), 90), ("facets", (-12.5, -51.4), 90),
    ("honeycomb", (-45.5, 0.0), 90), ("balconies", (-45.5, -19.2), 90)]
# The rest is seen from other streets, or over the roofs.
BEHIND = [
    *[(kind, (67.5, z), 90) for kind, z in (("tiled flats", 48), ("brass fins", 29), ("old workshops", 11), ("balconies", -7), ("facets", -25), ("palace", -46))],
    *[(kind, (-67.5, z), -90) for kind, z in (("balconies", 48), ("old workshops", 30), ("facets", 13), ("palace", -30), ("brass fins", -49))],
    ("old workshops", (40, 57.5), 0), ("facets", (40, -57.5), 180), ("palace", (-40, 57.5), 0), ("old workshops", (-40, -57.5), 180),
    *[(kind, (x, -82.5), 0) for kind, x in (("honeycomb", 22.8), ("palace", 42), ("tiled flats", 60.5), ("balconies", -21.8), ("facets", -39), ("brass fins", -56.5))],
    *[(kind, (x, 82.5), 180) for kind, x in (("balconies", 21.8), ("tiled flats", 40), ("facets", 57.5), ("old workshops", -20.8), ("honeycomb", -39.5), ("palace", -59))],
    *[(kind, (92.5, z), -90) for kind, z in (("brass fins", 40), ("facets", 20), ("tiled flats", 0), ("balconies", -20), ("old workshops", -40))],
    *[(kind, (-92.5, z), 90) for kind, z in (("palace", 40), ("balconies", 20), ("facets", 0), ("honeycomb", -21), ("tiled flats", -42))]]

VOID = ((-12.5, -45.5), (-25.0, 9.5))  # the plaza: x, z


def height(name):
    return city.GROUND + HOUSES[name][3] * city.STOREY


def streets(s, store):
    s.solid("ground", (0, -0.5, 0), (222, 1, 202))
    for k, (x, z, wide, deep) in enumerate(((0, 101.5, 224, 1), (0, -101.5, 224, 1), (111.5, 0, 1, 204), (-111.5, 0, 1, 204))):
        s.solid(f"end of the district {k + 1}", (x, 10, z), (wide, 20, deep))
    s.mesh("land", *store.get("land", land), (0, -0.05, 0))
    avenue = store.get("avenue", lambda: street.road(126, crossings=(-50, 14, 50)))
    s.mesh("avenue", *avenue)
    s.mesh("avenue north", *store.get("avenue north", lambda: street.road(220)), (0, 0, -187))
    s.mesh("avenue south", *store.get("avenue south", lambda: street.road(40)), (0, 0, 97))
    side = store.get("side street", lambda: street.road(126))
    cross = store.get("cross street", lambda: street.road(66))
    for x in (-80, 80):
        s.mesh(f"side street {x}", *side, (x, 0, 0))
        for z in (-70, 70):
            s.mesh(f"cross street {x} {z}", *cross, (x / 2, 0, z), 90)
    crossing = store.get("crossing", lambda: street.road(14, lanes=(), ends=False))
    for x in (-80, 0, 80):
        for z in (-70, 70):
            s.mesh(f"crossing {x} {z}", *crossing, (x, 0, z))
    walks = {"block": (66, 126, ((40, 0), (-40, 0))), "far pavement": (80, 24, ((47, -89), (-47, -89), (47, 89), (-47, 89))), "side pavement": (24, 154, ((99, 0), (-99, 0)))}
    for name, (wide, long, spots) in walks.items():
        slab = store.get(name, lambda: street.pavement(wide, long))
        for k, (x, z) in enumerate(spots):
            s.mesh(f"{name} {k + 1}", *slab, (x, 0, z))
            s.solid(f"{name} ground {k + 1}", (x, KERB / 2, z), (wide, KERB, long))
    s.mesh("pavement north", *store.get("pavement north", lambda: street.pavement(14, 180)), (14, 0, -191))
    s.mesh("pavement north 2", *store.get("pavement north", None), (-14, 0, -191))


def land():
    m = city.new()
    m.polygon("concrete dark", [(-600, 0, 600), (600, 0, 600), (600, 0, -600), (-600, 0, -600)], (0, 1, 0))
    return m


def raised(name):
    seed, wide, deep, floors, style, shops, light = HOUSES[name]
    if style in palaces.STYLES:
        return palaces.mansion(seed, wide, deep, floors, style, shops, light)
    return city.building(seed, wide, deep, floors, style, shops)


def houses(s, store):
    for k, (kind, at, yaw) in enumerate(AVENUE + BEHIND):
        _, wide, deep, _, _, shops, _ = HOUSES[kind]
        path, materials = store.get(kind, lambda: raised(kind), clusters=True)
        front = Front(at, yaw)
        s.mesh(f"house {k + 1}", path, materials, front.to(0, 0), yaw)
        s.solid(f"house {k + 1} body", front.to(0, height(kind) / 2, -deep / 2), (wide, height(kind), deep), yaw)
        shop_lights(s, k + 1, front, wide, shops, k < len(AVENUE))


def shop_lights(s, k, front, wide, shops, near):
    """What falls out of the shop windows."""
    n = max(1, round(wide / 4.4))
    for i in range(n):
        if shops[i % len(shops)] == "shutter":
            continue
        color = [(1.0, 0.58, 0.26), (1.0, 0.72, 0.44), (1.0, 0.46, 0.16), (0.92, 0.84, 0.72)][(k + 3 * i) % 4]
        at = front.to(-wide / 2 + (i + 0.5) * wide / n, 1.9, 0.02)
        s.add(f"shop light {k} {i + 1}", place(at, facing(front.yaw)), panel((wide / n - 0.7, 2.6), color, 7.0 if near else 5.0, 10.0))


def towers(s, store):
    kinds = [("tower 1", 11, 34, 150, "glow warm", 6), ("tower 2", 12, 30, 190, "glow gold", 3), ("tower 3", 13, 42, 130, "glow teal", 4), ("tower 4", 14, 28, 230, "glow white", 6),
             ("tower 5", 15, 38, 170, "glow gold", 5)]
    rng = np.random.default_rng(5)
    spots = [(sx * x, z) for x, z in ((42, -135), (44, -190), (40, -240), (90, -150), (100, -215), (150, -120), (160, -190), (150, -50), (165, 20), (150, 95), (95, 150), (40, 160), (130, 170)) for sx in (-1, 1)]
    for k, (x, z) in enumerate(spots):
        name, seed, wide, tall, glow, sides = kinds[(k * 2 + k // 5) % 5]
        path, materials = store.get(name, lambda: palaces.spire(seed, wide, tall, glow, sides), clusters=True)
        s.mesh(f"tower {k + 1}", path, materials, (x + rng.uniform(-5, 5), 0, z + rng.uniform(-6, 6)), 90 * int(rng.integers(0, 4)), rng.uniform(0.75, 1.15))
        if abs(x) < 60:
            s.solid(f"tower {k + 1} foot", (x, 20, z), (wide, 40, wide))
    s.mesh("gate", *store.get("gate", palaces.gate, clusters=True), (0, 0, -400))


def lamps(s, store):
    """Street lamps, each with the shaft of light the damp air shows."""
    path, materials = store.get("lamp post", street.lamp_post)
    haze = store.get("shaft of light", shaft)
    rows = [(7.7, z, 90) for z in range(-52, 60, 21)] + [(-7.7, z + 10.5, -90) for z in range(-62, 50, 21)]
    rows += [(7.7, z, 90) for z in range(-90, -240, -30)] + [(-7.7, z, -90) for z in range(-105, -240, -30)]
    rows += [(x, sz * 62.3, 180 if sz > 0 else 0) for sz in (-1, 1) for x in (-60, -35, 20, 45, 66)]
    rows += [(sx * 72.3, z, -90 if sx > 0 else 90) for sx in (-1, 1) for z in (-40, -12, 16, 44)]
    for k, (x, z, yaw) in enumerate(rows):
        a = np.radians(yaw)
        head = np.array([x, KERB, z]) + np.array([-np.sin(a), 0, -np.cos(a)]) * 2.2
        s.mesh(f"lamp post {k + 1}", path, materials, (x, KERB, z), yaw)
        near = abs(x) < 10 and abs(z) < 65
        s.add(f"lamp light {k + 1}", place(head + [0, 7.6, 0], spin(0, -90)),
              f"spot_light: Some((color: {triple((1.0, 0.68, 0.34))}, intensity: 46.0, range: 17.0, inner_angle_deg: 34.0, outer_angle_deg: 62.0, cast_shadows: {str(near).lower()}, source_radius: 0.12))")
        if near:
            s.mesh(f"lamp haze {k + 1}", *haze, head + [0, 7.6, 0])


def shaft():
    m = city.new()
    m.lathe("haze", [(0.25, 0.0), (3.6, -7.4)], sides=28, crease=180)
    for part in m.parts.values():
        part.uvs = [np.stack([np.zeros(len(p)), np.where(np.asarray(p)[:, 1] < -1, 1.0, 0.0)], 1) for p in part.points]
    return m


def signs(s, store):
    """Plates on the walls: upright ones over the pavement, wide ones over the
    shops, and what plays on the large screens."""
    rng = np.random.default_rng(12)
    upright, across = list(looks.UPRIGHT), list(looks.ACROSS)
    tall = store.get("tall sign", street.tall_sign)
    flat = store.get("wide sign", street.wide_sign)
    dress = lambda materials, first: [first if m == "sign" else m for m in materials]
    count = 0
    for k, (kind, at, yaw) in enumerate(AVENUE + BEHIND):
        wide, floors, front = HOUSES[kind][1], HOUSES[kind][3], Front(at, yaw)
        near = k < len(AVENUE)
        for i in range(int(rng.integers(3, 6)) if near else 1):
            name = upright[count % len(upright)]
            count += 1
            size = rng.uniform(0.9, 1.7)
            spot = front.to((i + rng.uniform(0.2, 0.8)) * wide / (5 if near else 1) - wide / 2, min(rng.uniform(5.2, 13.0) + size * 1.9, height(kind) - 3), 0.0)
            if hides_screen(at, front, spot):
                continue
            s.mesh(f"sign {count}", tall[0], dress(tall[1], f"sign {name}"), spot, yaw, size)
            middle = spot + (front.to(0, 0, 1) - front.to(0, 0, 0)) * (0.82 * size)
            s.add(f"sign light {count}", place(middle, spin(yaw + 90)), panel((0.95 * size, 3.8 * size), looks.shine(name), 9.0, 15.0, two_sided=True))
        for i in range(2 if near else 1):
            name = across[(k * 2 + i * 3) % len(across)]
            spot = front.to((i - 0.5) * wide * 0.5 if near else 0, city.GROUND - 0.5, 0.16)
            s.mesh(f"shop sign {k + 1} {i + 1}", flat[0], dress(flat[1], f"sign {name}"), spot, yaw)
            s.add(f"shop sign light {k + 1} {i + 1}", place(spot + (front.to(0, 0, 1) - front.to(0, 0, 0)) * 0.24, facing(yaw)), panel((3.6, 0.95), looks.shine(name), 8.0, 11.0))
    screens(s, store)


SCREENS = [("aurea", (8.0, 12.0), (-45.5, 0.0), 90, 13.0), ("vanta", (8.0, 12.0), (-45.5, -19.2), 90, 13.0), ("somna", (5.4, 8.1), (12.5, -29.8), -90, 16.0),
           ("oxide", (5.4, 8.1), (12.5, 31.0), -90, 19.0), ("kasai", (5.4, 8.1), (-12.5, 48.2), 90, 15.0), ("aria", (5.4, 8.1), (-12.5, -34.2), 90, 17.0),
           ("vanta", (12.0, 18.0), (22.8, -82.5), 0, 40.0), ("kasai", (10.0, 15.0), (-21.8, -82.5), 0, 34.0), ("oxide", (10.0, 15.0), (21.8, 82.5), 180, 32.0)]


def hides_screen(at, front, spot):
    """Whether a sign here would hang in front of a large screen."""
    along = front.to(1, 0) - front.to(0, 0)
    return any(house == at and abs((spot - front.to(0, 0)) @ along) < wide / 2 + 0.6 and abs(spot[1] - KERB - up) < tall / 2 + 3.2 for _, (wide, tall), house, _, up in SCREENS)


def screens(s, store):
    for k, (name, (wide, tall), at, yaw, up) in enumerate(SCREENS):
        path, materials = store.get(f"screen {wide:.0f} by {tall:.0f}", lambda: street.screen(wide, tall))
        front = Front(at, yaw)
        s.mesh(f"screen {k + 1}", path, [f"screen {name}" if m == "screen" else m for m in materials], front.to(0, up), yaw)
        color = np.array(looks.cast(looks.ADVERTS[name][2])) + 0.12
        s.add(f"screen light {k + 1}", place(front.to(0, up, 0.6), facing(yaw)), panel((wide, tall), color, 26.0, 46.0))


def overhead(s, store):
    """The railway over the cross street, a bridge from house to house, cables."""
    span = store.get("viaduct", street.viaduct)
    for k in range(11):
        x = -100 + 20 * k
        s.mesh(f"viaduct {k + 1}", *span, (x, 0, -70))
        s.solid(f"viaduct pier {k + 1}", (x - 10, 5, -70), (1.6, 10, 2.0))
    s.mesh("footbridge", *store.get("footbridge", street.footbridge), (0, 15.5, -29.8))
    rng = np.random.default_rng(3)
    for k, z in enumerate((52, 38, 24, 6.5, -6, -20, -42, -55)):
        high = rng.uniform(8, 15)
        ends = [(-12.6 if not -25 < z < 9.5 else -7.7, high if not -25 < z < 9.5 else 7.6, z), (12.6, high + rng.uniform(-2, 3), z + rng.uniform(-5, 5))]
        s.mesh(f"cables {k + 1}", *store.get(f"cables {k + 1}", lambda: street.cables(ends, rng.uniform(0.6, 1.8), 5, k + 1)))


def roof_of_the_plaza(s, store):
    """A vault of brass triangles from the houses to the avenue."""
    (x0, x1), (z0, z1) = VOID
    wide, deep, legs = x0 - x1, z1 - z0, 4
    middle = np.array([(x0 + x1) / 2, KERB, (z0 + z1) / 2])
    s.mesh("vault", *store.get("vault", lambda: palaces.vault(wide, deep, 17.0, 27.0, legs=legs), clusters=True), middle)
    for k in range(legs):
        s.solid(f"vault leg {k + 1}", middle + [wide / 2, 4.5, (k + 0.5) / legs * deep - deep / 2], (0.7, 9.0, 0.7))
    for k, (x, z) in enumerate(((-8, -9), (-8, 9), (8, -9), (8, 9))):
        s.add(f"vault light {k + 1}", place(middle + [x, 9.0, z], spin(0, 90)), "spot_light: Some((color: (1.0, 0.62, 0.28), intensity: 150.0, range: 26.0, inner_angle_deg: 30.0, outer_angle_deg: 62.0))")


def build(s, store):
    streets(s, store)
    houses(s, store)
    towers(s, store)
    roof_of_the_plaza(s, store)
    lamps(s, store)
    signs(s, store)
    overhead(s, store)
