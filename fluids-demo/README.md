# Fluids demo

A small Soxide project to try liquids and fire: a basin with a gate, a tap
and a drain; a stack of crates, a fence and dry grass that burn; a hose to
put them out.

It needs an engine with `LiquidVolume` and `Flammable`. It is opened with
the engine's editor. From the engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/fluids-demo/fluids-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `fluids-demo.soxproj` as well. Press **F5**
to play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `F` | light the crates |
| Arrows | aim the hose |
| `Space` (hold) | spray |
| `V` | wind on and off, towards the right |
| `P` | rain on and off |
| `G` | lift and lower the basin's gate |
| `T` `Y` | tap and drain of the basin |
| `R` | start over |

## What to change

Select an entity in the Scene panel; its fields are in the Inspector.

- **Finer or cheaper water**: `cell` of `basin water` and `yard water`.
  Half the cell takes eight times the particles, so raise the particle
  limit with it.
- **Honey**: `viscosity` of `basin water`.
- **How hard water shoves**: `push` of the volumes, `flow` and `speed` of
  the `hose`.
- **How fast fire spreads**: `resistance` (lower catches sooner) and
  `burn_seconds` of the crates, the posts and `grass`.
- **The controls**: `contents/fluids_demo.rhai`.
