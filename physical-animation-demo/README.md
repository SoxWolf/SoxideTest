# Physical animation demo

A small Soxide project to try characters with a body: in the square of a
village stand a person, a dog and a spider that follow their animation with muscles, take a step when they are
pushed, fall when it is too much, and get up again. Nobody animated any of
that: it comes out of the physics, and works the same on two, four or eight
legs.

It needs an engine that has `PhysicalBody` and is opened with the engine's
editor. From the engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/physical-animation-demo/physical-animation-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `physical-animation-demo.soxproj` as well.
Press **F5** to play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `1` `2` `3` | choose the person, the dog or the spider |
| `Space` | push it away from the camera |
| `Shift` + `Space` | push it hard |
| `H` | strike an arm or a leg |
| `B` | throw a crate at it |
| `L` | make it limp, and give it its muscles back |
| `R` | put everything back |
| arrows | turn and raise the camera |

The line at the top left says what the chosen one is doing: `animated`,
`balancing`, `falling`, `down`, `getting_up` or `limp`.

## What to change

- **How each one behaves**: select it and open **PhysicalBody** in the
  Inspector: strength, how much help it gets to stay up, how many steps it
  tries before it falls, whether it gets up.
- **How hard it is pushed**: `PUSH`, `HARD_PUSH` and `THROW_SPEED` at the top
  of `contents/creatures.rhai`.
- **Another creature**: any skinned mesh takes a `physical_body` in the scene.
  Its legs are the chains of bones that end on the ground.

The creatures are written by `tools/make_creatures.py`: bones, and flesh
around them, as numbers. The person is made from the data of
[MakeHuman](http://www.makehumancommunity.org), see `CREDITS.md`. The square
and the scene are written by `tools/make_square.py`, with the shared pieces of
`../tools/demo_kit`. Running them again writes over what was changed in the
editor.

## Tests

`soxide-editor test physical-animation-demo` pushes all three and checks that
they stay up. With `--update-screenshots` it also takes the pictures in
`tests/screenshots`.
