# Flight demo

A small Soxide project to try navigation in three dimensions: 36 gulls and an
eagle that fly through the arches of an old aqueduct, and 40 carps that swim
between its piers. Each finds its own way, keeps clear of the others, and
finds another one at once when an arch is shut.

It needs an engine that has the module `navigation-3d` and is opened with the
engine's editor. From the engine's folder:

```sh
cargo run --release -p soxide-editor -- ../SoxideTest/flight-demo/flight-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `flight-demo.soxproj` as well. Press **F5** to
play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `1` to `5` | shut or open an arch |
| `G` | shut or open all of them: the gulls then fly over the top, the carps wait |
| `C` | next view: the lake, a gull, the eagle, under water |
| arrows | around the lake, higher and lower |

Select a gull in the editor while playing and its way is drawn; select `air`
or `lake` for the space it was searched in.

## What to change

- **How they fly**: `nav_agent_3d` of a gull. `turn_radius` rounds its
  corners, `radius` keeps it farther from walls.
- **How fast**: `max_speed` in its `character_mover`.
- **Where they go**: the properties of `contents/logic/traveller.rhai`, for
  each animal in the Inspector.
- **How narrow a gap they find**: `voxel` in the `nav_volume` of `air` and
  `lake`. Smaller finds more and costs more memory.
- **The place**: the lake, the aqueduct, the animals and the scene are written
  by `tools/make_aqueduct.py`, with the shared pieces of `../tools/demo_kit`.
  Running it again writes over what was changed in the editor.

## Tests and pictures

`soxide-editor test flight-demo` checks that nobody flies through the masonry
or a shut arch and that no carp leaves the water. With `--update-screenshots`
it takes the pictures, in `tests/screenshots`. The photographs of wood on the
towers are in the public domain: their authors are in
`../weather-demo/CREDITS.md`.
