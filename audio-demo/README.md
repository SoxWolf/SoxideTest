# Audio demo

A small Soxide project to try the audio tools: an old stone hall that rings, a
timber room with a radio, a door between them, a generator outside, and music
that follows how dangerous it gets.

It needs an engine with the modules `audio-mixer`, `sound-events`,
`spatial-audio` and `adaptive-music`. It is opened with the engine's editor.
From the engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/audio-demo/audio-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `audio-demo.soxproj` as well. Press **F5**
to play and **Shift+F5** to stop.

| Key | What it does | What to listen for |
|---|---|---|
| `W` `A` `S` `D`, `Shift` runs | walk | the steps change on grass, stone and wood; the wind goes dull indoors |
| Arrows, or the right mouse button | look | where the drips, the radio and the generator are |
| `O` | door between hall and room | the radio comes through the opening, not through the wall |
| `Space` | shoot | dry outside, long in the hall, short in the room |
| `1` `2` `3` `4` | danger | the music changes on the bar, then gains drums and a lead |
| `K` | treasure | a chime in time with the music |
| `M` | loudspeakers | the music steps back while the voice speaks |
| `X` | head under water | everything goes dull |
| `B` | 150 bells at once | 64 are played, the nearest ones; nothing crackles |
| `H` | headphones | with headphones on: front, back and height |
| `R` | start over | |

## In the editor

- **Audio** (Window menu) shows what plays, how loud, on which bus, and what
  it costs. Keep it open while you play.
- **`contents/demo.soxmix`**, double-click: the mixer. Faders, mute, solo and
  effects are heard at once, also while the game runs. The page
  *Game values* has the parameters, switches and states.
- **`contents/sfx/*.soxsound`**: sound events. The play button on top tries
  them without starting the game. `step` picks by the ground, `drips` repeats
  by itself, `shot` never sounds the same twice in a row.
- **`contents/music/score.soxmusic`**: the music. Press play, then the names
  of the segments, or move the `danger` slider.
- **`hall air`, `room air`** and **`doorway`, `hall entrance`, `room window`**
  in the Scene panel: the rooms and the openings between them. Change how long
  the echo lasts, or how much gets through the walls.
- **The controls**: `contents/audio_demo.rhai`.
- **What is compiled in**: Project Settings, Plugins.

All sounds are made by `tools/make_sounds.py` (Python, numpy and ffmpeg), so
they are free to use.

The hall, the room and the scene are written by `tools/make_hall.py`, with the
shared pieces of `../tools/demo_kit`. Running it again writes over what was
changed in the editor.

## Pictures

`soxide-editor test audio-demo --update-screenshots` takes them, in
`tests/screenshots`. The photographs of plaster and wood are in the public
domain: their authors are in `../weather-demo/CREDITS.md`.
