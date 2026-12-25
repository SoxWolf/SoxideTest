# Languages demo

A market stall in English, Italian, Japanese, Arabic and Hindi: translated
texts, fonts for every writing, a list that scrolls, rounded corners,
animations, and text in the 3D world.

It needs an engine with the modules `localization` ("Languages") and
`world-text` ("3D text"). It is opened with the engine's editor. From the
engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/languages-demo/languages-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side. Press
**F5** to play and **Shift+F5** to stop.

| Do | See |
|---|---|
| Click a language at the top | everything changes, the signs in the world too; in Arabic the whole UI is mirrored |
| Mouse wheel over the list, or Tab | the list scrolls, cut at its rounded edges |
| Click **Buy** | the plural follows the language ("1 moneta", "2 monete"), a message comes and goes, "-2" rises from the counter |

## What to open in the editor

| File | What it is |
|---|---|
| `languages/it.soxlang` | the table of the Italian texts beside the English ones; change one during Play |
| `ui/shop.soxui` | the UI, drawn by the game itself; the hidden node `row` is the model of every line of the list |
| `shop.rhai` | fills the list and sells |
| `scenes/market.soxscene` | the 3D texts are `sign`, `floor writing` and the names of the people |

`soxide-editor test ../SoxideTest/languages-demo` runs the tests in `tests/`.

Fonts: Noto, SIL Open Font License (`contents/fonts/OFL.txt`). The Japanese one
holds only the characters of this demo.
