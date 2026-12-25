# Robot demo

A small Soxide project to try neural networks: a robot dog and a Highland cow
that walk with their own muscles. Nothing holds them up and no animation moves
them from place to place. Each has practiced alone in the engine until a small
network knew how to keep it on its feet, over planks, loose slabs, a bridge and
a heap of cobbles.

It needs an engine that has the module `neural-networks` and is opened with the
engine's editor. From the engine's folder:

```sh
cargo run --release -p soxide-editor -- ../SoxideTest/robot-demo/robot-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `robot-demo.soxproj` as well. Press **F5** to
play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `W` `A` `S` `D` | walk that way, faster with Shift |
| `1`, `2` | lead the robot, or the cow |
| `T` | follow the course alone; it also does after six seconds without a key |
| Space | a shove from the side |
| left mouse button | throw a ball at the one you lead |
| `N` | with what it has learned, or by the engine's rules alone: then it falls more when you shove it, and keeps its speed less well |
| `M` | twelve more robots come, or go |
| arrows, or the right mouse button | look around |
| `Z` `X` | closer, farther |
| `R` | start over |

## Teaching it

`contents/robot.soxbrain` says how the robot walks and what it goes through
while it learns; `robot.onnx` next to it is what it has learned. Change
something, then press **Train** in the file's tab, or:

```sh
cargo run --release -p soxide-editor -- train ../SoxideTest/robot-demo robot.soxbrain
```

The network of the demo was trained on another computer, so the first time
press **Start over** (or add `--again`): it learns from nothing, in under an
hour. After that you can stop when you like and go on another day. Things to try: `shoves` for a robot that is harder to knock over, `bumps`
for rougher ground, `look` for a walk closer to the animation.

## What to change

- **The course**: the points `COURSE` and `MEADOW` in
  `contents/robot_demo.rhai`.
- **The robot**: its mesh and clips are written by `../tools/demo_kit/robot.py`.
  With other proportions it has to learn again.
- **The place**: written by `tools/make_yard.py`, with the shared pieces of
  `../tools/demo_kit`. Running it again writes over what was changed in the
  editor.

## Tests and pictures

`soxide-editor test robot-demo` checks that the robot gets round the course,
takes a shove and walks by the rules alone, and that the cow walks. With
`--update-screenshots` it takes the pictures, in `tests/screenshots`.
