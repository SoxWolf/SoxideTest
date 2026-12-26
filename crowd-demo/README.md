# Crowd demo

A small Soxide project to try a crowd that finds its way together: 300 sheep
that go from one meadow to the other through a mountain village. Three lanes
lead through it, each with a gate. When too many of them push at one gate, those
behind take another lane.

It needs an engine that has the modules `navigation` and `crowds` and is opened
with the engine's editor. From the engine's folder:

```sh
cargo run --release -p soxide-editor -- ../SoxideTest/crowd-demo/crowd-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `crowd-demo.soxproj` as well. Press **F5** to
play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `1` | the flock goes to the other meadow |
| `2` | it goes to the fountain in the square |
| `G`, `H`, `J` | open or shut the main, the north and the south gate |
| `V` | the flock looks for ways around its own crowds, or not |
| `C` | next view: the village, the main gate, a sheep, the square, from above |
| arrows | around the village, higher and lower |

At the top one reads how many went through each gate. In the tests 155 of 300
take the main gate, and 234 when they do not mind crowds (`V`).

## What to change

- **How many sheep**: `FLOCK` in `tools/make_alp.py` and in
  `contents/crowd_demo.rhai`.
- **How they walk**: the `character_mover` and `nav_agent` of a sheep; how much
  room they want: its `avoidance`.
- **Where they go**: `nav_goal_pos` in `contents/crowd_demo.rhai`.
- **The gates**: `nav_obstacle` on a leaf cuts it out of the map wherever the
  script swings it.
- **Their gait**: `contents/animations/sheep.soxanimgraph`, by speed.
- **The place**: the village, the sheep and the scene are written by
  `tools/make_alp.py`, with the shared pieces of `../tools/demo_kit`. Running it
  again writes over what was changed in the editor.

## Tests and pictures

`soxide-editor test crowd-demo` checks that the flock arrives, spreads over the
lanes, and goes around a shut gate. With `--update-screenshots` it takes the
pictures, in `tests/screenshots`. The photographs of wood are in the public
domain: their authors are in `../weather-demo/CREDITS.md`.
