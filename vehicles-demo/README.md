# Vehicles demo

A small Soxide project to try cars and other vehicles: a paddock with a red
car, a kart, a buggy and a truck that pulls a trailer, a track of about 600 m
around it on which a white car drives by itself, and hills in between.

It needs an engine with the plugin `vehicles`. It is opened with the engine's
editor. From the engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/vehicles-demo/vehicles-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `vehicles-demo.soxproj` as well. Press **F5**
to play and **Shift+F5** to stop.

| Key | On foot | Driving |
|---|---|---|
| `W` `S` | walk | accelerate; brake, then reverse |
| `A` `D` | walk | steer |
| `Space` | jump | handbrake |
| `E` | get in the vehicle next to you | get out |
| `R` | | back on its wheels |
| Arrows, or the right mouse button | look | look |
| `T` | start over | start over |

A gamepad works too: left stick, triggers for throttle and brake, `A` for the
handbrake, `Y` to get in and out, right stick to look.

## What to try

- In the paddock: the pile of crates, the cones, the sleepers and the kerb for
  the suspension, the ramp, and the sheet of ice, where the handbrake turns
  the car around.
- The buggy on the bumpy ground north-west of the paddock.
- The truck with its trailer, forwards and backwards.
- The white car will get in your way. It can be driven as well.

## Changing it

Every vehicle is one text file in `contents/entities/`: engine, gears, springs
and tires are a few named numbers. Select a vehicle in the editor to see its
wheels, how far they travel and what each one carries.

`tools/make_track.py` (numpy, Pillow) writes the meshes, the land and the
scene. It leaves the files in `contents/entities/` alone once they exist.

`tests/driving.rhai` drives all of them, `tests/laps.rhai` watches the white car:

```sh
cargo run -p soxide-editor -- test ../SoxideTest/vehicles-demo
```

The first run takes its own reference pictures: they differ from one graphics
card to another, so they are not in the repository.
