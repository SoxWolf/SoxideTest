"""What the district is painted with: materials, their pictures, the signs."""
from pathlib import Path

from demo_kit import gilded, palette, signage, urban
from demo_kit.scene import material, triple

GLOW = {"warm": (1.0, 0.52, 0.18), "gold": (1.0, 0.44, 0.08), "white": (1.0, 0.86, 0.68), "red": (1.0, 0.05, 0.02), "teal": (0.05, 0.60, 0.62), "green": (0.12, 0.8, 0.45),
        "lantern": (1.0, 0.42, 0.10), "lamp": (1.0, 0.64, 0.30)}
STRENGTH = {"lamp": 14.0, "lantern": 3.4, "warm": 6.0, "white": 8.0, "red": 6.0, "gold": 5.0, "teal": 4.0}

SURFACED = {
    "black stone": ("marble", (0.80, 0.80, 0.80)), "ivory stone": ("travertine", (0.86, 0.78, 0.66)), "hexagons": ("hexagons", (0.62, 0.60, 0.57)),
    "black metal": ("brushed", (0.055, 0.050, 0.045)), "brushed bronze": ("brushed", (0.52, 0.34, 0.17)),
    "concrete": ("concrete", (0.52, 0.48, 0.43)), "concrete dark": ("concrete", (0.22, 0.20, 0.18)),
    "panels rust": ("panels", (0.36, 0.20, 0.09)), "panels dark": ("panels", (0.13, 0.12, 0.11)), "tiles": ("tiles", (0.60, 0.53, 0.43)),
    "shutter": ("shutter", (0.60, 0.52, 0.42)), "carbon": ("carbon", (1, 1, 1)), "asphalt": ("asphalt", (0.40, 0.39, 0.38))}

PLAIN = {
    "gold": ((0.92, 0.62, 0.26), 0.24, 1.0), "gold worn": ((0.62, 0.42, 0.18), 0.40, 1.0), "bronze": ((0.42, 0.27, 0.13), 0.34, 1.0),
    "frame dark": ((0.030, 0.026, 0.022), 0.42, 0.7), "casing": ((0.34, 0.32, 0.29), 0.5, 0.0), "gap": ((0.006, 0.006, 0.006), 0.7, 0.0),
    "iron dark": ((0.05, 0.046, 0.042), 0.55, 0.8), "rubber": ((0.015, 0.015, 0.015), 0.75, 0.0), "pipe": ((0.36, 0.25, 0.15), 0.42, 0.9),
    "cloth ochre": ((0.46, 0.24, 0.04), 0.9, 0.0), "cloth dark": ((0.035, 0.030, 0.028), 0.9, 0.0), "cloth pale": ((0.60, 0.53, 0.42), 0.9, 0.0),
    "road paint": ((0.72, 0.70, 0.66), 0.55, 0.0), "road paint yellow": ((0.72, 0.44, 0.07), 0.55, 0.0),
    "post": ((0.050, 0.046, 0.042), 0.30, 0.9), "sign case": ((0.03, 0.028, 0.025), 0.35, 0.7),
    "machine black": ((0.022, 0.020, 0.019), 0.20, 0.3), "machine dark": ((0.09, 0.075, 0.055), 0.5, 0.4), "bag": ((0.012, 0.012, 0.012), 0.22, 0.0),
    "crate": ((0.30, 0.17, 0.05), 0.5, 0.0), "varnished": ((0.11, 0.045, 0.02), 0.22, 0.0), "steel": ((0.72, 0.70, 0.67), 0.22, 1.0),
    "steel worn": ((0.42, 0.40, 0.37), 0.40, 1.0), "bowl": ((0.75, 0.70, 0.62), 0.15, 0.0), "bottle": ((0.10, 0.07, 0.02), 0.06, 0.0),
    "train": ((0.60, 0.54, 0.46), 0.18, 0.7), "window": ((0.010, 0.009, 0.008), 0.04, 0.0), "umbrella": ((0.030, 0.027, 0.025), 0.25, 0.0)}

