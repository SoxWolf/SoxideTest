#!/usr/bin/env python3
"""Writes the flat of the materials demo: meshes, textures and scene.

    python3 tools/make_loft.py <folder>            # everything
    python3 tools/make_loft.py --scene             # only materials and scene

`<folder>` holds what was photographed or modelled by others, all of it public
domain; `CREDITS.md` says what it is and how to get it. Needs numpy and Pillow.
Run it again after changing a number here or in `../../tools/demo_kit`; what
was changed in the scene with the editor is then written over. The materials
of the three stands are written by hand: `contents/materials/new` and `plain`.
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import glassware, guitar, interior, surfaces  # noqa: E402
from demo_kit.people import Person  # noqa: E402
from demo_kit.scene import Scene, looking, material, number, place, spin  # noqa: E402
from demo_kit.shapes import Mesh, materials_of, turn  # noqa: E402

CONTENTS = HERE.parent / "contents"
LOW, HIGH, TALL = (-5.0, -3.5), (5.0, 3.5), 3.4
WINDOWS = [(0.55, 0.62, 1.7, 2.3), (2.65, 0.62, 1.7, 2.3), (4.75, 0.62, 1.7, 2.3)]
STANDS = {"guitar": (2.75, 0.0, -2.85), "portrait": (0.1, 0.0, 0.3), "glass": (-3.25, 0.0, 0.75)}
TABLE = 0.746
# Glass is drawn farthest first, going by where each thing's origin is. What is
# inside a glass has its origin lower, so it comes first seen from above.
INSIDE = {"wine": 0.02, "whisky": 0.02, "ice": 0.04}


def shell_materials():
    make = lambda name, *a, **k: material(CONTENTS / "materials", name, *a, **k)
    make("white brick", surface="white_brick")
    make("red brick", (0.80, 0.70, 0.66), "red_brick")
    make("parquet", (0.95, 0.88, 0.80), "parquet")
    make("plaster", (1.0, 0.97, 0.92), "plaster")
    make("render", (0.55, 0.52, 0.48), rough=0.95)
    make("beam wood", (0.42, 0.33, 0.26), "walnut")
    make("sill", (0.55, 0.42, 0.32), "walnut")
    make("skirting", (0.78, 0.76, 0.72), rough=0.45)
    make("steel", (0.022, 0.023, 0.025), rough=0.42, metal=0.3)
    make("rug", (0.62, 0.60, 0.58), "carpet", rough=1.0)
    make("lawn", (0.085, 0.13, 0.035), rough=1.0)
    # Guitar, its stand and the amplifier.
    make("guard", (0.86, 0.84, 0.78), rough=0.28)
    make("maple", (0.62, 0.36, 0.15), rough=0.32)
    make("board", (0.10, 0.045, 0.025), rough=0.42)
    make("pearl", (0.82, 0.80, 0.74), rough=0.3)
    make("chrome", (0.86, 0.87, 0.88), rough=0.12, metal=1.0)
    make("string", (0.75, 0.73, 0.70), rough=0.25, metal=1.0)
    make("iron", (0.02, 0.02, 0.022), rough=0.45, metal=0.4)
    make("rubber", (0.018, 0.018, 0.018), rough=0.8)
    make("leather", (0.10, 0.095, 0.09), "leather")
    make("grille", (0.30, 0.27, 0.22), "carpet")
    make("glow red", (0.6, 0.03, 0.02), rough=0.2, emissive="(5.0, 0.35, 0.15)")
    # On the table.
    make("cork", (0.55, 0.36, 0.20), rough=0.9)
    make("label", rough=0.8, base_color_texture='Some("textures/label.jpg")')
    make("brass", (0.80, 0.56, 0.25), rough=0.24, metal=1.0)
    make("ice", (0.94, 0.97, 1.0, 0.35), rough=0.15, blend_mode="Blend")
    make("lemon", (0.86, 0.56, 0.04), rough=0.42)
    make("wax", (0.88, 0.80, 0.66), rough=0.5, emissive="(0.30, 0.13, 0.04)")
    make("flame", (1.0, 0.7, 0.3), rough=1.0, emissive="(26.0, 12.0, 3.4)")
    # What the two portraits share.
    brow = {"blend_mode": "Blend", "double_sided": "true"}
    make("brows", (0.30, 0.20, 0.14, 0.8), rough=0.7, base_color_texture='Some("textures/brows.png")', **brow)
    make("lashes", (0.25, 0.18, 0.14), rough=0.7, base_color_texture='Some("textures/lashes.png")', **brow)
    make("dress", (0.045, 0.10, 0.085), rough=0.62)


def textures(found):
    out = CONTENTS / "textures"
    out.mkdir(parents=True, exist_ok=True)
    scans = {"white_brick": "wall.brick-white", "red_brick": "wall.brick-red", "parquet": "floor.oak-herringbone",
             "plaster": "wall.plaster-white", "walnut": "wall.walnut", "leather": "fabric.leather", "carpet": "floor.carpet-wool"}
    for name, scan in scans.items():
        surfaces.scanned(out, name, *(found / "scans" / f"{scan}.{k}.png" for k in ("color", "normal", "orm")), size=512)
    people = found / "people" / "textures"
    Image.open(people / "skin_young_caucasian_female.jpg").save(out / "skin.jpg", quality=88, subsampling=0)
    surfaces.skin_grain(out / "skin_normal.jpg")
    Image.open(people / "eyes_brownlight.png").convert("RGB").resize((512, 512), Image.LANCZOS).save(out / "eyes.jpg", quality=90)
    hair_strands(people / "hair_long01.png", out / "hair.png")
    Image.open(people / "eyebrows_eyebrow001.png").convert("RGBA").save(out / "brows.png")
    Image.open(people / "eyelashes_eyelashes01.png").convert("RGBA").save(out / "lashes.png")
    surfaces.paper_label(out / "label.jpg", "Soxide", ["Rosso della Valle", "2026"])


def hair_strands(photo, path):
    """The photograph has light painted on it, pale near the roots: evened out
    from root to tip, so that only the engine's lamps shine."""
    picture = Image.open(photo).convert("RGBA").resize((1024, 1024), Image.LANCZOS)
    pixels = np.asarray(picture).astype(np.float32)
    seen = pixels[..., 3:] > 128
    light = (pixels[..., :3].mean(-1) * seen[..., 0]).sum(1) / np.maximum(seen.sum((1, 2)), 1)
    light = np.convolve(np.pad(light, 20, "edge"), np.ones(41) / 41, "valid")
    pixels[..., :3] = np.clip(pixels[..., :3] * np.clip(66 / np.maximum(light, 1), 0.4, 2.2)[:, None, None], 0, 255)
    Image.fromarray(pixels.astype(np.uint8)).save(path)


