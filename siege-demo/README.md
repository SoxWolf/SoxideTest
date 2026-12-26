# Siege demo

A small Soxide project to try rubble: a castle under fire from a great gun.
Every shot tears stones out of the wall and throws up to a thousand chips that
fall, pile up, lie on barrels and chests and are blown away by the next blast.

It needs an engine that has the modules `rubble` and `destruction` and is
opened with the engine's editor. From the engine's folder:

```sh
cargo run --release -p soxide-editor -- ../SoxideTest/siege-demo/siege-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `siege-demo.soxproj` as well. Press **F5** to
play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| left mouse button or Space | the gun fires where you look |
| `F`, held | gravel falls where you look |
| `G` | a powder keg goes off where you look |
| `N` | chips and splinters off or on, to see what they add |
| `1` to `3` | behind the gun, before the wall, at the mason's bin of gravel |
| `W` `A` `S` `D`, `Q` `E` | fly, faster with Shift |
| arrows, or the right mouse button | look around |
| `R` | start over |

The ramparts, the gate, the bin, barrels, chests and trees all break.

## What to change

- **How a wall breaks**: the `breakable` of `rampart 1`, `rampart 2` and
  `gatehouse`: `pieces`, `strength`, and `crumbs`, the chips per piece.
- **How many small pieces there may be**: "Pieces of rubble" in the project
  settings, `rubble_limit` in `siege-demo.soxproj`.
- **Gravel**: the calls of `rubble(...)` in `contents/siege.rhai`.
- **The place**: castle, gun and scene are written by `tools/make_siege.py`,
  with the shared pieces of `../tools/demo_kit`. Running it again writes over
  what was changed in the editor.

## Tests and pictures

`soxide-editor test siege-demo` checks that a shot makes chips and that they
can be switched off. With `--update-screenshots` it takes the pictures, in
`tests/screenshots`. The photographs of wood are in the public domain: their
authors are in `../weather-demo/CREDITS.md`.