# Glass with light behind it: color, light, its strength.
LIT = {"crystal": ((0.10, 0.07, 0.04), (1.0, 0.56, 0.20), 1.5), "panel of light": ((0.30, 0.24, 0.17), (1.0, 0.66, 0.34), 1.3)}

# Plates have a `color`, light boxes a `back`.
UPRIGHT = {
    "meridian": dict(text="MERIDIAN", mark="hive"), "golden moon": dict(text="金月楼", color="amber", style="brush", mark="gem"), "clinic": dict(text="CLINICA", back="ivory", mark="eye"),
    "opera": dict(text="OPERA", color="ivory", mark="rays"), "memory": dict(text="記憶銀行", mark="hive"), "hotel": dict(text="HOTEL NOVE", mark="peak"),
    "tea": dict(text="夜光茶", color="teal", style="tube", mark="arrow"), "noodles": dict(text="深夜麺", back="amber", style="heavy"), "bank": dict(text="BANCA AUREA", color="ivory", mark="gem"),
    "baths": dict(text="TERME", back="ivory", mark="rays"), "new hands": dict(text="義体修理", color="red", mark="eye")}
ACROSS = {
    "caffe": dict(text="CAFFÈ MIDORI", mark="rays", small="espresso · tè · dolci"), "atelier": dict(text="ATELIER NOVE", back="ivory", mark="peak"), "optics": dict(text="OTTICA VANTA", mark="eye", small="occhi nuovi in un'ora"),
    "market": dict(text="食品市場", back="amber", style="heavy"), "tailor": dict(text="SARTORIA", color="ivory", mark="gem", small="仕立屋"), "zero": dict(text="BAR ZERO", color="amber", mark="hive"),
    "lab": dict(text="LABORATORIO", back="ivory", mark="hive"), "repairs": dict(text="OFFICINA", mark="arrow", small="mani · braccia · gambe"), "books": dict(text="LIBRERIA", color="teal", mark="gem", small="carta vera")}
# name: title, what it says, color, picture.
ADVERTS = {
    "oxide": ("OXIDE COLA", "taste the rust", "red", "sun"), "vanta": ("VANTA", "see what they hide", "gold", "eye"), "somna": ("SOMNA", "sleep is optional", "teal", "gem"),
    "aurea": ("AUREA", "a longer tomorrow", "gold", "face"), "kasai": ("KASAI", "fly home tonight", "gold", "flight"), "aria": ("ARIA", "the voice you miss", "ivory", "face")}

PAINTS = {"car black": (0.012, 0.011, 0.010), "car graphite": (0.050, 0.047, 0.043), "car ivory": (0.62, 0.55, 0.44), "car champagne": (0.50, 0.36, 0.19), "car bronze": (0.24, 0.12, 0.045),
          "car wine": (0.16, 0.010, 0.012), "van paint": (0.10, 0.09, 0.08), "flyer paint": (0.030, 0.028, 0.026), "flyer police": (0.60, 0.56, 0.50), "flyer gold": (0.52, 0.33, 0.12)}

ROOMS = {
    "rooms": dict(size=(3.0, 3.2, 4.2), lit=0.42, shelves=0.0, glow=0.55, blur_from=140.0), "shop": dict(size=(4.2, 3.4, 5.0), lit=0.97, shelves=0.9, glow=0.30, blur_from=120.0),
    "far rooms": dict(size=(4.0, 3.4, 5.0), lit=0.40, shelves=0.0, glow=1.3, blur_from=50.0), "train rooms": dict(size=(2.8, 2.6, 2.6), lit=1.0, shelves=0.15, glow=1.6, blur_from=80.0)}


def ron(v):
    if isinstance(v, str):
        return f'"{v}"'
    return triple(v) if isinstance(v, tuple) else str(float(v))


def shader(name, **values):
    inside = ", ".join(f'"{k}": {ron(v)}' for k, v in values.items())
    return {"shader": f'Some("shaders/{name}.soxshader")', "values": f"{{{inside}}}"}


def glow(color, strength):
    return triple([c * strength for c in GLOW.get(color, color)])


