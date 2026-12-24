# Vehicles demo

A small Soxide project to try cars and other vehicles, on the day of the
"Coppa Soxide" in a valley full of trees: a paddock with a red coupe of the
sixties, a kart, a buggy and a farm truck that pulls a trailer of hay; a track
of about 600 m around it, on which a white car drives by itself; a workshop
and a village beside it.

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

- In the paddock: the pile of crates, the cones, the sleepers and the stone
  platform for the suspension, the ramp, and the wet skid pan, where the
  handbrake turns the car around.
- The bales of hay on the outside of the bends: they give way.
- The buggy on the bumpy ground north-west of the paddock.
- The truck with its trailer, forwards and backwards.
- The white car will get in your way. It can be driven as well.

## Changing it

Every vehicle is one text file in `contents/entities/`: engine, gears, springs
and tires are a few named numbers. Select a vehicle in the editor to see its
wheels, how far they travel and what each one carries.

The scripts in `tools/` (numpy, Pillow) write the rest, with the help of the
modules in [`../tools/demo_kit`](../tools/demo_kit):

- `make_track.py` writes the vehicles, the land, the road, the buildings, the
  plants and the scene. With `--scene` it leaves the textures as they are,
  which is faster.
- `make_people.py <folder>` writes the driver and the mechanic. The folder
  holds the data of MakeHuman, see [CREDITS.md](CREDITS.md).

`tests/driving.rhai` drives all of them, `tests/laps.rhai` watches the white
car, `tests/look.rhai` takes the pictures:

```sh
cargo run -p soxide-editor -- test ../SoxideTest/vehicles-demo
```

The first run takes its own reference pictures: they differ from one graphics
card to another, so they are not in the repository.
