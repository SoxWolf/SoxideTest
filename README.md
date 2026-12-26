# Voxel World — a Soxide game

A Minecraft-flavoured, infinite, procedurally-generated voxel world built on
the [Soxide](https://github.com/SoxWolf/Soxide) engine (pulled in as a pinned
git dependency — the game tree and the engine tree stay physically disjoint).

The whole game is built in code (`src/lib.rs`); the binary just hands the
assembled `App` to the platform runner, which starts the simulation
un-paused.

## Run it

```sh
cargo run --release
```

**Controls:** `W/A/S/D` walk (gravity + terrain collision), **mouse** look
(`Esc` releases / re-grabs the cursor), **`Q`/`E`** turn and **`R`/`F`** tilt as
a keyboard alternative, `Space` jump, **left-click** carve a block,
**right-click** place one, `F5` save. Chunks stream in/out around you as you
explore; edits re-mesh the affected chunk live and persist to `voxel_world.save`.

Mouse-look uses `CursorGrab::LOCKED_WARP` (per-frame cursor re-centering), which
works even on desktop setups that drop raw mouse-motion events under a cursor
grab.

## Run it in the editor (code + data, like Unreal PIE / Godot)

The game is also a **full-`App` plugin**: the crate builds a `cdylib`
(`sox_plugin!(install_voxel_game)` in `src/lib.rs`) that the editor/runner
`dlopen` and call with the live `&mut App` — the exact same game, inside the
editor.

```sh
# 1) build the plugin cdylib (debug — matches plugins/voxel/voxel.soxplugin)
cargo build
# 2) open the project in the engine editor and press Play
cargo run -p soxide-editor -- /path/to/SoxideTest/voxel_world.soxproj
```

`voxel_world.soxproj` lists `plugins: ["plugins/voxel"]`; that dir's
`voxel.soxplugin` points at `target/debug/libsausage_playground.so`. The
plugin must be built against the **same engine rev + toolchain** as the
editor — the `sox_plugin_abi_version` probe enforces this at load (it's the
`rev` pinned in `Cargo.toml`).

### Plugin won't load ("loaded: 0" in the Plugins tab)

The plugin is loaded by the runner's `load_plugins`; on any failure it logs a
single `WARN` line to the **Console** tab: `plugin in <dir> skipped: <reason>`.
Read that reason — it names the exact cause:

| Console `WARN … skipped:` reason | What it means | Fix |
|---|---|---|
| *(no WARN at all, list empty)* | The project's `plugins: [...]` wasn't read — wrong project opened, or `plugins` is empty. | Open **`voxel_world.soxproj`** (not `sausage_playground.soxproj`); confirm it lists `plugins: ["plugins/voxel"]`. |
| `no .soxplugin manifest in <dir>` | The plugin dir has no manifest. | Confirm `plugins/voxel/voxel.soxplugin` exists. |
| `plugin parse …` | The `.soxplugin` RON is malformed. | Fix the RON syntax. |
| *cannot load / file not found* (dlopen error) | **The cdylib isn't built.** | Run **`build.bat`** — it must print `Plugin dylib PRESENT`. The editor loads `target\debug\sausage_playground.dll`. |
| `ABI mismatch: built against <X>, host is <Y>` | The plugin and the editor were built from **different engine revs or different rustc**. | Rebuild the stale side so both strings match. Build the editor and the plugin on the **same machine + toolchain**, from the engine `rev` pinned in `Cargo.toml`. |
| `exports sox_plugin_build without a version probe` | Corrupt / partial build. | Clean rebuild: `cargo clean` then `build.bat`. |

After fixing, use **Plugins ▸ Reload all** in the editor (no restart needed).

> The full-`App` plugin shares real Rust types across the `dlopen` boundary,
> so it is **only** sound when the editor and the plugin are the same engine
> rev *and* the same `rustc`. If your editor is a prebuilt binary whose
> toolchain you can't match locally, the ABI probe will keep rejecting the
> plugin — in that case run the game standalone with `cargo run --release`
> instead, which has no such constraint.

