# Temple demo

A small Soxide project to try virtual geometry: a ruined temple in a gorge,
its reliefs, columns, winged bulls and cliffs carved down to the curls of a
beard. None of that is a picture on a flat wall: the scene has 50 million
triangles in 424 stones. Of every stone only as many are drawn as the screen
can show, chosen piece by piece: about half a million of them.

It needs Soxide with the engine plugin `virtual-geometry`. Open
`temple-demo.soxproj` in the editor and press Play, or:

    soxide-editor play temple-demo

The first start takes some seconds longer: the stones are cut into pieces
once and kept in the user's cache.

| Key | What it does |
|---|---|
| 1 to 5 | Fly to a view: the temple, the guards, a bull, the columns, from above |
| T | Every triangle in a color of its own. They keep their size on the screen while you fly |
| V | Virtual geometry off: every triangle of every stone, near and far. Look at the frame rate |
| W A S D, Q, E | Fly, down and up; Shift: faster |
| Arrows, right mouse button | Look around |

At the top: how many triangles are drawn, and the frames a second.

## What to look at

- `contents/meshes/*.soxmesh`: `virtual_geometry: true` is all a mesh needs.
  In the editor it is a checkbox of the mesh editor.
- `contents/temple.rhai`: `set_graphics("virtual_geometry", on)`,
  `set_graphics("show_triangles", on)`, `drawn_triangles()`.
- `tools/make_temple.py` writes everything, with the carvings of
  `../tools/demo_kit/relief.py` and `temple.py`.

## Tests

    soxide-editor test temple-demo

The mesh files are large (about 100 MB together) because a glb is not
compressed.
