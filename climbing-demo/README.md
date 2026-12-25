# Climbing demo

A small Soxide project to try agents that climb: 40 geckos that run over the
walls, under the vault and up the tower of a cloister in ruins, and five
butterflies that nine of them are after. Each finds its own way over whatever
lies in between, turns around edges and keeps clear of the others.

It needs an engine that has the modules `navigation-3d` and `wall-climbing`
and is opened with the engine's editor. From the engine's folder:

```sh
cargo run --release -p soxide-editor -- ../SoxideTest/climbing-demo/climbing-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `climbing-demo.soxproj` as well. Press **F5** to
play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `1` | they go everywhere, ceilings too (as at the start) |
| `2` | no ceilings: who hangs from one comes down first |
| `B` | raise or lower the beam to the tower; who is on it rides along |
| Space, held | all let go and drop, and go on when it is released |
| `C` | next view: the cloister, under the vault, a gecko, a hunter, the beam |
| arrows | around the ruin, higher and lower |

Select a gecko in the editor while playing and its way is drawn.

## What to change

- **What they climb**: `moves` in the `nav_agent_3d` of a gecko, `Climb` or
  `ClimbWalls`.
- **How they move**: the `character_mover` of a gecko, in the mode `climbing`.
  Its `capsule_radius` is all the engine knows of its body.
- **Where they go**: `contents/logic/wanderer.rhai` and `butterfly.rhai`.
- **How narrow a ledge they find**: `voxel` in the `nav_volume` of `ruin`.
- **Their gait**: `contents/animations/gecko.soxanimgraph`, by speed.
- **The place**: the ruin, the animals and the scene are written by
  `tools/make_cloister.py`, with the shared pieces of `../tools/demo_kit`.
  Running it again writes over what was changed in the editor.

## Tests and pictures

`soxide-editor test climbing-demo` checks that nobody falls, that they reach
the vault and the tower, stay off ceilings when told to, let go and climb up
again. With `--update-screenshots` it takes the pictures, in
`tests/screenshots`. The photographs of wood are in the public domain: their
authors are in `../weather-demo/CREDITS.md`.
