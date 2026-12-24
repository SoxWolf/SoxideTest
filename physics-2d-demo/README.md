# 2D physics demo

A small Soxide project to try 2D bodies, slopes and triggers: a hill to walk
over, crates to push, a door that a crate keeps open, a ferry and a lift, a
seesaw, and a basket to throw balls into.

It needs an engine with the module `physics-2d`. It is opened with the engine's
editor. From the engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/physics-2d-demo/physics-2d-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `physics-2d-demo.soxproj` as well. Press **F5**
to play and **Shift+F5** to stop.

| Key | What it does | What to look at |
|---|---|---|
| `A` `D` or arrows | walk | up and down the hill without a hop, at any frame rate |
| `Space` | jump | through the planks from below |
| `S` | drop | through the planks from above |
| `F` | throw a ball | it bounces, rolls down the hill, pushes the crates |
| `E` | dig | the tile under the feet goes; what lay on it falls |
| `G` | turn gravity over | crates and balls rise; the hero has a gravity of its own |
| `R` | start over | |

Push a crate onto the yellow button: the door stays open. The ferry crosses
the lava, the lift goes up to the basket.

## In the editor

- Select the **hero**, a **crate** or the **button**: the green outline is what
  others bump into, the blue one is a trigger.
- **`contents/tiles.soxtileset`**, double-click: *Slope up* and *Slope down*
  paint slopes over the picture. A tile's exact heights are on the left.
- **ferry** and **lift** in the Inspector: the script `shuttle.rhai` has where
  they go and how fast.
- **Collider 2D** in the Inspector: change the shape while the game runs.

## The files

| File | What it is |
|---|---|
| `contents/scenes/playground.soxscene` | everything in the level |
| `contents/level.soxtilemap` | the ground |
| `contents/entities/` | crate, ball, coin |
| `contents/demo.rhai` | the hero, the camera and the keys |
| `contents/logic/` | one short script for each thing that does something |
| `tests/playground.rhai` | tests: `soxide-editor test physics-2d-demo` |
| `tools/make_pictures.py` | draws the two pictures |
