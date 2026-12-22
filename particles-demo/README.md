# Particles demo

A small Soxide project to try the particle effects: a campfire with smoke
and embers, a nozzle that throws sparks, a cloud that rains, a rocket that
leaves its smoke behind, explosions.

It needs an engine whose effects have the `space` setting (`World` /
`Local`) and follow the emitter's rotation. It is opened with the engine's
editor. From the engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/particles-demo/particles-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `particles-demo.soxproj` as well. Press
**F5** to play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `1` `2` `3` `4` | fire, smoke, sparks, rain on and off |
| `Left` `Right` | turn the nozzle, and the sparks with it |
| `A` `D` | move the cloud |
| `Space` | explosion |

## What to change

Every effect is a file in `contents/effects`. Double-click one in the Assets
panel to edit it; **Save** applies it at once, also while playing.

- **Smoke that stays or follows**: `space` in `trail.soxfx`. `World` leaves
  it behind the rocket, `Local` drags it along (the flame, `thruster.soxfx`,
  is `Local`).
- **Direction**: turn the entity, for example `sparks` in the scene. An
  effect goes up along the entity's own Y axis.
- **Rain that dies on the ground**: `collision` in `rain.soxfx`, with
  `lifetime_loss: 1.0`.
- **The light of the fire**: `fire_glow.soxfx`.
- **The controls and the rocket's path**: `contents/particles_demo.rhai`.
