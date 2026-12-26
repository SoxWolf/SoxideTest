"""The materials the outdoor demos share, and the pictures they need.

`write(contents, names)` puts only those into a demo that it uses.
"""
import re
import shutil
from functools import partial
from pathlib import Path

from . import surfaces
from .scene import material

# Photographs, public domain; `weather-demo/CREDITS.md` says whose.
PHOTOGRAPHS = Path(__file__).resolve().parent.parent.parent / "weather-demo" / "contents" / "textures"

DRAWN = {"cobbles": surfaces.cobbles, "masonry": surfaces.masonry, "clay": surfaces.fired_clay, "iron": surfaces.forged_iron,
         "earth": surfaces.earth, "stone": surfaces.hewn_stone, "hills": surfaces.wooded_hills, "sand": surfaces.sand,
         "meadow": surfaces.meadow, "hay": surfaces.hay, "asphalt": surfaces.asphalt, "canvas": surfaces.woven,
         "sheet": surfaces.galvanized, "belt": surfaces.conveyor_belt}
# Old paint: its color, a number for its pattern, how much of it is rust.
RUSTED = {"rust red": ((0.50, 0.10, 0.075), 101, 0.34), "rust blue": ((0.16, 0.30, 0.42), 102, 0.36), "rust cream": ((0.72, 0.66, 0.50), 103, 0.32),
          "rust green": ((0.20, 0.36, 0.28), 104, 0.30), "crane paint": ((0.80, 0.52, 0.09), 105, 0.20),
          "car red": ((0.46, 0.07, 0.06), 106, 0.08), "car blue": ((0.13, 0.27, 0.42), 107, 0.09), "car cream": ((0.74, 0.69, 0.56), 108, 0.06)}
DRAWN.update({name: partial(surfaces.rusted_paint, name=name, color=color, seed=seed, rust=rust) for name, (color, seed, rust) in RUSTED.items()})
GLOW = {"emissive": "(2.6, 1.9, 1.2)", "emissive_texture": 'Some("textures/room_color.jpg")'}
JELLY = {"shading": "Skin(scatter_radius: 0.12)"}
BOTH_SIDES = {"double_sided": "true"}

