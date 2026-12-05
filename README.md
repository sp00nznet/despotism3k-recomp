# Despotism 3k — Static Recompilation

Static recompilation of **Despotism 3k** (Konfa Games, 2019; Unity 2018.4,
64-bit, mono 4.x). All of the game's C#, Unity's managed side and the 4.x class
library are compiled ahead of time to native x64 code, and Unity's player runs
it through a drop-in `mono-2.0-bdwgc.dll` instead of mono's JIT: the game's own
code, recompiled, with nothing JIT-compiled at run time.

Built on [netrecomp](https://github.com/sp00nznet/netrecomp), branch
`unity2018`, the .NET sibling of the [pcrecomp](https://github.com/sp00nznet/pcrecomp)
toolchain, and following the house style the two share. pcrecomp's x86 lifter
isn't used: a Unity game's own code is IL, and the IL is what gets compiled.
This is the first newer-Unity (2017-2019, 64-bit) title on netrecomp. The other
Unity games on it are
[BATTLETECH](https://github.com/sp00nznet/battletech-recomp),
[Wasteland 2](https://github.com/sp00nznet/wasteland2-recomp),
[Shadowrun Returns](https://github.com/sp00nznet/shadowrun-returns-recomp),
[Dragonfall](https://github.com/sp00nznet/shadowrun-dragonfall-recomp),
[Hong Kong](https://github.com/sp00nznet/shadowrun-hongkong-recomp) and
[Chronicles](https://github.com/sp00nznet/shadowrun-chronicles-recomp).

![In game](docs/screenshots/in-game.png)

## What the mod adds

An opt-in QoL mod (`--qol`); the default build is the game as shipped.

- **A gentler economy**, about 15-20%: power drain, health drain, food
  production, starting food and upgrade costs.
- **Smoother controls**: frame-rate-independent arrow-key scrolling, and
  shorter key repeat and tooltip delays.
- **A switch for every change**, and `qol.ini` next to the exe overrides any
  value. Saves made in either build load in the other.
- With the balance changes on, achievements are off, the same rule the game
  applies to its own Easy mode.

The changes, the original values and the ideas left out are in
[docs/qol.md](docs/qol.md).

## Getting Started

You need **your own copy**: the Steam build of *Despotism 3k*. Nothing from the
game is in this repository or downloaded for you; everything is built on your
machine from your copy, into gitignored folders.

**Test runs never touch your profile.** Run tests only through `tools/run.sh`:
it runs the copy on a hidden desktop, muted, with the Steam API off, saves in
`work\userdata` and the PlayerPrefs key put back afterwards.

### The installer

Download the installer for your system from the
[latest release](https://github.com/sp00nznet/despotism3k-recomp/releases/latest) and run
it. It finds your copy (or asks for the folder), downloads this repository and
builds it with the setup script below, so the result is the same.

### The setup script

1. Download this repository somewhere with 1 GB free.
2. Double-click **`Setup.cmd`** (`Setup.cmd --qol` builds the opt-in
   quality-of-life mod in, [docs/qol.md](docs/qol.md)).
3. Run **`Play Despotism 3k.cmd`** with the Steam client running.

It checks for Python, the .NET 8 SDK, the Visual Studio 2022 C++ build tools,
LLVM and Git, and asks before installing any of them. It then finds the game
in your Steam library (`--game <folder>` names it; `--yes` installs what is
missing without asking), copies it to `game\steam\` (your install is never
touched), clones netrecomp's `unity2018` branch into `tools\netrecomp` unless
`..\netrecomp-u18` or `NETRECOMP` has it, recompiles the game and installs the
result into the copy. A rerun skips finished steps; a failure stops with one
sentence on what to do, and the details are in `setup.log`.

### Step by step

1. Put netrecomp's `unity2018` branch next to this repo:
   `git clone -b unity2018 https://github.com/sp00nznet/netrecomp ..\netrecomp-u18`.
2. Run `py -3 tools\setup.py` (or `py -3 tools\setup.py --qol` for the mod).
   It copies the game to `game\steam\`, recompiles it and installs the result
   into the copy; your install is never touched.
3. Run **`Play Despotism 3k.cmd`** with the Steam client running.

Prerequisites, setup details and test runs are in
**[docs/building.md](docs/building.md)**.

## Status

**No release yet, pre-alpha.** In game: the main menu, chip select, credits,
and Continue loads a save and the simulation runs (feeding, deaths, food).

| | Steam 1.2.19 |
|---|---|
| Methods lifted to C | 178,311 of 178,357 (the rest are Mono.Posix and socket P/Invokes) |
| How far it plays | in game from Continue: devices, humans, timer, feeding |
| Retest 2026-11-22 | rebuilt on netrecomp `unity2018` 433b70a (BATTLETECH and Chronicles runtime fixes, fail-closed network policy); test runs now have the Steam API off (`NR_NO_STEAM`), so New Game, Campaign 1 is the path (saves are keyed to the Steam ID); the sim runs ([screenshot](docs/screenshots/in-game-unity2018-merge.png)) |
| Input | keyboard works; mouse clicks are not driven by scripted input (Unity 2018 reads buttons through raw input) |

[ROADMAP.md](ROADMAP.md) is what comes next.

## Screenshots

| | |
|---|---|
| ![Main menu](docs/screenshots/main-menu.png) | ![Chip select](docs/screenshots/select-chip.png) |
| ![After a feeding](docs/screenshots/in-game-after-feeding.png) | ![Credits](docs/screenshots/credits.png) |

## Documentation

- [docs/building.md](docs/building.md): prerequisites, setup, test runs without touching your profile
- [docs/qol.md](docs/qol.md): the QoL mod, its switches and the original values
- [ROADMAP.md](ROADMAP.md), [CHANGELOG.md](CHANGELOG.md)

## License

MIT for this repository's own code ([LICENSE](LICENSE)). Despotism 3k is ©
Konfa Games; none of its files, and nothing generated from them, is in this
repository.
