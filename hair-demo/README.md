# Hair demo

A small Soxide project to try hair of single strands: on a windy pasture stand
a girl with four hairstyles, a horse with mane, tail and long hair over its
hooves, and a Highland cow in a coat of 150,000 strands. All of it is grown
from short text files, swings with whoever wears it, and blows in the wind.

It needs an engine that has the module `strand-hair` and is opened with the
engine's editor. From the engine's folder:

```sh
cargo run --release -p soxide-editor -- ../SoxideTest/hair-demo/hair-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `hair-demo.soxproj` as well. Press **F5** to
play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `1` `2` `3` | the girl, the horse, the cow |
| `H` | the girl's next hairstyle: loose, ringlets, pony tail, bob |
| `V` | wind: calm, breeze, storm |
| `G` | the horse gallops around its ring, or stops |
| `B` | hair and coats off or on, to see what is underneath |
| left, right, up, down | around, higher and lower |
| `W` `S` | closer, farther |

## What to change

- **A hairstyle**: the files in `contents/hair`. Double-click one in the
  editor: what you change shows at once in the scene. `length`, `strands`,
  `curl` and `locks` do the most; `combs` turn the hair aside around a place,
  for a parting or a fringe, or to leave a muzzle bare.
- **Its color**: `contents/materials/hair *.soxmaterial`.
- **Who wears what**: the `hair` of `girl`, `horse` and `cow` in the scene.
- **How fine it is drawn**: "Hair" in the project settings, or the quality
  level.
- **The place**: animals, girl and scene are written by
  `tools/make_pasture.py`, with the shared pieces of `../tools/demo_kit`.
  Running it again writes over what was changed in the editor, but not over the
  hairstyles.

## Tests and pictures

`soxide-editor test hair-demo` checks the keys and the horse on its ring. With
`--update-screenshots` it takes the pictures, in `tests/screenshots`. Where the
girl comes from is in [CREDITS.md](CREDITS.md).
