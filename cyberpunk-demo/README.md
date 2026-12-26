# Cyberpunk district

One rainy night with nearly everything the engine can do switched on at once:
two city blocks, an avenue, a plaza, 420 people, 26 cars, 72 flying ones. It is
there to look at, and to find out what is slow, or breaks, when it all runs
together.

The city is black and gold: amber smog, houses of black stone folded into
facets, pale palaces with cut arches, hexagons and triangles everywhere, a
vault of brass over the plaza. The style is inspired by the "cyber-renaissance"
of the science fiction of the early 2010s; every shape, picture and name in it
is made for this demo.

Open it with the engine's editor. From the engine's folder:

```sh
cargo run --release -p soxide-editor -- ../SoxideTest/cyberpunk-demo/cyberpunk-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side. Press
**F5** to play and **Shift+F5** to stop. A card with ray tracing is what it is
made for.

| Key | What it does |
|---|---|
| `1` to `8` | views: avenue, plaza, alley, street level, from above, among the flying cars, basin, windows of the shops |
| `9` | a flight through the district |
| `0` | walk: `W` `A` `S` `D`, Shift, Space; right mouse button to look, `E` gets into a car and out |
| left mouse button | a shot; machines, planters and crates break |
| `G` | a blast |
| `T` | storm with lightning, or plain rain |
| `F1` to `F9` | one technology each, on or off |
| `M` | **measures what each of them costs** |
| `H` | hides the texts |

## What each of them costs

Go to a view and press `M`. For the next minute leave the camera alone: the
game measures the picture with everything on, then with one technology off
after the other, and shows how many milliseconds each takes. The same table
goes to the console, to copy from there. V-sync and dynamic resolution are off
meanwhile.

That table is mostly about the graphics card. For the processor, open the
profiler next to the running game: `cargo run --release -p soxide-insights`.
Without pictures, on four slow cores, a frame took 23 ms: about 6 ms bodies,
cloth and ropes, 14 ms the 420 people (walking, paths, avoidance; spread over
the cores), 2 ms the script of the traffic.

## What is in it

| Technology | Where |
|---|---|
| Ray-traced shadows, reflections, light that bounces | everywhere; the puddles above all |
| Lamps by the hundred, drawn by rays (`stochastic_lights`) | signs, shop windows, lamps, lanterns, headlights |
| Rectangular lights | each sign and screen lights the street with its own size |
| Detail piece by piece (`virtual_geometry`) | houses, towers, the vault over the plaza and the gate at the end of the avenue |
| Custom shaders | rooms behind every window, screens, holograms, shafts of light |
| Crowds: paths, avoidance, shared animation | `logic/crowd.rhai` |
| Cars with engine, tyres and springs | `logic/traffic.rhai`; you can take any of them |
| Flying agents | delivery drones over the avenue, carps of light over the plaza |
| A neural network that walks | the robot dog on the plaza, from `robot-demo` |
| Strand hair | the heroine |
| Weather | rain, puddles, thunder, lightning |
| Smoke and vapour, fire, liquid | the alley: grate, pots, burning drum, burst pipe |
| Cloth and ropes | banners on the bridge, lanterns of six panes on cables |
| Breaking things, chips | whatever you shoot at |
| Water | the basin |
| Sound events, buses, music that follows | the drums get harder when you shoot |

## What to change

- **The place**: `tools/make_district.py` writes it. Streets and houses are in
  `tools/district.py`, what stands on the pavements in `tools/furniture.py`,
  people and traffic in `tools/life.py`, smoke, water and cloth in
  `tools/wonders.py`, materials and signs in `tools/looks.py`. The meshes come
  from `../tools/demo_kit` (`palaces`, `city`, `street`, `cybercars`,
  `citizens`), stone and metal from `gilded`, signs and posters from
  `signage`. Running it again writes over what was changed in the editor.
- **The colors**: `GLOW`, `SURFACED` and `PLAIN` in `tools/looks.py`; the smog
  is `fog_color` in `cyberpunk-demo.soxproj`.
- **How many**: `people` on the entity `crowd`, `cars` on `traffic`, `flyers`
  on `air traffic`, in the Inspector.
- **The people**: `tools/make_people.py`; **music and sounds**:
  `tools/make_sounds.py`.

## Tests

`soxide-editor test cyberpunk-demo district` checks without pictures that all
of it lives: nobody walks on the road, the cars get around, things break. The
others take pictures, which needs a graphics card or a lot of patience.
