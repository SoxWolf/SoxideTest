#!/usr/bin/env python3
"""Writes the four players: two people, how they move, and a shirt for each
color.

    python3 tools/make_people.py people

Needs numpy and Pillow, and `people`: the folder `package/assets` of
`npm pack ara3d-data`.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit.poses import jog, standing, throw  # noqa: E402
from demo_kit.townsfolk import man, woman  # noqa: E402

CONTENTS = HERE.parent / "contents"
COLORS = {man: ("red", "green"), woman: ("blue", "yellow")}


if __name__ == "__main__":
    for make, colors in COLORS.items():
        rig = make(CONTENTS, Path(sys.argv[1]), colors)
        rig.clip("idle", 6.0, standing(rig))
        rig.clip("jog", 0.68, jog(rig), 25)
        rig.clip("throw", 0.6, throw(rig), 19)
        rig.write(CONTENTS / "meshes" / f"{rig.name}.glb")
