# Scrapyard demo

A small Soxide project to try the 3D physics: a crane lifts iron with its
magnet and drops it in a chute, two conveyor belts carry it back to the heap.
Around it stand cars and drums that dent, tarps that tear in the wind of a fan,
rubber ducks and jelly bears, and a machine in which things weigh nothing.

It needs an engine that has the modules `force-fields`, `soft-objects`,
`dents`, `soft-bodies` and `destruction`, and is opened with the engine's
editor. From the engine's folder:

```sh
cargo run --release -p soxide-editor -- ../SoxideTest/scrapyard-demo/scrapyard-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `scrapyard-demo.soxproj` as well. Press **F5**
to play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| left mouse button | throws a steel ball of 22 kg where you look |
| `G` | a blast where you look |
| `C` | cuts the tarps across the middle of the picture |
| `J` | a lorry load of 200 pieces, up to 6000 |
| `V` | the separator: things float, whirl, weigh again |
| `F`, `B` | fan and belts on or off |
| arrows, `I`, `K` | steer the crane, raise and lower the magnet |
| Space | the magnet on or off |
| `O` | the crane works alone again |
| `1` to `6` | the yard, belts, crane, separator, tarps and toys, cars |
| `W` `A` `S` `D`, `Q` `E` | fly, faster with Shift |
| right mouse button | look around |
| `R` | start over |

## What to change

- **The magnet**: `magnet` of the entity of that name, its `strength` in
  newtons and its `reach`.
- **The separator**: the `force_field` of `floating` (a planet: things fall
  toward its middle), `drift` and `whirlwind`.
- **Belts**: the `conveyor` of `belt 1` and `belt 2`. The ribs you see run are
  the shader `contents/shaders/belt.soxshader`.
- **How things break**: `dents` of the cars and drums, `tears_at` of the tarps,
  `stiffness`, `wobble` and `clay` of ducks and bears.
- **The place**: machines and scene are written by `tools/make_scrapyard.py`,
  with the shared pieces of `../tools/demo_kit`. Running it again writes over
  what was changed in the editor.

## Tests and pictures

`soxide-editor test scrapyard-demo` checks crane, belts, separator, dents and
tears. With `--update-screenshots` it takes the pictures, in
`tests/screenshots`. The photographs of wood are in the public domain: their
authors are in `../weather-demo/CREDITS.md`.
