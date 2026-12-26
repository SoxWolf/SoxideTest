"""What the district is painted with: materials, their pictures, the signs."""
from pathlib import Path

from demo_kit import neon, palette, urban
from demo_kit.scene import material, triple

GLOW = {"pink": (1.0, 0.10, 0.42), "cyan": (0.08, 0.72, 1.0), "warm": (1.0, 0.56, 0.22), "violet": (0.48, 0.14, 1.0), "red": (1.0, 0.05, 0.03),
        "white": (0.82, 0.90, 1.0), "green": (0.12, 1.0, 0.40), "lantern": (1.0, 0.13, 0.03), "lamp": (0.62, 0.86, 1.0), "gold": (1.0, 0.62, 0.16)}
STRENGTH = {"lamp": 14.0, "lantern": 1.9, "warm": 6.0, "white": 9.0, "red": 6.0, "gold": 5.0}

SURFACED = {
    "concrete": ("concrete", (0.62, 0.64, 0.68)), "concrete dark": ("concrete", (0.26, 0.27, 0.30)), "panels": ("panels", (0.60, 0.62, 0.64)),
    "panels red": ("panels", (0.55, 0.13, 0.08)), "panels blue": ("panels", (0.12, 0.26, 0.40)), "panels dark": ("panels", (0.16, 0.17, 0.20)),
    "tiles": ("tiles", (0.78, 0.76, 0.72)), "tiles green": ("tiles", (0.26, 0.50, 0.44)), "pavers": ("pavers", (0.60, 0.60, 0.64)),
    "shutter": ("shutter", (0.85, 0.85, 0.85)), "carbon": ("carbon", (1, 1, 1)), "asphalt": ("asphalt", (0.42, 0.42, 0.45))}

PLAIN = {
    "frame dark": ((0.025, 0.027, 0.03), 0.42, 0.7), "casing": ((0.44, 0.45, 0.45), 0.5, 0.0), "gap": ((0.006, 0.006, 0.007), 0.7, 0.0),
    "iron dark": ((0.05, 0.05, 0.055), 0.55, 0.8), "rubber": ((0.015, 0.015, 0.016), 0.75, 0.0), "pipe": ((0.33, 0.30, 0.27), 0.45, 0.8),
    "cloth red": ((0.42, 0.02, 0.02), 0.9, 0.0), "cloth blue": ((0.03, 0.09, 0.28), 0.9, 0.0), "cloth pale": ((0.62, 0.58, 0.52), 0.9, 0.0),
    "road paint": ((0.72, 0.72, 0.70), 0.55, 0.0), "road paint yellow": ((0.72, 0.42, 0.03), 0.55, 0.0), "tactile": ((0.62, 0.40, 0.04), 0.7, 0.0),
    "post": ((0.07, 0.075, 0.085), 0.35, 0.9), "hazard": ((0.80, 0.45, 0.02), 0.5, 0.0), "sign case": ((0.03, 0.03, 0.035), 0.4, 0.6),
    "machine red": ((0.60, 0.03, 0.05), 0.28, 0.2), "machine dark": ((0.06, 0.10, 0.09), 0.5, 0.4), "bag": ((0.012, 0.012, 0.014), 0.22, 0.0),
    "crate blue": ((0.03, 0.14, 0.42), 0.5, 0.0), "varnished": ((0.20, 0.075, 0.03), 0.25, 0.0), "steel": ((0.72, 0.73, 0.75), 0.22, 1.0),
    "steel worn": ((0.42, 0.42, 0.44), 0.40, 1.0), "bowl": ((0.75, 0.72, 0.66), 0.15, 0.0), "bottle": ((0.03, 0.14, 0.07), 0.06, 0.0),
    "train": ((0.72, 0.74, 0.78), 0.16, 0.6), "window": ((0.008, 0.009, 0.011), 0.04, 0.0), "umbrella": ((0.03, 0.035, 0.045), 0.25, 0.0), "chrome": ((0.75, 0.76, 0.78), 0.12, 1.0), "water stone": ((0.03, 0.05, 0.07), 0.3, 0.0)}

# name: (width, height), how it is drawn, how far from the wall it hangs.
UPRIGHT = {
    "ramen": dict(text="ラーメン龍", color="orange", frame="red"), "bar": dict(text="電脳酒場", color="pink", frame="cyan"), "clinic": dict(text="義体修理", color="cyan"),
    "hotel": dict(text="カプセルホテル", color="violet", frame="pink"), "karaoke": dict(text="カラオケ", color="yellow", frame="pink"), "chips": dict(text="記憶買取", color="green"),
    "baths": dict(text="夜光湯", color="blue", frame="cyan"), "tailor": dict(text="仕立屋", color="white"),
    "dentist": dict(text="24H歯科", back="cyan"), "pawn": dict(text="質屋", back="yellow", stripe="red"), "noodles": dict(text="深夜麺", back="red", ink="yellow"),
    "drinks": dict(text="酒", back="white", ink="red", stripe="red")}
ACROSS = {
    "farmacia": dict(text="FARMACIA 24H", color="green", frame="green"), "neon dog": dict(text="NEON DOG", color="pink", second="violet"), "synth": dict(text="SYNTH LAB", color="cyan", style="tube"),
    "arcade": dict(text="ARCADE ゼロ", color="yellow", frame="violet"), "tattoo": dict(text="TATTOO", color="red", style="tube"), "noodle bar": dict(text="NOODLE BAR", color="orange", frame="yellow"),
    "caffe": dict(text="CAFFE MIDORI", back="green"), "repairs": dict(text="CYBER RIPARAZIONI", back="yellow"), "open": dict(text="営業中 OPEN", back="orange", ink="white"),
    "market": dict(text="食品市場", back="white", ink="blue", stripe="blue")}
