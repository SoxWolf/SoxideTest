# Ray tracing demo

A small Soxide project to see the ray traced light, with a key for each
effect so that the same view can be compared with and without it. Three
scenes:

1. **Hall**: a long arcade that only the sun lights. The light that comes in
   between the pillars and through the cut-out stars bounces off the floor,
   the coloured cloths and the ceiling.
2. **Market**: a street at night under 2,094 lamps, each one casting
   shadows. The strings sway, the swarms circle, the wet street mirrors them.
3. **Studio**: clay, steel, porcelain, gold and mirror between four lights
   with a surface: a softbox, two neon tubes and a strip.

It needs a graphics card with ray tracing (Vulkan ray query or DirectX 12
DXR 1.1). Without one it opens, but the keys below change nothing.

It is opened with the engine's editor. From the engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/ray-tracing-demo/ray-tracing-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `ray-tracing-demo.soxproj` as well. Press
**F5** to play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `1` `2` `3` | hall, market, studio |
| `G` | global illumination |
| `B` | light that bounces more than once (waits for `G`) |
| `H` | ray traced shadows |
| `R` | ray traced reflections |
| `L` | light picked by sampling: the cost no longer grows with the lamps (waits for `H`) |
| `T` | all of them on, or all off |
| `N` | rays by need: many where the light is noisy, few where it is clean |
| `V` | show how many rays each pixel gets: blue a quarter of a ray per frame, green one, yellow four, red sixteen |
| `P` | hide or show the panel |
| `W` `A` `S` `D`, `Q` `E` | fly, down and up |
| `Shift` (hold) | faster |
| Arrows, or the right mouse button | look |
| `Z` `C` (hold) | move the sun in the hall, the softbox in the studio |
| `Space` | stop and start what moves by itself |

The keys change the running game only: Stop puts the project's own settings
back.

## What to look at

- **Hall**: `G` off leaves flat, shadowless grey where the sun does not
  reach. `B` off darkens the far end, where light only gets after several
  bounces. `R` off turns the big ball into a mirror of the sky alone.
- **Market**: `R` off dries the street. With `H` off the lamps shine through
  counters and roofs; with it on, compare the frames per second with `L` on
  and off.
- **Studio**: `H` softens the shadows of the slats with their distance from
  the wall. `R` off leaves the metal balls black but for the lights.

- **Everywhere**: `N` off gives every pixel the same number of rays. The
  picture stays, the frame takes several times as many (the count is on the
  panel). `V` shows where they go: the edges of soft shadows, the light of
  far lamps, and whatever has just come into view as you fly.

## What to change

- **What is on at the start**: Project Settings, or
  `ray-tracing-demo.soxproj`.
- **Lamps and panels**: select one in the Scene panel; colour, intensity,
  range and size are in the Inspector.
- **How many rays**: Project Settings, *Ray budget*.
- **The controls**: `contents/ray_tracing_demo.rhai`.
- **The scenes themselves**: `tools/make_scenes.py` (Python, numpy and
  Pillow) writes scenes, materials, the ball and the star pattern, and with
  that undoes what was changed by hand.

The pictures and the counts are checked by `tests/rays.rhai`:

```sh
cargo run -p soxide-editor -- test ../SoxideTest/ray-tracing-demo
```
