# Motion demo

A small Soxide project to try movements made by a neural network: a man and a
woman run errands in a village square. They were given one walk and four still
poses: sitting, looking through a crate of apples, reaching for a lantern,
warming their hands. Every start, turn and stop, sitting down and getting up
is made while they go, by NVIDIA's network MotionBricks.

**It needs a file that is not here**, because it is too large for GitHub:
`contents/motionbricks.onnx` (302 MB). Either copy the one you were given, or
write it yourself, see below. Without it the demo runs too, but the poses are
only blended, as with the key `N`.

It needs an engine that has the module `neural-networks` with `MotionMaker`,
and is opened with the engine's editor. From the engine's folder:

```sh
cargo run --release -p soxide-editor -- ../SoxideTest/motion-demo/motion-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `motion-demo.soxproj` as well. Press **F5** to
play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `W` `A` `S` `D` | walk that way |
| `1` `2` `3` `4` | sit on the bench, look through the apples, reach for the lantern, warm the hands |
| Tab | lead the other one |
| `N` | with the network, or without: then the feet slide |
| `T` | both by themselves; so they do after eight seconds without a key |
| arrows, or the right mouse button | look around |
| `Z` `X` | closer, farther |
| `R` | start over |

## What to change

- **The errands**: `ERRANDS` in `contents/errands.rhai` says which clip, where
  and which way they look. Any pose will do: add a clip to the mesh and a line
  there.
- **The poses**: written by `../tools/demo_kit/errands.py`; then run
  `tools/make_people.py`.
- **The place**: written by `tools/make_square.py`, with the shared pieces of
  `../tools/demo_kit`. Running it again writes over what was changed in the
  editor.

## Writing the network's file

`tools/convert_network.py` writes it from NVIDIA's own files. It says what it
needs in its first lines. The ONNX file that NVIDIA offers does not fit.

The network is licensed by NVIDIA Corporation under the
[NVIDIA Open Model Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-agreement/).
Read it before a game ships the file.

## Tests and pictures

`soxide-editor test motion-demo` checks that both get their errands done, that
the player can send and walk the man, and that all goes on without the
network. With `--update-screenshots` it takes the pictures, in
`tests/screenshots`.
