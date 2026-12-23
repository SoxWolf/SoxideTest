# Fluids demo

A small Soxide project to try liquids, fire and smoke: a basin with a gate,
a tap and a drain; a stack of crates, a fence and dry grass that burn; a hose
to put them out; a house with two rooms that fill with smoke.

It needs an engine with `LiquidVolume`, `Flammable` and `GasVolume`. It is opened with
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
| `C` | look into the house, and back |
| `H` | light the crates in the house |
| `O` | door between the two rooms |
| `U` | hatch in the roof |
| `N` | smoke machine (white smoke) |
| `R` | start over |

In the house the air is simulated. Light the crates with the door shut: the
smoke gathers under the ceiling and comes out at the front, over the lintel.
Open the door and it goes through to the other room; open the hatch and it
leaves through the roof. Outside the house, smoke is made of particles, which
cost much less but go through things.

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
- **Finer or cheaper smoke**: `cell` of `house air`. Half the cell takes
  eight times the time and memory; a wall thinner than a cell can leak.
- **How dark the smoke is, and how long it stays**: `thickness` and `fade` of
  `house air`.
- **The smoke machine**: `smoke` (dark), `vapour` (white), `heat` and `speed`
  of `smoke machine nozzle`.
- **The controls**: `contents/fluids_demo.rhai`.
