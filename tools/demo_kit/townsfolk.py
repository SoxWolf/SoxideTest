"""A man and a woman in everyday clothes, `people` being the folder
`package/assets` of `npm pack ara3d-data`. Their materials and pictures go to
`contents`; there is a shirt for each of the `colors`, the material
`man red` instead of `man clothes`, say.
"""
from .actor import actor, cloth, dyed, looks

FACE = {"eyes": "eyes_high-poly", "brows": "eyebrows_eyebrow006", "lashes": "eyelashes_eyelashes01"}
SHIRTS = {"red": (0.80, 0.13, 0.11), "blue": (0.13, 0.32, 0.80), "green": (0.15, 0.56, 0.22), "yellow": (0.95, 0.70, 0.12)}
TROUSERS = (0.27, 0.23, 0.21)


def shirts(contents, people, whose, colors):
    everywhere, shirt = lambda x, y: y < 2, lambda x, y: (y < 0.41) | (x > 0.76)
    for color in colors:
        dyed(contents, people, f"{whose} {color}", "outfit_male_casualsuit04_dye.jpg", [(everywhere, TROUSERS), (shirt, SHIRTS[color])],
             cover=((0.56, 0.17, 0.075), (0.17, 0.17)))


def man(contents, people, colors):
    rig = actor("man", people, {
        "macrodetails/caucasian-male-young": 1.0, "macrodetails/universal-male-young-averagemuscle-averageweight": 1.0,
        "macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions": 0.6},
        {"clothes": "outfit_male_casualsuit04", "shoes": "shoes_shoes03", "hair": "hair_short02", **FACE}, "man ", 1.5)
    looks(contents, people, "man ")
    cloth(contents, people, "man shoes", "outfit_shoes03.jpg", (0.35, 0.22, 0.16), rough=0.6, size=512)
    shirts(contents, people, "man", colors)
    return rig


def woman(contents, people, colors):
    rig = actor("woman", people, {
        "macrodetails/caucasian-female-young": 1.0, "macrodetails/universal-female-young-averagemuscle-averageweight": 1.0,
        "macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions": 0.6,
        "expression/units/caucasian/mouth-corner-puller": 0.35},
        {"clothes": "outfit_male_casualsuit04", "shoes": "shoes_shoes03", "hair": "hair_ponytail01", **FACE}, "woman ", 1.5)
    looks(contents, people, "woman ", "skin_young_caucasian_female.jpg", hair="hair_ponytail01.png", eyes="eyes_deepblue.png", dye=(0.55, 0.32, 0.20))
    cloth(contents, people, "woman shoes", "outfit_shoes03.jpg", (0.5, 0.45, 0.4), rough=0.6, size=512)
    shirts(contents, people, "woman", colors)
    return rig
