# 2D physics demo

A small Soxide project to try 2D bodies, slopes and triggers, in a mountain
valley at sunset: a hill to walk over, crates to push, the door of an old tower
that a crate keeps open, a raft past a water mill, a lift, a seesaw, and a
basket to throw balls into.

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
| `F` | throw a ball | it bounces, rolls down the hill, pushes the crates, floats in the river |
| `E` | dig | the tile under the feet goes; what lay on it falls |
| `G` | turn gravity over | crates and balls rise; the hero has a gravity of its own |
| `R` | start over | |

Push a crate onto the brass plate: the door stays open. The raft crosses the
river, the lift goes up to the basket.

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
| `contents/level.soxtilemap` | the ground, the grass on it, and what digging uncovers |
| `contents/valley.soxtilemap` | the backdrop: seven layers that follow the camera more or less (`parallax`) |
| `contents/entities/` | crate, ball, coin |
| `contents/demo.rhai` | the hero, the camera and the keys |
| `contents/logic/` | one short script for each thing that does something |
| `contents/hud.soxui` | what the screen says |
| `contents/as_painted.cube` | a color filter: the screen shows the pictures in their own colors |
| `tests/playground.rhai` | tests: `soxide-editor test physics-2d-demo` |
| `tests/look.rhai` | takes pictures of every place |

## How the pictures are made

`python3 tools/make_demo.py` (needs numpy and Pillow) paints every picture and
writes the tilemaps, the entities and the scene, in about a minute. It writes
over what was changed in the editor; `--scene` leaves the pictures alone. All of
it is drawn by these scripts, nothing comes from elsewhere.

| File | What it does |
|---|---|
| `tools/level.py` | the shape of the ground |
| `tools/scene.py` | what stands where |
| `tools/painting/` | the brushes, and one file each for the backdrop, the ground, the things, the scenery and the hero |

A tile is painted for the cells around it, so light, grass and edges go on from
one to the next. For new ground in the editor, use the autotiles `ground` and
`masonry`.