## What's in it

| System | How |
|--------|-----|
| **Procedural terrain** | deterministic fBm value-noise heightmap, biomes (grass / dirt / stone / sand / snow) + a translucent water plane at sea level |
| **Greedy meshing** | coplanar same-block faces merge into big quads (few triangles per chunk); per-face directional shading (top/side/bottom) |
| **Textures** | a per-block detail atlas registered via `AssetServer::register_texture`, sampled through per-face UVs on every chunk material |
| **Streaming** | chunks load/unload around the player (`chunk_stream_tick`), with hysteresis; unloaded chunk meshes are freed via `AssetServer::remove_mesh` (no leak) |
| **First-person player** | a gravity `CharacterMover` pawn + mouse-look follow camera |
| **Block editing** | raycast → carve / place → mark the chunk dirty → re-mesh |
| **Live creatures** | a `SteerAgent { Wander }` population that streams around the player, materials cached once |
| **Persistence** | edits + seed + player pose saved to a plain-text file, restored on startup |

## Verification

```sh
cargo test --test voxel      # 13 headless tests (no window / GPU)
```

Covers: full-scale generation, greedy-meshing triangle reduction, chunk
streaming load/unload, mesh freeing on unload, block editing, texture atlas +
UVs, gravity landing + walking, creature streaming, and save/load round-trip.

## Engine dependency

Pinned to a `main` revision of `SoxWolf/Soxide` in `Cargo.toml`. CI needs a
PAT with read access to that private repo as the `ENGINE_TOKEN` Actions
secret. Building locally also needs the platform system libs:
`libudev-dev libasound2-dev pkg-config`.

## Also here: the navmesh demo

The repo's earlier navmesh sample lives on as an example plus its authored
assets (`contents/`, `sausage_playground.soxproj`,
`examples/headless_check.rs`). Run its headless check with:

```sh
cargo run --example headless_check
```

## Also here: the water demo

`water-demo/` is a separate project with no Rust code: a raft, floating
crates and sinking stones on the engine's physical water. Open
`water-demo/water-demo.soxproj` in the editor and press Play. See
[water-demo/README.md](water-demo/README.md).

## Also here: the particles demo

`particles-demo/` is a separate project with no Rust code: a campfire, a
nozzle that throws sparks, a raining cloud, a rocket with its smoke trail
and explosions. Open `particles-demo/particles-demo.soxproj` in the editor
and press Play. See [particles-demo/README.md](particles-demo/README.md).

## Also here: the ray tracing demo

`ray-tracing-demo/` is a separate project with no Rust code: a hall lit by
the sun alone, a night market under two thousand lamps and a studio with
lights that have a surface, with a key for each ray traced effect. Open
`ray-tracing-demo/ray-tracing-demo.soxproj` in the editor and press Play.
See [ray-tracing-demo/README.md](ray-tracing-demo/README.md).

## Also here: the audio demo

`audio-demo/` is a separate project with no Rust code: a hall that rings, a
room with a radio behind a door, and music that follows the danger. Open
`audio-demo/audio-demo.soxproj` in the editor and press Play. See
[audio-demo/README.md](audio-demo/README.md).

## Also here: the flight demo

`flight-demo/` is a separate project with no Rust code: gulls, an eagle and
carps that find their way through the arches of an old aqueduct, and another
way when an arch is shut. Open `flight-demo/flight-demo.soxproj` in the editor
and press Play. See [flight-demo/README.md](flight-demo/README.md).

## Also here: the climbing demo

`climbing-demo/` is a separate project with no Rust code: geckos that run over
the walls, the vault and the tower of a cloister in ruins, after butterflies.
Open `climbing-demo/climbing-demo.soxproj` in the editor and press Play. See
[climbing-demo/README.md](climbing-demo/README.md).

## Also here: the crowd demo

