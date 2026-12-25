"""Where everything stands. The sizes and places of what can be used are those
that the scripts and the tests count on; the rest is there to look at."""

from painting import hero, scenery, things
from ron import entity, number, place, sprite, text

FOLDER = "pictures/"

# Pictures of one thing each: name and who paints it.
PICTURES = {
    "crate": things.crate, "ball": things.ball, "button": things.plate, "button_bed": things.plate_bed,
    "door": things.door, "plank": things.plank, "wedge": things.wedge, "raft": things.raft, "lift": things.lift,
    "basket_back": lambda: things.basket(False), "basket_front": lambda: things.basket(True),
    "mill": scenery.mill, "wheel": scenery.wheel, "tower": scenery.tower, "oak": scenery.oak,
    "apple_tree": scenery.apple_tree, "spruce": scenery.spruce, "bush": scenery.bush, "flowers": scenery.flowers,
    "rocks": scenery.rocks, "fence": scenery.fence, "signpost": scenery.signpost, "scaffold": scenery.scaffold,
    "crane": scenery.crane, "bunting": scenery.bunting, "ivy": scenery.ivy, "far_bank": scenery.far_bank,
    "water": scenery.water, "waves_back": lambda: scenery.waves(3), "waves_front": lambda: scenery.waves(0),
    "leaf_gold": lambda: scenery.leaf("e0a23a"), "leaf_red": lambda: scenery.leaf("c65a32"), "smoke": scenery.smoke,
}

# How large each picture is in the world, and where its origin lies in it.
# The same as the `Canvas(width, height, origin)` of whoever paints it.
FRAMES = {
    "crate": (1.0, 1.0), "ball": (0.5, 0.5), "button": (1.5, 0.25), "button_bed": (2.4, 0.5), "door": (0.75, 3.0),
    "plank": (4.0, 0.4), "wedge": (1.2, 1.1), "raft": (3.6, 1.9, -1.8, -0.55), "lift": (3.4, 1.8, -1.7, -0.3),
    "basket_back": (2.5, 1.9, -1.25, -0.85), "basket_front": (2.5, 1.9, -1.25, -0.85),
    "mill": (9.0, 8.4, -4.5, -0.6), "wheel": (4.6, 4.6), "tower": (6.4, 11.6, -3.2, -0.2), "oak": (8.6, 8.4, -4.3, -0.2),
    "apple_tree": (4.8, 4.8, -2.4, -0.2), "spruce": (4.4, 8.6, -2.2, -0.2), "bush": (3.0, 1.7, -1.5, -0.2),
    "flowers": (2.4, 1.0, -1.2, -0.15), "rocks": (2.4, 1.3, -1.2, -0.15), "fence": (4.0, 1.4, -2.0, -0.15),
    "signpost": (1.6, 2.0, -0.8, -0.1), "scaffold": (4.4, 3.9, -2.2, -0.05), "crane": (4.4, 11.0, -2.2, -0.2),
    "bunting": (6.6, 4.0, -3.3, -0.2), "ivy": (1.6, 4.4, -0.8, -4.2), "far_bank": (13.4, 4.0, -6.7, -1.6),
    "water": (12.0, 1.5, 0.0, 0.0), "waves_back": (13.0, 0.6, 0.0, -0.35), "waves_front": (13.0, 0.6, 0.0, -0.35),
    "leaf_gold": (0.3, 0.3), "leaf_red": (0.3, 0.3), "smoke": (1.6, 1.6),
}


def picture(name, flip=False, size=1.0, color=None):
    frame = FRAMES[name]
    w, h = frame[:2]
    x, y = frame[2:] if len(frame) == 4 else (-w / 2, -h / 2)
    ax = -x / w
    return sprite(f"{FOLDER}{name}.png", (w * size, h * size), (1 - ax if flip else ax, -y / h), flip, color)


def script(path, **values):
    if not values:
        return f"Some([(path: {text('logic/' + path + '.rhai')})])"
    inside = ", ".join(f'"{key}": {value if isinstance(value, (str, list)) else number(value)}' for key, value in values.items())
    return f"Some([(path: {text('logic/' + path + '.rhai')}, values: {{{inside}}})])"


def box(w, h, more=""):
    return f"Some((shape: Box(half_extents: ({number(w)}, {number(h)})){more}))"


# -- the parts of the scene


