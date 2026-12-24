# Materials demo

A small Soxide project to see the materials that answer light in their own
way: varnished paint, skin, hair and glass. Three stands in an old workshop
turned into a flat, and a key that shows the same things with plain materials.

1. **Paint**: an electric guitar with metal flakes under a clear varnish.
2. **Skin and hair**: a portrait by the window, with a lamp that goes round
   the head.
3. **Glass**: a bottle, a glass of wine, a tumbler, a crystal ball, a diamond
   and a frosted candle holder on a table against the light.

It is opened with the engine's editor. From the engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/materials-demo/materials-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `materials-demo.soxproj` as well. Press **F5**
to play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `1` `2` `3` | paint, skin and hair, glass |
| `M` | the new materials, or plain ones |
| `Z` `C` (hold) | turn the lamp round the head |
| Arrows, or the right mouse button | look from another side |
| `W` `S`, or the mouse wheel | closer, farther |
| `Space` | stop and start the lamp |
| `P` | hide or show the panel |

## What to look at

- **Paint**: the lamp in the varnish over the duller blue below. Come close to
  see the flakes glitter one by one.
- **Skin**: the ear glows red when the lamp is behind it, and the edges of
  shadows are soft. With `M` the ear is dark and the skin looks like clay.
- **Hair**: highlights run across the strands, and the hair lights up at the
  rim when the lamp is behind.
- **Glass**: the crystal ball shows the window upside down, the frosted cup
  blurs its candle, the wine and the bottle tint what is behind them.

## What to change

- **The materials**: `contents/materials/new/`, a few lines of text each. In
  the editor, double-click one in the Assets panel; with the game running,
  Save shows at once.
- **The controls**: `contents/materials_demo.rhai`.
- **The scene, the flat and what stands in it**: `tools/make_loft.py`
  (Python, numpy and Pillow) writes them out of the parts in
  `../tools/demo_kit/`, and with that undoes what was changed in the scene by
  hand. `CREDITS.md` says where the furniture, the person and the photographed
  surfaces come from.
- **Pictures of every stand**: `soxide-editor test materials-demo` takes them
  (`tests/look.rhai`). The first run on a computer makes its references.