def person(found):
    """A woman in a green dress, arms down, as one mesh per kind of surface."""
    someone = Person(found / "people", {
        "macrodetails/caucasian-female-young": 1.0, "macrodetails/universal-female-young-averagemuscle-averageweight": 1.0,
        "macrodetails/height/female-young-averagemuscle-averageweight-maxheight": 0.15,
        "macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions": 0.8,
        "expression/units/caucasian/mouth-corner-puller": 0.55,
        "expression/units/caucasian/eyebrows-left-inner-up": 0.45, "expression/units/caucasian/eyebrows-right-inner-up": 0.45})
    someone.pose({"upperarm01.L": (-40, "z"), "upperarm01.R": (40, "z"), "lowerarm01.L": (-9, "x"), "lowerarm01.R": (-6, "x"),
                  "neck02": (4, "y"), "head": [(6, "y"), (-2, "x")]})
    parts, hidden = {}, []
    for name, piece in (("dress", "outfit_toigo_halter_dress_midi"), ("hair", "hair_long01"), ("eyes", "eyes_high-poly"),
                        ("brows", "eyebrows_eyebrow001"), ("lashes", "eyelashes_eyelashes01")):
        surface, covers = someone.wear(piece)
        hidden += covers
        parts[name] = surface.finer() if name in ("dress", "hair") else surface
    # The outer shell of the eye is see-through; the varnish of ours does that.
    parts["eyes"] = parts["eyes"].where(lambda uv: (uv[..., 0] < 0.87) | (uv[..., 1] > 0.13))
    parts["skin"] = someone.body(hidden).finer()
    out = {}
    for name, surface in parts.items():
        out[name] = Mesh()
        surface.into(out[name], name)
    return out


FURNITURE = {"plant": "plant.floor-tall", "plant in a basket": "plant.floor-02", "small plant": "plant.table",
             "cabinet": "cabinet.wood-modern", "books": "decor.books", "vase": "decor.vase-tall", "bowl vase": "decor.vase-ceramic",
             "landscape": "art.frame-landscape", "picture": "art.frame-portrait", "lamp": "light.pendant-industrial", "armchair": "chair.lounge-midcentury",
             "sofa": "sofa.two-seat", "coffee table": "table.coffee-round", "round table": "table.cafe-round", "shelves": "shelf.steel-modern",
             "chair": "chair.dining"}


