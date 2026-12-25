# Particles demo

A small Soxide project to try the particle effects, in a camp in the woods at
nightfall: a campfire with smoke and embers in front of the tent, a pipe on a
barrel that throws sparks, a cloud that rains on the trough, a rocket that
leaves its smoke behind, explosions.

It needs an engine whose effects can hold several emitters (`layers`) and
have script parameters (`fx_set`). It is opened with the engine's
editor. From the engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/particles-demo/particles-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `particles-demo.soxproj` as well. Press
**F5** to play and **Shift+F5** to stop. The effects also run while you
edit: the sparkle button above the viewport turns that off.

| Key | What it does |
|---|---|
| `1` `2` `3` `4` | fire, smoke, sparks, rain on and off |
| `Up` `Down` | feed the fire |
| `C` | change the color of the fire |
| `Left` `Right` | turn the nozzle, and the sparks with it |
| `A` `D` | move the cloud |
| `Space` | explosion |

## What to change

Every effect is a file in `contents/effects`. Double-click one in the Assets
panel to edit it, with a preview of its own; **Save** applies it at once,
also while playing.

- **Several emitters in one effect**: `campfire.soxfx` holds smoke, fire,
  glow and embers, one tab each in the editor.
- **What scripts can change**: `fx_set(campfire, "fire.size", 1.5)` in
  `contents/particles_demo.rhai`. The same factors are in the Inspector.
- **Smoke in the right order**: turn `sort` off in `campfire.soxfx` to see
  the difference.
- **Smoke that stays or follows**: `space` in `trail.soxfx`. `World` leaves
  it behind the rocket, `Local` drags it along (the flame, `thruster.soxfx`,
  is `Local`).
- **Direction**: turn the entity, for example `sparks` in the scene. An
  effect goes up along the entity's own Y axis.
- **Rain that dies on the ground**: `collision` of the `rain` emitter in
  `cloud.soxfx`, with `lifetime_loss: 1.0`.
- **The light of the fire**: the `glow` emitter in `campfire.soxfx`.
- **The controls and the rocket's path**: `contents/particles_demo.rhai`.
- **The camp**: the land, the tent, the rocket and the scene are written by
  `tools/make_camp.py`, with the shared pieces of `../tools/demo_kit`. Running
  it again writes over what was changed in the editor.

## Pictures

`soxide-editor test particles-demo --update-screenshots` takes them, in
`tests/screenshots`. The photographs of plaster and wood on the cabin are in
the public domain: their authors are in `../weather-demo/CREDITS.md`.
