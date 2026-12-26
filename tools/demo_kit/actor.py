"""People that move: a `people.Person` with clothes on a skeleton."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import surfaces
from .creature import Rig
from .people import Person
from .scene import material

# Bones, the MakeHuman ones they stand for (what hangs on those comes along),
# the bone above, and the ones they begin and end with.
SPINE = {"pelvis": (["root", "spine05"], None, "spine05", "spine05"), "spine_01": (["spine04", "spine03"], "pelvis", "spine04", "spine03"),
         "spine_02": (["spine02", "spine01"], "spine_01", "spine02", "spine01"), "neck": (["neck01"], "spine_02", "neck01", "neck03"),
         "head": (["head"], "neck", "head", "head")}
LIMBS = {"clavicle": (["clavicle"], "spine_02", "clavicle", "shoulder01"), "upperarm": (["upperarm01"], "clavicle", "upperarm01", "upperarm02"),
         "lowerarm": (["lowerarm01"], "upperarm", "lowerarm01", "lowerarm02"), "hand": (["wrist"], "lowerarm", "wrist", "finger3-1"),
         "thigh": (["upperleg01"], "pelvis", "upperleg01", "upperleg02"), "calf": (["lowerleg01"], "thigh", "lowerleg01", "lowerleg02"),
         "foot": (["foot"], "calf", "foot", "foot"), "ball": ([f"toe{i}-1" for i in range(1, 6)], "foot", "toe2-1", "toe2-3")}


def actor(name, assets, shape, clothes, whose="", grip=1.0, turns=None, gloves=None, fine=True):
    """`clothes`: {material: piece of `proxies/`}. The rest pose has the arms
    down; `grip` says how far the fingers are closed. `whose` goes before the
    names of the materials, `gloves` is the material the hands are drawn in.
    Without `fine` there are a quarter of the triangles, for a crowd."""
    someone = Person(assets, shape)
    curl = {f"finger{f}-{k}.{s}": (way * bend * grip, "z") for f in range(2, 6) for k, bend in ((1, 14), (2, 22), (3, 16)) for s, way in (("L", -1), ("R", 1))}
    someone.pose({"upperarm01.L": (-41, "z"), "upperarm01.R": (41, "z"), "lowerarm01.L": (-14, "x"), "lowerarm01.R": (-14, "x"), **curl, **(turns or {})})

    rig, groups = Rig(name), {"root": []}
    rig.bone("root", None, [0, 0, 0], [0, 0.1, 0])

    def bone(name, bones, parent, first, last):
        groups[name] = bones
        head, tail = someone.bone_ends(first)[0], someone.bone_ends(last)[1]
        rig.bone(name, parent or "root", head, tail)

    for name, row in SPINE.items():
        bone(name, *row)
    for n, side in (("l", ".L"), ("r", ".R")):
        for name, (bones, parent, first, last) in LIMBS.items():
            bone(f"{name}_{n}", [b + side for b in bones], f"{parent}_{n}" if parent in LIMBS else parent, first + side, last + side)
    carried = someone.carried_by(groups)

    hidden = []
    for name, piece in clothes.items():
        surface, covers, follows = someone.wear(piece, carried)
        hidden += covers
        if name == "eyes":
            surface = surface.where(lambda uv: (uv[..., 0] < 0.87) | (uv[..., 1] > 0.13))
        if fine and name not in ("eyes", "brows", "lashes", "hair"):
            surface, follows = surface.finer_with(follows)
        attach(rig, whose + name, surface, follows)
    skin, follows = someone.body(hidden), carried
    if fine:
        skin, follows = skin.finer_with(follows)
    if gloves:
        hands = follows[:, [rig.index["hand_l"], rig.index["hand_r"]]].sum(1)[skin.faces].mean(1) > 0.35
        attach(rig, gloves, skin.only(hands), follows, 0.0035)
        skin = skin.only(~hands)
    attach(rig, whose + "skin", skin, follows)
    return rig


def attach(rig, name, surface, follows, push=0.0):
    (points, normals, uvs, faces), behind = surface.corners(name, {}, push)
    rig.add(name, points, normals, uvs, faces, follows[behind])


def picture(name):
    return f'Some("textures/{name}")'


def photo(assets, name, to, size=1024, cover=None):
    image = Image.open(Path(assets) / "textures" / name).convert("RGB").resize((size, size), Image.LANCZOS)
    if cover:
        (x, y, r), (from_x, from_y) = cover
        box = lambda x, y: tuple(int(c * size) for c in (x - r, y - r, x + r, y + r))
        patch = image.crop(box(from_x, from_y))
        soft = Image.new("L", patch.size, 0)
        ImageDraw.Draw(soft).ellipse((size // 200, size // 200, patch.width - size // 200, patch.height - size // 200), fill=255)
        image.paste(patch, box(x, y)[:2], soft.filter(ImageFilter.GaussianBlur(size / 400)))
    image.save(to, quality=88, subsampling=0)


def looks(contents, assets, whose="", skin="skin_young_caucasian_male.jpg", tint=(0.92, 0.80, 0.74), hair="hair_short02.png", eyes="eyes_brown.png", brows="eyebrows_eyebrow006.png",
          dye=(0.62, 0.45, 0.33)):
    """Materials and pictures of skin, hair and eyes."""
    contents, assets = Path(contents), Path(assets)
    out = contents / "textures"
    out.mkdir(exist_ok=True)
    photo(assets, skin, out / f"{whose}skin.jpg", 2048)
    photo(assets, eyes, out / f"{whose}eyes.jpg", 512)
    surfaces.skin_grain(out / "skin_normal.jpg", 1024)
    for name, file in (("hair", hair), ("brows", brows), ("lashes", "eyelashes_eyelashes01.png")):
        Image.open(assets / "textures" / file).convert("RGBA").resize((512, 512), Image.LANCZOS).save(out / f"{whose}{name}.png")
    make = lambda name, color=(1, 1, 1), rough=0.8, **more: material(contents / "materials", whose + name, color, rough=rough, **more)
    make("skin", tint, 0.55, base_color_texture=picture(f"{whose}skin.jpg"), normal_texture=picture("skin_normal.jpg"))
    make("eyes", (1, 1, 1), 0.12, base_color_texture=picture(f"{whose}eyes.jpg"))
    cut = {"blend_mode": "Mask", "alpha_cutoff": "0.4", "double_sided": "true"}
    make("hair", dye, 0.55, base_color_texture=picture(f"{whose}hair.png"), **cut)
    soft = {"blend_mode": "Blend", "double_sided": "true"}
    make("brows", (0.30, 0.20, 0.14, 0.85), 0.8, base_color_texture=picture(f"{whose}brows.png"), **soft)
    make("lashes", (0.2, 0.15, 0.12), 0.8, base_color_texture=picture(f"{whose}lashes.png"), **soft)


def cloth(contents, assets, name, photograph, color=(1, 1, 1), rough=0.9, size=1024, cover=None):
    """The material of a piece of clothing, with its folds if there is a picture
    of them. `cover`, `((x, y, radius), (x, y))` in shares of the picture, lays
    plain cloth from the second place over a print at the first."""
    contents, assets = Path(contents), Path(assets)
    photo(assets, photograph, contents / "textures" / f"{name}.jpg", size, cover)
    more = {"base_color_texture": picture(f"{name}.jpg")}
    folds = photograph.replace("_dye", "").replace(".jpg", "_normal.jpg")
    if (assets / "textures" / folds).exists():
        photo(assets, folds, contents / "textures" / f"{name}_normal.jpg", size)
        more["normal_texture"] = picture(f"{name}_normal.jpg")
    material(contents / "materials", name, color, rough=rough, **more)


def dyed(contents, assets, name, photograph, colors, size=1024, cover=None):
    """`cloth` in several colors: `colors` are pairs of a test on places of the
    picture, x and y in shares of it, and a color as seen on screen; the last
    that fits counts. The `photograph` is a grey one."""
    cloth(contents, assets, name, photograph, size=size, cover=cover)
    file = Path(contents) / "textures" / f"{name}.jpg"
    grey = np.asarray(Image.open(file).convert("L"), float) / 255
    y, x = np.mgrid[0:size, 0:size] / size
    paint = np.zeros((size, size, 3))
    for where, color in colors:
        paint[where(x, y)] = color
    folds = np.clip(grey / np.median(grey), 0, 1.25) ** 2
    worn = 1 + 0.05 * surfaces.noise(size, 5, 180, 0.3) + 0.06 * surfaces.noise(size, 6, 6, 1.4)
    Image.fromarray(np.uint8(np.clip(paint * (folds * worn)[..., None], 0, 1) * 255)).save(file, quality=90, subsampling=0)
