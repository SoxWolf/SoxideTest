# Foliage demo

A small Soxide project to try foliage and destruction: a meadow of about
105,000 plants that sway in the wind and part around whoever walks through
them, a wood whose trees can be felled, and a wall, a window, crates and a
porch that break where they are hit.

It needs an engine with the plugins `foliage-interaction` and
`destruction`. It is opened with the engine's editor. From the engine's
folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/foliage-demo/foliage-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `foliage-demo.soxproj` as well. Press **F5**
to play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `W` `A` `S` `D` | walk |
| `Shift` (hold) | run |
| `Space` | jump |
| Arrows, or the right mouse button | look |
| Left mouse button | throw an iron ball |
| `E` | swing the axe: a few blows fell a tree |
| `G` | grenade, where you look |
| `H` | helicopter: air blown down in front of you |
| `V` | wind: calm, breeze, storm |
| `M` (hold) | mow |
| `R` | start over |

## Painting

The leaf button on the left opens the Foliage tab. Tick one or more layers,
pick the brush or the eraser and drag on the ground. `Shift` turns the brush
into the eraser and back, `[` and `]` change its size, `Esc` puts it down.
`Ctrl+Z` takes back a whole stroke. A new layer starts from a mesh and a
preset (grass, bush, tree, still).

## What to change

Select an entity in the Scene panel; its fields are in the Inspector.

- **How the plants move**: `wind` of a layer. `strength` leans the plant,
  `branch` and `flutter` move branches and leaves, `gusts` is how unsteady
  the wind is. The wind of the whole scene is the entity `breeze`.
- **How grass gives way**: `interaction` of a layer: `bend` while something
  is there, `crush` for the trail it leaves. Without `interaction` the layer
  stands still.
- **How easily trees fall**: `strength` of `trunk`.
- **How things break**: `Breakable` of the walls, the window, the pillars
  and the crates: number of `pieces`, `strength`, what holds them
  (`held_by`) and the material `inside`.
- **What is compiled in**: Project Settings, Plugins. Without
  `foliage-interaction` the grass only follows the wind; without
  `destruction` nothing breaks.
- **The controls**: `contents/foliage_demo.rhai`.
- **The plants themselves**: `tools/make_meadow.py` (Python, numpy and
  Pillow) writes the meshes and the textures. `--scene` writes the scene as
  well, and with it undoes what was painted.
