# Despotism 3k — Static Recompilation

Static recompilation of **Despotism 3k** (Konfa Games, 2019; Unity 2018.4,
64-bit, mono 4.x). All of the game's C#, Unity's managed side and the 4.x class
library are compiled ahead of time to native x64 code, and Unity's player runs
it through a drop-in `mono-2.0-bdwgc.dll` instead of mono's JIT. It builds on
[netrecomp](https://github.com/sp00nznet/netrecomp), branch `unity2018`, not
pcrecomp: it runs the game's own code, recompiled. It is the first newer-Unity
(2017-2019, 64-bit) title on netrecomp.

![In game](docs/screenshots/in-game.png)

## What it adds

- **A recompiled `mono-2.0-bdwgc.dll`**: the game's managed code runs as native code, with no JIT.
- **An opt-in QoL mod** (`--qol`): an economy about 15-20% gentler (power
  drain, health drain, food production, starting food, upgrade costs),
  frame-rate-independent arrow-key scrolling, and shorter key repeat and
  tooltip delays. Every change has a switch, and `qol.ini` next to the exe
  overrides any value. Saves made in either build load in the other. With the
  balance changes on, achievements are off, the same rule the game applies to
  its own Easy mode ([docs/qol.md](docs/qol.md)).

## Getting Started

You need **your own copy**: the Steam build of *Despotism 3k*. Nothing from the
game is in this repository; everything is built on your machine from your
copy, into gitignored folders.

1. Put netrecomp's `unity2018` branch next to this repo.
2. Run `py -3 tools\setup.py` (or `--qol` for the mod). It copies the game to
   `game\steam\`, recompiles it and installs the result into the copy; your
   install is never touched.
3. Run **`Play Despotism 3k.cmd`** with the Steam client running.

**Testing never touches your profile:** test runs go through `tools/run.sh`
only, on a hidden desktop, with saves in `work\userdata` and the PlayerPrefs
key put back afterwards.

Prerequisites, setup details and test runs are in
**[docs/building.md](docs/building.md)**.

## Status

**Pre-alpha. In game:** main menu, chip select, credits, and Continue loads a
save and the simulation runs (feeding, deaths, food).

| | Steam 1.2.19 |
|---|---|
| Methods lifted to C | 178,311 of 178,357 (the rest are Mono.Posix and socket P/Invokes) |
| How far it plays | in game from Continue: devices, humans, timer, feeding |
| Retest 2026-11-22 | rebuilt on netrecomp `unity2018` 433b70a (BATTLETECH and Chronicles runtime fixes, fail-closed network policy); test runs now have the Steam API off (`NR_NO_STEAM`), so New Game, Campaign 1 is the path (saves are keyed to the Steam ID); the sim runs ([screenshot](docs/screenshots/in-game-unity2018-merge.png)) |
| Input | keyboard works; mouse clicks not yet under scripted input (Unity 2018 reads buttons through raw input) |

## Screenshots

| | |
|---|---|
| ![Main menu](docs/screenshots/main-menu.png) | ![Chip select](docs/screenshots/select-chip.png) |
| ![After a feeding](docs/screenshots/in-game-after-feeding.png) | ![Credits](docs/screenshots/credits.png) |

## Documentation

- [docs/building.md](docs/building.md): prerequisites, setup, test runs without touching your profile
- [docs/qol.md](docs/qol.md): the QoL mod, its switches and the original values

## Related

Other Unity games on netrecomp:
[BATTLETECH](https://github.com/sp00nznet/battletech-recomp),
[Wasteland 2](https://github.com/sp00nznet/wasteland2-recomp),
[Shadowrun Returns](https://github.com/sp00nznet/shadowrun-returns-recomp),
[Dragonfall](https://github.com/sp00nznet/shadowrun-dragonfall-recomp),
[Hong Kong](https://github.com/sp00nznet/shadowrun-hongkong-recomp),
[Chronicles](https://github.com/sp00nznet/shadowrun-chronicles-recomp).

## License

MIT for this repository's own code ([LICENSE](LICENSE)). Despotism 3k is ©
Konfa Games; none of its files, and nothing generated from them, is in this
repository.
