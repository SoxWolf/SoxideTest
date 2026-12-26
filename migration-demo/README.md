# Migration demo

A small Soxide project to try thousands of animated characters at once: more
than 3,000 gnus and zebras that ford a river on a dry plain. Those near the
camera have a pose of their own; all the others are drawn together, in a few
draws, and cost next to nothing to animate.

It needs an engine that has the module `crowd-animation` and is opened with the
engine's editor. From the engine's folder:

```sh
cargo run --release -p soxide-editor -- ../SoxideTest/migration-demo/migration-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `migration-demo.soxproj` as well. Press **F5** to
play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `1`, `2` | they walk, they gallop |
| `K` | a crowd, or every animal on its own: compare the frames a second |
| `C` | next view: the ford, in the water, one of them, from above |
| arrows | around the ford, higher and lower |

At the top one reads how many animals there are and the frames a second.

## What to change

- **How many animals**: `LANES` and `GAP` in `contents/migration.rhai`.
- **From how far they are a crowd**: `NEAR` there, and `crowd_animation` in
  `contents/entities/*.soxentity`.
- **How much of each is drawn from afar**: `lods` in `contents/meshes/*.soxmesh`.
- **Their way**: `way` in `contents/migration.rhai`. Their steps carry them
  (`root_motion`), the script only turns them.
- **The place and the animals**: `tools/make_plain.py`, with the shared pieces
  of `../tools/demo_kit` (`grazers.py`, `savanna.py`). Running it again writes
  over what was changed in the editor.

## Tests and pictures

`soxide-editor test migration-demo` checks their pace, as a crowd and one by
one. With `--update-screenshots` it takes the pictures, in `tests/screenshots`.
Everything in it was made for this project.
