# Water demo

A small Soxide project to try physical water, on a lake below a village: a
raft of logs that leaves a wake, crates and barrels that float on the waves,
stones that sink.

It needs an engine that has physical water (Soxide `main` from 22 December
2026 on) and is opened with the engine's editor. From the engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/water-demo/water-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `water-demo.soxproj` as well. Press **F5** to
play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `W` `A` `S` `D` | push the raft |
| `Space` | drop a crate, which floats |
| `X` | drop a stone, which sinks |
| `R` | make a ring in front of the raft |

## What to change

- **How high something floats**: `lift` in `buoyancy`, on the entities of
  `contents/scenes/water.soxscene` or in `contents/entities/*.soxentity`.
  Below 1 it sinks; the higher, the more it stays out of the water.
- **The waves**: `wave_height` and `wave_length` in the `water_surface` of
  the `water` entity.
- **The time of day**: `time_of_day` in the `dynamic_sky` of the `sky` entity.
- **The controls**: `contents/water_demo.rhai`.
- **The place**: the shore, the pier, the boats, the houses and the scene are
  written by `tools/make_lake.py`, with the shared pieces of
  `../tools/demo_kit`. Running it again writes over what was changed in the
  editor.

## Pictures

`soxide-editor test water-demo --update-screenshots` takes them, in
`tests/screenshots`. The photographs of plaster and wood on the houses are in
the public domain: their authors are in `../weather-demo/CREDITS.md`.