`crowd-demo/` is a separate project with no Rust code: 300 sheep that cross a
mountain village over three lanes and spread when one is crowded or shut. Open
`crowd-demo/crowd-demo.soxproj` in the editor and press Play. See
[crowd-demo/README.md](crowd-demo/README.md).

## Also here: the migration demo

`migration-demo/` is a separate project with no Rust code: more than 3,000 gnus
and zebras that ford a river, drawn as one crowd, with a key to animate them
one by one instead. Open `migration-demo/migration-demo.soxproj` in the editor
and press Play. See [migration-demo/README.md](migration-demo/README.md).

## Also here: the cyberpunk district

`cyberpunk-demo/` is a separate project with no Rust code: a rainy night in a
black and golden city with nearly everything the engine can do switched on at once, and a key
that measures what each part costs. Open
`cyberpunk-demo/cyberpunk-demo.soxproj` in the editor and press Play. See
[cyberpunk-demo/README.md](cyberpunk-demo/README.md).

## Also here: the scrapyard demo

`scrapyard-demo/` is a separate project with no Rust code: a crane with a
magnet, conveyor belts, cars that dent, tarps that tear, giant rubber ducks and
a machine without gravity. It shows the 3D physics. Open
`scrapyard-demo/scrapyard-demo.soxproj` in the editor and press Play. See
[scrapyard-demo/README.md](scrapyard-demo/README.md).

## Also here: the siege demo

`siege-demo/` is a separate project with no Rust code: a castle under fire,
whose walls break into stones and thousands of chips that pile up. Open
`siege-demo/siege-demo.soxproj` in the editor and press Play. See
[siege-demo/README.md](siege-demo/README.md).

## Also here: the hair demo

`hair-demo/` is a separate project with no Rust code: a girl with four
hairstyles, a horse with a flying mane and a shaggy Highland cow on a windy
pasture, all in single strands grown from text files. Open
`hair-demo/hair-demo.soxproj` in the editor and press Play. See
[hair-demo/README.md](hair-demo/README.md).

## Also here: the weather demo

`weather-demo/` is a separate project with no Rust code: a square where it
rains, storms, snows and clears up, with puddles, a shelter that stays dry
and the shadows of the clouds. Open `weather-demo/weather-demo.soxproj` in
the editor and press Play. See [weather-demo/README.md](weather-demo/README.md).

## Also here: the materials demo

`materials-demo/` is a separate project with no Rust code: a car in flake
paint, a portrait with skin and hair, and a table of glass, with a key to
compare them with plain materials. Open
`materials-demo/materials-demo.soxproj` in the editor and press Play. See
[materials-demo/README.md](materials-demo/README.md).

## Also here: the vehicles demo

`vehicles-demo/` is a separate project with no Rust code: a race in a valley,
with a coupe, a kart, a buggy and a truck with its trailer to drive, and a
white car that goes around by itself. Open
`vehicles-demo/vehicles-demo.soxproj` in the editor and press Play. See
[vehicles-demo/README.md](vehicles-demo/README.md).

## Also here: the multiplayer demo

`multiplayer-demo/` is a separate project with no Rust code: a match for up
to four players over the network in the court of a castle, with thrown balls,
coins and chat. Open
`multiplayer-demo/multiplayer-demo.soxproj` in the editor and press Play. See
[multiplayer-demo/README.md](multiplayer-demo/README.md).

## Also here: the languages demo

`languages-demo/` is a separate project with no Rust code: a market stall in
English, Italian, Japanese, Arabic and Hindi, with a list that scrolls and
signs in the 3D world. Open `languages-demo/languages-demo.soxproj` in the
editor and press Play. See
[languages-demo/README.md](languages-demo/README.md).

## Also here: the 2D physics demo

`physics-2d-demo/` is a separate project with no Rust code, a mountain valley
at sunset: a hill to walk over, crates to push, a tower door that a crate keeps
open, a raft past a water mill, a lift, a seesaw and a basket for the balls. Open
`physics-2d-demo/physics-2d-demo.soxproj` in the editor and press Play. See
[physics-2d-demo/README.md](physics-2d-demo/README.md).