def materials(contents):
    out = Path(contents) / "materials"
    for name, (surface, color) in SURFACED.items():
        # A wall is no metal; what the pictures say about it is.
        material(out, name, color, surface, metal=1.0)
    for name, (color, rough, metal) in PLAIN.items():
        material(out, name, color, rough=rough, metal=metal)
    for name in GLOW:
        material(out, f"glow {name}", (0.02, 0.02, 0.02), rough=0.4, emissive=glow(name, STRENGTH.get(name, 7.0)))
    for name, (color, light, strength) in LIT.items():
        material(out, name, color, rough=0.12, emissive=glow(light, strength))
    for name, color in PAINTS.items():
        material(out, name, color, rough=0.32, metal=0.75, shading="ClearCoat(roughness: 0.04)")
    for name, values in ROOMS.items():
        # Rays see no shader: they get the average of all the rooms.
        level = values["lit"] * values["glow"] * 0.30
        material(out, name, (0.012, 0.014, 0.016), rough=0.06, emissive=triple((level, level * 0.58, level * 0.30)), **shader("rooms", **values))
    material(out, "vending", (0.02, 0.02, 0.02), rough=0.12, emissive="(1.3, 1.3, 1.3)", emissive_texture='Some("textures/vending.jpg")')
    for name, sign in {**UPRIGHT, **ACROSS}.items():
        # A box is lit all over, a tube only where it runs.
        level = 2.6 if "back" in sign else 5.0
        material(out, f"sign {name}", (0.012, 0.012, 0.014), rough=0.14, emissive=triple((level,) * 3), emissive_texture=f'Some("textures/sign {name}.jpg")')
    names = list(ADVERTS)
    for k, name in enumerate(names):
        other = names[(k + 2) % len(names)]
        color = cast(ADVERTS[name][2])
        material(out, f"screen {name}", (0.01, 0.01, 0.012), rough=0.25, emissive=triple([c * 0.5 for c in color]),
                 **shader("screen", first=f"textures/advert {name}.jpg", second=f"textures/advert {other}.jpg", phase=2.7 * k, glow=2.2))
    material(out, "hologram", (0.5, 0.5, 0.5, 0.5), rough=1.0, blend_mode="Blend", double_sided="true", **shader("hologram", tint=(1.0, 0.46, 0.10), edge=(1.0, 0.72, 0.34), glow=0.55))
    material(out, "hologram carp", (0.5, 0.5, 0.5, 0.5), rough=1.0, blend_mode="Blend", double_sided="true", **shader("hologram", tint=(0.06, 0.50, 0.50), edge=(0.95, 0.70, 0.28), lines=7.0, jolt=0.0, glow=0.6))
    material(out, "haze", (0.0, 0.0, 0.0, 0.05), rough=1.0, blend_mode="Blend", double_sided="true", **shader("haze", tint=(1.0, 0.62, 0.28), glow=2.0, thick=0.085))


def pictures(contents):
    out = Path(contents) / "textures"
    out.mkdir(parents=True, exist_ok=True)
    for name in {surface for surface, _ in SURFACED.values()}:
        {**palette.DRAWN, **urban.DRAWN, **gilded.DRAWN}[name](out)
    for signs, size, upright in ((UPRIGHT, (192, 768), True), (ACROSS, (768, 200), False)):
        for name, sign in signs.items():
            draw = signage.box if "back" in sign else signage.plate
            draw(out / f"sign {name}.jpg", size, upright=upright, **sign)
    face = signage.bust(Path(contents) / "meshes" / "heroine.glb")
    for k, (name, (title, small, color, motif)) in enumerate(ADVERTS.items()):
        signage.advert(out / f"advert {name}.jpg", (512, 768), title, small, color, motif, k + 1, face, across=38 if motif == "face" else 28)
    signage.shelves(out / "vending.jpg")


def cast(color):
    """The light a sign throws on the street."""
    return signage.COLORS[color]


def shine(name):
    sign = UPRIGHT.get(name) or ACROSS[name]
    return cast(sign.get("back") or sign.get("color", "gold"))
