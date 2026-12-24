"""The materials the outdoor demos share, and the pictures they need.

`write(contents, names)` puts only those into a demo that it uses.
"""
import re
import shutil
from pathlib import Path

from . import surfaces
from .scene import material

# Photographs, public domain; `weather-demo/CREDITS.md` says whose.
PHOTOGRAPHS = Path(__file__).resolve().parent.parent.parent / "weather-demo" / "contents" / "textures"

DRAWN = {"cobbles": surfaces.cobbles, "masonry": surfaces.masonry, "clay": surfaces.fired_clay, "iron": surfaces.forged_iron,
         "earth": surfaces.earth, "stone": surfaces.hewn_stone, "hills": surfaces.wooded_hills, "sand": surfaces.sand,
         "meadow": surfaces.meadow, "canvas": surfaces.woven}
GLOW = {"emissive": "(2.6, 1.9, 1.2)", "emissive_texture": 'Some("textures/room_color.jpg")'}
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
    # Small things
    "glow": dict(color=(1.0, 0.8, 0.5), rough=0.5, emissive="(14.0, 7.6, 3.0)"),
    "petals": dict(color=(0.72, 0.05, 0.06), rough=0.7, **BOTH_SIDES), "leaves": dict(color=(0.09, 0.17, 0.05), rough=0.7, **BOTH_SIDES),
    "apples red": dict(color=(0.55, 0.05, 0.035), rough=0.32), "apples green": dict(color=(0.36, 0.46, 0.07), rough=0.35),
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
