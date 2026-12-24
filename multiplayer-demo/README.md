# Multiplayer demo

A small Soxide project to try a match over the network, in the court of a
castle: one player hosts, up to three join, each in a color of their own.
Throw balls at each other, collect coins, talk. No Rust code, everything is in
three scripts.

It needs an engine with the script functions `net_host` and `net_join`. From
the engine's folder, with `Soxide` and `SoxideTest` side by side:

```sh
cargo run -p soxide-editor -- ../SoxideTest/multiplayer-demo/multiplayer-demo.soxproj
```

## Two players on one computer

1. Open the project in the editor as above and press **F5**. Click into the
   viewport, so that the game gets the keys, then on **Host a match**.
2. In a second terminal, start the game a second time, without the editor:

   ```sh
   cargo run -p soxide-editor -- play ../SoxideTest/multiplayer-demo/multiplayer-demo.soxproj
   ```

   Click on **Join a match**. The address `127.0.0.1:7777` is this computer.
3. Put the windows next to each other. The keys go to the one you clicked
   last; the other keeps running.

A third and a fourth player are step 2 again.

## Two computers

The one that hosts needs its address in the local network (`ipconfig` on
Windows, the line "IPv4 Address"). The other one joins `<address>:7777`.
Windows asks once whether the program may accept connections: allow it. Over
the internet the router of the host has to pass UDP port 7777 on.

| Key | What it does | How it travels |
|---|---|---|
| `W` `A` `S` `D` or arrows, `Space` | walk, jump | your player moves at once, the host's version corrects it |
| `F` or left mouse button | throw a ball where you look | the client asks, the host decides who is hit: *damage* |
| walk into a coin | into your bag | the host tells only you: *inventory* |
| `Enter`, type, `Enter` | talk | to the host, and from there to everybody: *chat* |
| **Leave** | end the match | the others see it at once |

## Things to try

- Stop the game of the host with Shift+F5: the others are told, and are back
  at the first screen.
- Join while nobody hosts: after ten seconds the screen says so.
- End the host's process in the Task Manager: the others try to get back for
  half a minute.

## Where things are

- `contents/menu.rhai`: the first screen, hosting, joining, what went wrong.
- `contents/host.rhai`: the rules. Only the host runs them.
- `contents/player.rhai`: keys, camera, chat, what the screen shows.
- `contents/logic/player.rhai`: on each player; hears `hit` and `threw` on
  every computer, and picks how the body moves from where the player goes.
- `tests/host.rhai`: automated tests of the host's side. `tests/look.rhai`
  takes the pictures.
- `tools/make_arena.py` (numpy, Pillow) writes the castle, the scene and the
  players with the help of [`../tools/demo_kit`](../tools/demo_kit). With
  `--scene` it leaves the textures as they are. `tools/make_people.py <folder>`
  writes the two people; the folder holds the data of MakeHuman, see
  [CREDITS.md](CREDITS.md).
- How it works: `docs/claude/networking.md` in the engine.