MATERIALS = {
    # Ground and stone
    "cobbles": dict(surface="cobbles"), "earth": dict(surface="earth"), "hills": dict(surface="hills"),
    "sand": dict(surface="sand"), "meadow": dict(surface="meadow"), "masonry": dict(surface="masonry"),
    "stone": dict(surface="stone"), "dark stone": dict(color=(0.42, 0.41, 0.42), surface="stone"),
    # Houses
    "clay": dict(surface="clay"), "shingles": dict(color=(0.10, 0.095, 0.10), surface="planks"),
    "plaster cream": dict(color=(1.0, 0.80, 0.52), surface="plaster"), "plaster rose": dict(color=(1.0, 0.56, 0.40), surface="plaster"),
    "plaster ochre": dict(color=(1.0, 0.62, 0.26), surface="plaster"), "plaster white": dict(color=(1.0, 0.92, 0.78), surface="plaster"),
    "shutter green": dict(color=(0.16, 0.30, 0.20), surface="beam"), "shutter blue": dict(color=(0.15, 0.25, 0.36), surface="beam"),
    "shutter red": dict(color=(0.42, 0.10, 0.07), surface="beam"),
    "window lit": dict(color=(0.02, 0.02, 0.02), rough=0.08, **GLOW), "window dark": dict(color=(0.02, 0.025, 0.03), rough=0.06),
    "clock": dict(color=(0.70, 0.62, 0.46), rough=0.6, emissive="(0.07, 0.05, 0.028)"),
    # Wood, iron, cloth
    "timber": dict(color=(0.24, 0.17, 0.125), surface="beam"), "planks": dict(color=(0.80, 0.66, 0.54), surface="planks"),
    "frame": dict(color=(0.62, 0.55, 0.45), surface="beam"), "bark": dict(color=(0.45, 0.33, 0.24), surface="beam"),
    "cut wood": dict(color=(0.62, 0.42, 0.24), rough=0.85), "hull paint": dict(color=(0.10, 0.26, 0.34), surface="beam", rough=0.75),
    "iron": dict(surface="iron"), "rope": dict(color=(0.70, 0.56, 0.36), surface="canvas"),
    "canvas": dict(surface="canvas", **BOTH_SIDES), "blanket": dict(color=(0.42, 0.07, 0.05), surface="canvas"),
    "flag": dict(color=(0.55, 0.04, 0.05), rough=0.85, **BOTH_SIDES),
    "grey boards": dict(color=(0.60, 0.58, 0.55), surface="planks"),
    # Small things
    "glow": dict(color=(1.0, 0.8, 0.5), rough=0.5, emissive="(14.0, 7.6, 3.0)"),
    "petals": dict(color=(0.72, 0.05, 0.06), rough=0.7, **BOTH_SIDES), "leaves": dict(color=(0.09, 0.17, 0.05), rough=0.7, **BOTH_SIDES),
    "apples red": dict(color=(0.55, 0.05, 0.035), rough=0.32), "apples green": dict(color=(0.36, 0.46, 0.07), rough=0.35),
    "straw": dict(color=(0.62, 0.43, 0.15), rough=0.9, **BOTH_SIDES), "straw floor": dict(color=(0.70, 0.52, 0.30), surface="sand"),
    "floor tiles": dict(color=(0.62, 0.30, 0.19), surface="stone", rough=0.85),
    "brass": dict(color=(0.78, 0.53, 0.20), rough=0.28, metal=1.0), "copper": dict(color=(0.80, 0.36, 0.20), rough=0.30, metal=1.0),
    "glazed white": dict(color=(0.74, 0.71, 0.64), rough=0.2), "glazed blue": dict(color=(0.03, 0.11, 0.26), rough=0.18),
    "machine green": dict(color=(0.05, 0.13, 0.09), rough=0.42), "machine grey": dict(color=(0.22, 0.23, 0.24), rough=0.45, metal=0.6),
    "varnish": dict(color=(0.50, 0.28, 0.15), surface="beam", rough=0.35), "candle": dict(color=(0.80, 0.70, 0.50), rough=0.6, emissive="(0.25, 0.14, 0.05)"),
    "dial": dict(color=(0.3, 0.2, 0.1), rough=0.3, emissive="(1.6, 0.9, 0.35)"), "daylight": dict(color=(0.1, 0.1, 0.1), rough=0.3, emissive="(2.2, 2.7, 3.4)"),
    "hay": dict(surface="hay"), "asphalt": dict(surface="asphalt"),
    "road paint": dict(color=(0.72, 0.71, 0.67), rough=0.7), "kerb red": dict(color=(0.50, 0.045, 0.035), rough=0.65),
    "wet concrete": dict(color=(0.075, 0.115, 0.14), rough=0.05), "floor concrete": dict(color=(0.55, 0.54, 0.52), surface="stone"),
    "cone": dict(color=(0.75, 0.10, 0.01), rough=0.55), "tyre white": dict(color=(0.62, 0.61, 0.58), rough=0.8),
    # Four sides of a match, and a castle
    "cloth red": dict(color=(0.50, 0.035, 0.03), surface="canvas", **BOTH_SIDES), "cloth blue": dict(color=(0.03, 0.10, 0.42), surface="canvas", **BOTH_SIDES),
    "cloth green": dict(color=(0.03, 0.26, 0.08), surface="canvas", **BOTH_SIDES), "cloth yellow": dict(color=(0.80, 0.42, 0.03), surface="canvas", **BOTH_SIDES),
    "gold cloth": dict(color=(0.85, 0.60, 0.22), surface="canvas", **BOTH_SIDES),
    "stone red": dict(color=(0.62, 0.22, 0.17), surface="stone"), "stone blue": dict(color=(0.22, 0.32, 0.55), surface="stone"),
    "stone green": dict(color=(0.24, 0.42, 0.24), surface="stone"), "stone yellow": dict(color=(0.80, 0.56, 0.24), surface="stone"),
    "gold": dict(color=(0.95, 0.62, 0.18), rough=0.22, metal=1.0, emissive="(0.16, 0.085, 0.015)"),
    "ball light": dict(color=(0.62, 0.42, 0.25), rough=0.5), "ball dark": dict(color=(0.34, 0.12, 0.06), rough=0.5),
    # A market: `awning` takes the color of a stall
    "sign wood": dict(color=(0.13, 0.055, 0.03), surface="beam", rough=0.7), "wicker": dict(color=(0.42, 0.25, 0.11), rough=0.75),
    "grain": dict(color=(0.60, 0.40, 0.17), rough=0.95), "crust": dict(color=(0.42, 0.17, 0.045), rough=0.6), "crumb": dict(color=(0.76, 0.52, 0.25), rough=0.85),
    "cheese": dict(color=(0.90, 0.60, 0.17), rough=0.45), "cheese rind": dict(color=(0.78, 0.38, 0.06), rough=0.4), "cheese hole": dict(color=(0.52, 0.28, 0.05), rough=0.6),
    "honey": dict(color=(0.46, 0.13, 0.004), rough=0.08, emissive="(0.07, 0.018, 0.0)"), "label paper": dict(color=(0.80, 0.72, 0.54), rough=0.8, **BOTH_SIDES),
    "cork": dict(color=(0.46, 0.28, 0.14), rough=0.9), "steel": dict(color=(0.66, 0.68, 0.71), rough=0.22, metal=1.0),
    "potion purple": dict(color=(0.22, 0.02, 0.34), rough=0.06, emissive="(0.13, 0.01, 0.24)"), "potion green": dict(color=(0.03, 0.30, 0.09), rough=0.06, emissive="(0.01, 0.17, 0.04)"),
    "potion blue": dict(color=(0.02, 0.13, 0.42), rough=0.06, emissive="(0.01, 0.07, 0.26)"),
    "boot leather": dict(color=(0.13, 0.055, 0.025), rough=0.42), "boot cuff": dict(color=(0.30, 0.15, 0.07), rough=0.6),
    "cloak": dict(color=(0.035, 0.13, 0.075), surface="canvas", **BOTH_SIDES), "pumpkin": dict(color=(0.75, 0.24, 0.02), rough=0.45), "cabbage": dict(color=(0.24, 0.42, 0.11), rough=0.55, **BOTH_SIDES),
    "petals yellow": dict(color=(0.90, 0.58, 0.04), rough=0.7, **BOTH_SIDES), "petals white": dict(color=(0.85, 0.82, 0.78), rough=0.7, **BOTH_SIDES),
    # Birds and fish
    "gull white": dict(color=(0.80, 0.80, 0.78), rough=0.75), "gull grey": dict(color=(0.30, 0.33, 0.37), rough=0.75), "gull black": dict(color=(0.03, 0.03, 0.035), rough=0.7),
    "beak yellow": dict(color=(0.80, 0.42, 0.04), rough=0.4), "bird eye": dict(color=(0.01, 0.008, 0.006), rough=0.08),
    "eagle brown": dict(color=(0.11, 0.065, 0.035), rough=0.8), "eagle dark": dict(color=(0.035, 0.024, 0.017), rough=0.8), "eagle gold": dict(color=(0.36, 0.20, 0.08), rough=0.8),
    "koi white": dict(color=(0.82, 0.76, 0.68), rough=0.25), "koi orange": dict(color=(0.85, 0.20, 0.02), rough=0.25), "koi black": dict(color=(0.03, 0.03, 0.035), rough=0.25),
    "koi gold": dict(color=(0.80, 0.48, 0.06), rough=0.25), "koi fin": dict(color=(0.85, 0.55, 0.40), rough=0.35, **BOTH_SIDES),
    # Geckos and butterflies
    "gecko green": dict(color=(0.13, 0.42, 0.045), rough=0.45), "gecko red": dict(color=(0.62, 0.045, 0.02), rough=0.45), "gecko pale": dict(color=(0.62, 0.62, 0.40), rough=0.6),
    "gecko slate": dict(color=(0.075, 0.115, 0.16), rough=0.5), "gecko orange": dict(color=(0.80, 0.22, 0.03), rough=0.5),
    "gecko sand": dict(color=(0.72, 0.42, 0.10), rough=0.5), "gecko brown": dict(color=(0.09, 0.05, 0.03), rough=0.5),
    "wing blue": dict(color=(0.02, 0.22, 0.80), rough=0.25, emissive="(0.0, 0.03, 0.12)"), "wing dark": dict(color=(0.012, 0.012, 0.02), rough=0.6),
    "ivy light": dict(color=(0.16, 0.26, 0.07), rough=0.6, **BOTH_SIDES),
    # Sheep
    "fleece": dict(color=(0.46, 0.41, 0.33), rough=1.0), "fleece old": dict(color=(0.31, 0.26, 0.20), rough=1.0), "fleece brown": dict(color=(0.10, 0.065, 0.045), rough=1.0),
    "sheep dark": dict(color=(0.035, 0.030, 0.028), rough=0.8), "sheep pale": dict(color=(0.42, 0.33, 0.27), rough=0.85),
    # Vehicles
    "paint red": dict(color=(0.42, 0.012, 0.012), rough=0.16), "paint cream": dict(color=(0.74, 0.67, 0.50), rough=0.18),
    "paint blue": dict(color=(0.02, 0.09, 0.26), rough=0.18), "paint orange": dict(color=(0.72, 0.17, 0.015), rough=0.16),
    "paint green": dict(color=(0.03, 0.12, 0.07), rough=0.2), "paint white": dict(color=(0.80, 0.79, 0.75), rough=0.22),
    "paint yellow": dict(color=(0.75, 0.42, 0.02), rough=0.2), "paint black": dict(color=(0.014, 0.014, 0.016), rough=0.25),
    "window": dict(color=(0.012, 0.018, 0.02), rough=0.03), "screen": dict(color=(0.55, 0.65, 0.68, 0.16), rough=0.03, blend_mode="Blend", **BOTH_SIDES),
    "chrome": dict(color=(0.86, 0.87, 0.88), rough=0.07, metal=1.0), "alloy": dict(color=(0.60, 0.61, 0.62), rough=0.32, metal=1.0),
    "frame metal": dict(color=(0.30, 0.31, 0.33), rough=0.35, metal=0.9), "iron dark": dict(color=(0.035, 0.035, 0.038), rough=0.5, metal=0.5),
    "rubber": dict(color=(0.022, 0.022, 0.023), rough=0.82), "leather": dict(color=(0.035, 0.022, 0.016), rough=0.55),
    "resin": dict(color=(0.05, 0.05, 0.055), rough=0.35), "gap": dict(color=(0.006, 0.006, 0.006), rough=0.7),
    "trim": dict(color=(0.02, 0.02, 0.022), rough=0.45), "mirror": dict(color=(0.9, 0.92, 0.94), rough=0.02, metal=1.0),
    "lamp": dict(color=(0.80, 0.80, 0.76), rough=0.08, emissive="(0.9, 0.85, 0.7)"), "lamp yellow": dict(color=(0.85, 0.62, 0.10), rough=0.08, emissive="(0.7, 0.42, 0.03)"),
    "tail lamp": dict(color=(0.45, 0.01, 0.01), rough=0.1, emissive="(0.55, 0.01, 0.005)"), "amber": dict(color=(0.75, 0.25, 0.01), rough=0.1, emissive="(0.15, 0.045, 0.0)"),
    "helmet": dict(color=(0.80, 0.77, 0.68), rough=0.2),
    # A scrapyard, and toys of a fun fair
    **{name: dict(surface=name, rough=0.5 if name.startswith("car ") else 1.0, **BOTH_SIDES) for name in RUSTED}, "sheet": dict(surface="sheet", **BOTH_SIDES),
    "belt": dict(surface="belt", shader='Some("shaders/belt.soxshader")'),
    "floodlight": dict(color=(0.9, 0.9, 0.85), rough=0.3, emissive="(9.0, 8.0, 6.0)"), "coil glow": dict(color=(0.1, 0.4, 0.5), rough=0.3, emissive="(0.6, 5.0, 8.0)"),
    "rubber duck": dict(color=(0.95, 0.56, 0.02), rough=0.28), "duck beak": dict(color=(0.90, 0.20, 0.02), rough=0.3),
    "gummy red": dict(color=(0.62, 0.015, 0.02), rough=0.12, **JELLY), "gummy green": dict(color=(0.06, 0.42, 0.03), rough=0.12, **JELLY),
    "gummy yellow": dict(color=(0.86, 0.42, 0.01), rough=0.12, **JELLY),
    "tarp blue": dict(color=(0.05, 0.42, 1.6), surface="canvas", rough=0.6, **BOTH_SIDES), "tarp orange": dict(color=(1.5, 0.42, 0.06), surface="canvas", rough=0.6, **BOTH_SIDES),
    "tank": dict(color=(0.70, 0.62, 0.42), rough=0.35),
    "rocket red": dict(color=(0.55, 0.03, 0.025), rough=0.3), "rocket white": dict(color=(0.80, 0.78, 0.73), rough=0.35),
}