def basics():
    yield entity({
        "name": '"camera"',
        "transform2d": place((10.67, 6.5), 0.0),
        "camera2d": "Some((active: true, view_size: (21.3333, 12.0), keep_aspect: true, clear_color: (0.55, 0.42, 0.27, 1.0)))",
    })
    yield entity({"name": '"valley"', "transform2d": place((0.0, -1.0), 0.0), "tilemap": 'Some((path: "valley.soxtilemap"))'})
    yield entity({"name": '"level"', "transform2d": place((0.0, 0.0), 0.0), "tilemap": 'Some((path: "level.soxtilemap"))'})
    yield entity({
        "name": '"hero"',
        "transform2d": place((4.0, 3.5), -0.2),
        "sprite": sprite("pictures/hero.png", (hero.SIZE, hero.SIZE), (0.5, 0.62 / hero.SIZE)),
        "sprite_animator": 'Some((sheet: "hero.soxspritesheet", clip: "idle"))',
        "tile_body": "Some((half_extents: (0.3, 0.45), offset: (0.0, -0.05)))",
    })


def playthings():
    for at in ((21.5, 3.5), (22.8, 3.5), (22.8, 4.5)):
        yield entity({"transform2d": place(at, -0.3)}, "entities/crate.soxentity")
    yield entity({
        "name": '"button"', "transform2d": place((26.0, 3.125), -0.35), "sprite": picture("button"),
        "collider2d": box(0.7, 0.12, ", sensor: true"), "scripts": script("button"),
    })
    yield entity({
        "name": '"door"', "transform2d": place((30.0, 4.5), -1.0), "sprite": picture("door"),
        "rigid_body2d": "Some((kind: Kinematic))", "collider2d": box(0.25, 1.5), "scripts": script("door"),
    })
    yield entity({
        "name": '"wedge"', "transform2d": place((34.0, 3.5), -0.5), "sprite": picture("wedge"),
        "collider2d": "Some((shape: Polygon(points: [(-0.5, -0.5), (0.5, -0.5), (0.0, 0.5)]), friction: 1.0))",
    })
    yield entity({
        "name": '"seesaw"', "transform2d": place((34.0, 4.13), -0.45), "sprite": picture("plank"),
        "rigid_body2d": "Some((mass: 2.0, angular_damping: 1.0))", "collider2d": box(2.0, 0.125, ", friction: 1.0"),
    })
    for name, look, start, end, speed in (("ferry", "raft", [39.5, 2.75], [48.5, 2.75], 3.0),
                                          ("lift", "lift", [52.5, 2.75], [52.5, 7.75], 2.5)):
        yield entity({
            "name": text(name), "transform2d": place(start, -0.4), "sprite": picture(look),
            "rigid_body2d": "Some((kind: Kinematic))", "collider2d": box(1.5, 0.25),
            "scripts": script("shuttle", **{"from": start, "to": end, "speed": speed}),
        })
    yield entity({
        "name": '"basket"', "transform2d": place((59.5, 8.75), -0.1), "sprite": picture("basket_front"),
        "collider2d": "Some((shape: Polygon(points: [(-1.0, -0.75), (1.0, -0.75), (1.0, 0.75), (0.85, 0.75), "
                      "(0.85, -0.6), (-0.85, -0.6), (-0.85, 0.75), (-1.0, 0.75)])))",
    })
    yield entity({"name": '"basket back"', "transform2d": place((59.5, 8.75), -0.35), "sprite": picture("basket_back")})
    yield entity({
        "name": '"goal"', "transform2d": place((59.5, 8.5), 0.0),
        "collider2d": box(0.8, 0.3, ", sensor: true"), "scripts": script("basket"),
    })
    for at in ((4.5, 7.6), (13.0, 6.6), (21.5, 7.6), (34.0, 6.4), (44.0, 5.4), (56.0, 8.6)):
        yield entity({"transform2d": place(at, -0.6)}, "entities/coin.soxentity")


def river():
    yield entity({"name": '"far bank"', "transform2d": place((44.1, 2.3), -6.0), "sprite": picture("far_bank")})
    yield entity({"name": '"mill"', "transform2d": place((46.4, 3.1), -5.5), "sprite": picture("mill")})
    yield entity({"name": '"mill wheel"', "transform2d": place((42.6, 3.9), -5.0), "sprite": picture("wheel"),
                  "scripts": script("turn", speed=-22.0)})
    for i in range(4):
        yield entity({"name": text(f"smoke {i + 1}"), "transform2d": place((48.05, 10.4), -5.6), "sprite": picture("smoke"),
                      "scripts": script("smoke", begin=i / 4)})
    yield entity({"name": '"waves behind"', "transform2d": place((37.5, 2.42), -0.45), "sprite": picture("waves_back"),
                  "scripts": script("sway", far=[0.45, 0.02], seconds=6.0)})
    yield entity({
        "name": '"river"', "transform2d": place((44.0, 1.65), -0.06),
        "collider2d": box(6.0, 0.65, ", sensor: true"), "scripts": script("river", surface=2.3),
    })
    yield entity({"name": '"water"', "transform2d": place((38.0, 0.85), -0.06), "sprite": picture("water")})
    yield entity({"name": '"waves in front"', "transform2d": place((37.5, 2.34), -0.05), "sprite": picture("waves_front"),
                  "scripts": script("sway", far=[-0.5, 0.025], seconds=4.6)})


