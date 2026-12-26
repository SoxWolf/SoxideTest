#!/usr/bin/env python3
"""Writes the two people of the square and the few poses they are given. What
lies between the poses is made in the game, by the network.

    python3 tools/make_people.py people

Needs numpy and Pillow, and `people`: the folder `package/assets` of
`npm pack ara3d-data`.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "tools"))
from demo_kit import errands  # noqa: E402
from demo_kit.poses import standing  # noqa: E402
from demo_kit.townsfolk import man, woman  # noqa: E402

CONTENTS = HERE.parent / "contents"
# Where the hands are, seen from the feet: at the crate, the lantern, the fire.
CRATE, LANTERN, FIRE = (0.24, 0.44, 0.42), (-0.10, 1.95, 0.32), (0.42, 1.08)


if __name__ == "__main__":
    for make, colors in ((man, ("green",)), (woman, ("blue",))):
        rig = make(CONTENTS, Path(sys.argv[1]), colors)
        rig.clip("idle", 6.0, standing(rig))
        rig.clip("walk", 1.0, errands.walk(rig), 31)
        rig.clip("sit", 5.0, errands.seated(rig), 16)
        rig.clip("pick", 3.0, errands.squat(rig, CRATE, 0.42, 46), 10)
        rig.clip("reach", 3.0, errands.reach_up(rig, LANTERN), 10)
        rig.clip("warm", 4.0, errands.warm_hands(rig, *FIRE), 12)
        rig.write(CONTENTS / "meshes" / f"{rig.name}.glb")