def used_by(scene_files):
    """The names of the materials these files ask for."""
    return sorted({m for f in scene_files for m in re.findall(r'"materials/([^"]+)\.soxmaterial"', Path(f).read_text())})


def write(contents, names, redraw=True):
    """The materials `names` and their pictures; those not in `MATERIALS` are
    the demo's own. Pictures that are there stay without `redraw`."""
    contents = Path(contents)
    pictures = set()
    for name in names:
        if name in MATERIALS:
            settings = dict(MATERIALS[name])
            material(contents / "materials", name, settings.pop("color", (1, 1, 1)), **settings)
            pictures.add(settings.get("surface"))
            if "emissive_texture" in settings:
                pictures.add("room")
        elif not (contents / "materials" / f"{name}.soxmaterial").exists():
            raise SystemExit(f"no material is called {name}")
    out = contents / "textures"
    out.mkdir(parents=True, exist_ok=True)
    for name in sorted(p for p in pictures if p):
        if not redraw and list(out.glob(f"{name}_*.jpg")):
            continue
        if name == "room":
            surfaces.lit_room(out / "room_color.jpg")
        elif name in DRAWN:
            DRAWN[name](out)
        else:
            for photo in PHOTOGRAPHS.glob(f"{name}_*.jpg"):
                if photo.parent != out:
                    shutil.copy(photo, out)