ADVERTS = {
    "oxide": ("OXIDE COLA", "taste the rust", ("pink", "cyan"), "sun"), "vanta": ("VANTA OPTICS", "see what they hide", ("cyan", "violet"), "eye"),
    "somna": ("SOMNA", "sleep is optional", ("orange", "blue"), "capsule"), "helios": ("ヘリオス生命", "a longer tomorrow", ("yellow", "red"), "rings"),
    "kasai": ("KASAI MOTORS", "fly home tonight", ("violet", "orange"), "rings"), "aria": ("ARIA", "the voice you miss", ("pink", "blue"), "eye")}

PAINTS = {"car graphite": (0.035, 0.038, 0.045), "car silver": (0.52, 0.54, 0.58), "car orange": (0.80, 0.16, 0.01), "car magenta": (0.50, 0.01, 0.16), "car yellow": (0.80, 0.48, 0.01),
          "car teal": (0.01, 0.24, 0.27), "van paint": (0.62, 0.62, 0.60), "flyer paint": (0.10, 0.12, 0.16), "flyer police": (0.70, 0.73, 0.78), "flyer red": (0.50, 0.02, 0.02)}

ROOMS = {
    "rooms": dict(size=(3.0, 3.2, 4.2), lit=0.42, shelves=0.0, glow=0.55, blur_from=140.0), "shop": dict(size=(4.2, 3.4, 5.0), lit=0.97, shelves=0.9, glow=0.30, blur_from=120.0),
    "far rooms": dict(size=(4.0, 3.4, 5.0), lit=0.40, shelves=0.0, glow=1.2, blur_from=50.0), "train rooms": dict(size=(2.8, 2.6, 2.6), lit=1.0, shelves=0.15, glow=1.6, blur_from=80.0)}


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
    for name, color in PAINTS.items():
        material(out, name, color, rough=0.32, metal=0.75, shading="ClearCoat(roughness: 0.04)")
    for name, values in ROOMS.items():
        # Rays see no shader: they get the average of all the rooms.
        level = values["lit"] * values["glow"] * 0.30
        material(out, name, (0.012, 0.014, 0.016), rough=0.06, emissive=triple((level, level * 0.62, level * 0.42)), **shader("rooms", **values))
    material(out, "vending", (0.02, 0.02, 0.02), rough=0.12, emissive="(1.3, 1.3, 1.3)", emissive_texture='Some("textures/vending.jpg")')
    for name, sign in {**UPRIGHT, **ACROSS}.items():
        # A box is lit all over, a tube only where it runs.
        level = 2.6 if "back" in sign else 6.0
        material(out, f"sign {name}", (0.012, 0.012, 0.014), rough=0.14, emissive=triple((level,) * 3), emissive_texture=f'Some("textures/sign {name}.jpg")')
    names = list(ADVERTS)
    for k, name in enumerate(names):
        other = names[(k + 2) % len(names)]
        color = GLOW.get(ADVERTS[name][2][1], (0.5, 0.4, 0.6))
        material(out, f"screen {name}", (0.01, 0.01, 0.012), rough=0.25, emissive=triple([c * 0.5 for c in color]),
                 **shader("screen", first=f"textures/advert {name}.jpg", second=f"textures/advert {other}.jpg", phase=2.7 * k, glow=3.2))
    material(out, "hologram", (0.5, 0.5, 0.5, 0.5), rough=1.0, blend_mode="Blend", double_sided="true", **shader("hologram"))
    material(out, "hologram carp", (0.5, 0.5, 0.5, 0.5), rough=1.0, blend_mode="Blend", double_sided="true", **shader("hologram", tint=(1.0, 0.30, 0.08), edge=(1.0, 0.75, 0.2), lines=7.0, jolt=0.0, glow=0.6))
    material(out, "haze", (0.0, 0.0, 0.0, 0.05), rough=1.0, blend_mode="Blend", double_sided="true", **shader("haze", glow=2.0, thick=0.085))


def pictures(contents):
    out = Path(contents) / "textures"
    out.mkdir(parents=True, exist_ok=True)
    for name in {surface for surface, _ in SURFACED.values()}:
        (urban.DRAWN.get(name) or palette.DRAWN[name])(out)
    for signs, size, upright in ((UPRIGHT, (192, 768), True), (ACROSS, (768, 200), False)):
        for name, sign in signs.items():
            sign = dict(sign)
            draw = neon.box if "back" in sign else neon.tubes
            draw(out / f"sign {name}.jpg", size, sign.pop("text"), sign.pop("back", None) or sign.pop("color"), upright=upright, **sign)
    for k, (name, (title, small, colors, motif)) in enumerate(ADVERTS.items()):
        neon.advert(out / f"advert {name}.jpg", (512, 768), title, small, colors, k + 1, motif)
    neon.shelves(out / "vending.jpg")


def cast(color):
    """The light a sign throws on the street."""
    return neon.COLORS.get(color, (1.0, 1.0, 1.0))


def shine(name):
    sign = UPRIGHT.get(name) or ACROSS.get(name)
    return cast(sign.get("back") or sign.get("color"))