def meshes(found):
    out = CONTENTS / "meshes"
    out.mkdir(parents=True, exist_ok=True)
    made = {"room": interior.room(LOW, HIGH, TALL, WINDOWS), "window": interior.steel_window(*WINDOWS[0][2:])}
    lying = guitar.guitar({"maple": 0.5})
    made["guitar"] = Mesh()
    made["guitar"].put(lying, (0, 0.356, -0.009), turn(-11, "x"))
    made["guitar stand"] = guitar.stand()
    made["amplifier"] = guitar.amplifier({"leather": 0.35, "grille": 0.12})
    for name, mesh in person(found).items():
        made[name] = mesh
    made["wine glass"], made["wine"] = glassware.wine_glass()
    made["bottle"], made["cork and label"] = glassware.bottle()
    made["tumbler"], made["whisky"], made["ice"] = glassware.tumbler()
    made["ball"], made["ball foot"] = glassware.ball()
    made["diamond"] = glassware.brilliant()
    made["candle holder"], made["candle"] = glassware.candle_holder()
    for name, sunk in INSIDE.items():
        lifted, made[name] = made[name], Mesh()
        made[name].put(lifted, (0, sunk, 0))
    made["lemons"] = glassware.lemons()
    rug = interior.mesh(9)
    rug.box("rug", (0, 0.006, 0), (2.9, 0.012, 2.0), bevel=0.004)
    made["rug"] = rug
    for name, mesh in made.items():
        mesh.write(out / f"{name}.glb")
    for name, model in FURNITURE.items():
        shutil.copy(found / "furniture" / f"{model}.glb", out / f"{name}.glb")