# Picture, place of its foot, depth, size, mirrored.
STANDING = [
    ("spruce", (2.6, 3.0), -4.2, 0.95, False), ("scaffold", (5.0, 3.0), -3.0, 1.0, False), ("flowers", (6.1, 3.0), -2.0, 0.8, False),
    ("signpost", (7.6, 3.05), -2.0, 1.0, False), ("bush", (9.0, 3.45), -4.0, 0.9, False),
    ("oak", (12.6, 6.0), -4.0, 0.82, False), ("rocks", (14.5, 5.95), -2.5, 0.75, True), ("flowers", (11.9, 6.0), -2.0, 0.7, True),
    ("spruce", (19.2, 3.0), -4.2, 0.72, False), ("spruce", (17.9, 3.0), -4.4, 0.95, True), ("bush", (19.4, 3.0), -3.5, 0.85, True),
    ("scaffold", (22.0, 3.0), -3.0, 1.0, True), ("fence", (24.9, 3.0), -3.4, 1.0, False), ("apple_tree", (25.0, 3.0), -4.0, 1.0, False),
    ("tower", (30.0, 3.0), -3.8, 1.0, False), ("bush", (32.9, 3.0), -3.0, 0.75, False), ("rocks", (36.7, 2.95), -2.5, 0.85, False),
    ("spruce", (35.6, 3.0), -4.3, 0.8, False), ("spruce", (37.0, 3.0), -4.5, 0.6, True), ("flowers", (35.4, 3.0), -2.0, 0.8, False),
    ("rocks", (50.4, 2.9), -2.5, 0.7, True), ("crane", (52.5, 2.0), -3.0, 1.0, False),
    ("apple_tree", (55.4, 8.0), -4.0, 0.95, True), ("fence", (57.0, 8.0), -3.4, 1.0, False), ("fence", (61.0, 8.0), -3.4, 1.0, False),
    ("bunting", (59.0, 8.0), -3.0, 0.95, False), ("bush", (61.4, 8.0), -2.8, 0.8, False), ("flowers", (57.6, 8.0), -2.0, 0.8, False),
    ("ivy", (2.05, 12.6), 0.2, 1.1, False), ("ivy", (1.95, 8.4), 0.2, 0.9, True), ("ivy", (29.2, 12.8), 0.2, 1.0, False),
    ("ivy", (31.0, 11.0), 0.2, 1.0, True), ("ivy", (54.0, 7.95), 0.2, 0.8, False), ("ivy", (62.05, 12.9), 0.2, 1.0, True),
    ("button_bed", (26.0, 3.02), 0.1, 1.0, False),
]


def surroundings():
    for name, at, z, size, flip in STANDING:
        yield entity({"name": text(name.replace("_", " ")), "transform2d": place(at, z), "sprite": picture(name, flip, size)})


def leaves():
    for i in range(12):
        name = ("leaf_gold", "leaf_red")[i % 2]
        x, y = (i * 7.3) % 24, 3.5 + (i * 3.7) % 8.5
        yield entity({"name": '"leaf"', "transform2d": place((x, y), -0.02, turn=i * 1.1), "sprite": picture(name, size=0.7 + (i % 3) * 0.2),
                      "scripts": script("leaf", begin=i / 12, speed=0.9 + (i % 4) * 0.25)})


def scene():
    parts = [("The camera, the ground, the hero", basics), ("What can be used", playthings), ("The river and the mill", river),
             ("What stands around", surroundings), ("Leaves on the wind", leaves)]
    body = "".join(f"        // {title}.\n" + "".join(part()) for title, part in parts)
    return f"(\n    instances: [\n{body}    ],\n)\n"


def templates():
    """The things the scripts and the scene make more of."""
    own = lambda name, fields: f"(\n    name: {text(name)},\n" + "".join(f"    {k}: {v},\n" for k, v in fields.items()) + ")\n"
    return {
        "ball": own("ball", {
            "transform2d": place((0, 0), -0.25), "sprite": picture("ball"),
            "rigid_body2d": "Some((mass: 0.4, angular_damping: 0.3))",
            "collider2d": "Some((shape: Circle(radius: 0.25), restitution: 0.6))"}),
        "coin": own("coin", {
            "transform2d": place((0, 0), -0.6), "sprite": sprite("pictures/coin.png", (1.0, 1.0)),
            "sprite_animator": 'Some((sheet: "coin.soxspritesheet", clip: "turn"))',
            "collider2d": "Some((shape: Circle(radius: 0.35), sensor: true))", "scripts": script("coin")}),
        "crate": own("crate", {
            "transform2d": place((0, 0), -0.3), "sprite": picture("crate"),
            "rigid_body2d": "Some((mass: 1.0))",
            "collider2d": "Some((shape: Box(half_extents: (0.5, 0.5)), friction: 0.6))"}),
    }
