# Weather demo

A small Soxide project to try the weather: a square with a shelter, a house,
two equal fires (one under the roof, one in the open), a flag, grass and
trees. The scene plays a forecast by itself: clouds, rain, a storm, sun, snow,
fog.

It needs an engine with the module `weather`. It is opened with the engine's
editor. From the engine's folder:

```sh
cargo run -p soxide-editor -- ../SoxideTest/weather-demo/weather-demo.soxproj
```

The path above assumes that `Soxide` and `SoxideTest` sit side by side.
The editor's launcher can open `weather-demo.soxproj` as well. Press **F5**
to play and **Shift+F5** to stop.

| Key | What it does |
|---|---|
| `1` ... `9` | Clear, Cloudy, Overcast, Drizzle, Rain, Storm, Snow, Blizzard, Fog |
| `0` | back to the forecast |
| `W` `A` `S` `D`, `Q` `E` | fly, down and up |
| `Shift` (hold) | faster |
| Arrows, or the right mouse button | look |
| `Z` / `C` | move the sun |
| `F` | light both fires again |
| `P` | hide the panel |
| `R` | start over |

## What to look at

- The ground gets darker, then puddles form with rings of drops. It dries
  once the rain is over. Under the roof it stays dry, and no drop falls there.
- Snow covers what faces up, then thaws.
- A storm puts out the fire in the open, not the one under the roof.
- With `2` the shadows of the clouds pass over the square.
- With `6` lightning lights up the square (press `Z` until it is dark). The
  thunder comes after the flash.
- The rain sounds muffled under the roof.

## What to change

All of it is text. The weather is the entity `weather` in
`contents/scenes/square.soxscene`, also in the Inspector: the forecast, how
fast the ground gets wet and dries, the share of puddles. A weather of your
own is `Custom((rain: 0.3, wind: 12.0, clouds: 0.9))` in the forecast, or
`set_weather(#{rain: 0.3, wind: 12.0}, 5.0)` in a script. The sounds follow
the parameters `weather_rain` and `weather_wind` in `contents/weather.soxmix`;
`tools/make_sounds.py` makes the sounds themselves.