def scene():
    s = Scene()

    def thing(where, name, at=(0, 0, 0), yaw=0, kind=None, called=None, own=()):
        """`own`: its materials that come in a new and a plain `kind`."""
        path = f"meshes/{name}.glb"
        names = [] if name in FURNITURE else materials_of(CONTENTS / path)
        where.mesh(called or name, path, [f"{kind}/{m}" if m in own else m for m in names], at, yaw)

    eye, aim = (1.9, 1.05, -0.9), (2.8, 0.72, -2.85)
    s.add("camera", place(eye, looking(eye, aim)),
          "camera3d: Some((active: true, fov_y_radians: 0.75, z_near: 0.02, z_far: 500.0, clear_color: (0.5, 0.6, 0.7, 1.0)))")
    s.add("sun", "directional_light: Some((direction: (0.8, -0.5, -0.3), color: (1.0, 0.95, 0.88), intensity: 3.0, cast_shadows: true))")
    s.add("sky", place(), "dynamic_sky: Some((time_of_day: 9.2, day_length_minutes: 0.0, latitude_deg: 46.0, north_deg: 128.0, "
          "clouds: (coverage: 0.3)))")

    # --- The flat ---
    thing(s, "room")
    for i, (start, sill, wide, tall) in enumerate(WINDOWS):
        z = HIGH[1] - start
        thing(s, "window", (LOW[0] - 0.24, sill, z), 90, called=f"window {i + 1}")
        s.add(f"daylight {i + 1}", place((LOW[0] + 0.02, sill + tall / 2, z - wide / 2), spin(-90)),
              f"rect_light: Some((color: (0.86, 0.93, 1.0), intensity: 4.0, range: 11.0, width: {number(wide - 0.1)}, height: {number(tall - 0.1)}, cast_shadows: true))")
    s.add("lawn", place((-30, -0.6, 0), scale=(50, 0.2, 90)), 'mesh3d: Some((materials: [Some("materials/lawn.soxmaterial")]))')
    for i, (x, z, size) in enumerate([(-12.5, 4.5, 1.0), (-14.5, -4.0, 1.2), (-19.0, 0.5, 1.4), (-21.0, 9.0, 1.5), (-21.5, -9.5, 1.5), (-27, 4, 1.8), (-28, -4, 1.7)]):
        s.add(f"tree {i + 1}", place((x, -0.5, z), spin(i * 67), (size,) * 3), 'mesh3d: Some((mesh_path: Some("meshes/tree.glb")))')

    # --- Furniture ---
    thing(s, "cabinet", (-1.55, 0, -3.17))
    thing(s, "landscape", (-1.55, 1.42, -3.47), 180)
    thing(s, "books", (-2.15, 0.80, -3.2), 0)
    thing(s, "vase", (-0.85, 0.80, -3.2))
    thing(s, "bowl vase", (-1.10, 0.80, -3.12), 40)
    thing(s, "small plant", (-1.72, 0.80, -3.2))
    thing(s, "plant", (-4.25, 0, -2.75), 30)
    thing(s, "plant in a basket", (4.35, 0, -2.9), 100)
    thing(s, "armchair", (1.15, 0, -2.45), 208)
    thing(s, "shelves", (4.68, 0, 0.6), -90)
    for i, (name, along, up) in enumerate([("books", -0.62, 1.32), ("small plant", -0.18, 1.32), ("vase", 0.35, 1.75), ("books", 0.92, 1.32),
                                           ("bowl vase", 0.45, 1.32), ("books", 0.30, 0.665), ("small plant", 1.0, 1.75), ("vase", 1.05, 0.665)]):
        thing(s, name, (4.68, up, 0.6 + along), 270 if name == "books" else 40 * i, called=f"{name} on the shelves {i + 1}")
    thing(s, "rug", (1.7, 0, 1.6))
    thing(s, "sofa", (1.7, 0, 2.85))
    thing(s, "coffee table", (1.7, 0.012, 1.55))
    thing(s, "picture", (4.96, 1.35, -1.6), 90)
    for i, x in enumerate((-3.25, 1.7)):
        thing(s, "lamp", (x, TALL - 1.36, (0.75, 1.55)[i]), called=f"lamp {i + 1}")
    thing(s, "round table", STANDS["glass"])
    thing(s, "chair", (-3.55, 0, 1.6), 15)

    # --- 1: paint ---
    at = np.array(STANDS["guitar"])
    thing(s, "guitar stand", at)
    thing(s, "amplifier", at + [0.78, 0.02, 0.0], -10)

    bulb = at + [-0.5, 2.95, 1.9]
    s.add("spot on the guitar", place(bulb, looking(bulb, at + [0.15, 0.55, 0])),
          "spot_light: Some((color: (1.0, 0.80, 0.58), intensity: 22.0, range: 7.0, inner_angle_deg: 14.0, outer_angle_deg: 30.0, "
          "cast_shadows: true, source_radius: 0.04))")

    # --- 2: skin and hair; the script turns this lamp round the head ---
    s.lamp("lamp", (0.5, 1.63, -0.2), (1.0, 0.80, 0.58), 3.0, 5.0, True)

    # --- 3: glass ---
    middle = np.array(STANDS["glass"]) + [0, TABLE, 0]
    # Seen from the script's camera: how far to the right, how much closer.
    right, closer = np.array([0.47, 0, -0.88]), np.array([0.88, 0, 0.47])
    spots = {"bottle": (-0.25, -0.13, 62), "wine glass": (-0.12, 0.03, 0), "candle holder": (0.0, -0.18, 0), "ball": (0.10, 0.0, 0),
             "tumbler": (0.23, -0.06, 0), "diamond": (0.0, 0.13, 40)}
    fits = {"wine glass": ["wine"], "bottle": ["cork and label"], "tumbler": ["whisky", "ice"], "ball": ["ball foot"], "candle holder": ["candle"]}
    new = ("thin glass", "wine", "bottle glass", "solid glass", "whisky", "crystal", "diamond", "frosted glass")
    s.lamp("candle light", middle - 0.18 * closer + [0, 0.062, 0], (1.0, 0.58, 0.24), 0.4, 2.0)
    thing(s, "lemons", middle - 0.25 * right + 0.10 * closer)

    for kind in ("new", "plain"):
        thing(s.group(f"guitar {kind}", at), "guitar", kind=kind, own=("body",))
        woman = s.group(f"portrait {kind}", STANDS["portrait"], -28)
        for name in ("skin", "eyes", "hair", "brows", "lashes", "dress"):
            thing(woman, name, kind=kind, own=("skin", "eyes", "hair"))
        table = s.group(f"glass {kind}", middle)
        for name, (r, t, yaw) in spots.items():
            for piece in [*fits.get(name, []), name]:
                thing(table, piece, r * right + t * closer - [0, INSIDE.get(piece, 0), 0], yaw, kind, own=new)
    s.write(CONTENTS / "scenes" / "loft.soxscene")
    print(len(s.things), "things in the scene")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    shell_materials()
    if sys.argv[1] != "--scene":
        textures(Path(sys.argv[1]))
        meshes(Path(sys.argv[1]))
    scene()
