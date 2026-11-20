# Despotism 3k: static recompilation

Despotism 3k (Konfa Games, 2019, Unity 2018.4) recompiled with
[netrecomp](../netrecomp): all of the game's C# (and Unity's managed side and the
4.x class library) is compiled ahead of time to native x64 code, and Unity's
player runs it through a drop-in `mono-2.0-bdwgc.dll` instead of mono's JIT.

It's the first newer-Unity (2017-2019, 64-bit, mono 4.x profile) title on
netrecomp. The runtime work lives on netrecomp's `unity2018` branch.

**Generated source is not distributed, and neither is any game data.** You supply
your own copy; the recompiler runs on your machine and writes into gitignored folders.

## Status

**pre-alpha. In game: main menu, chip select, credits, Continue loads a save and the
simulation runs (feeding, deaths, food).**

| Step | Steam 1.2.19 |
|---|---|
| Managed code lifted to C | 178311/178357 methods (the rest are Mono.Posix/socket P/Invokes) |
| `mono-2.0-bdwgc.dll` links and UnityPlayer.dll loads it | yes |
| Main menu, post-processing, keyboard navigation | yes |
| In game (Continue) | yes: devices, humans, timer, feeding |
| Mouse clicks | not yet under scripted input (Unity 2018 reads buttons through raw input); keyboard works |

![Main menu](docs/screenshots/main-menu.png)
![In game](docs/screenshots/in-game.png)
![After a feeding](docs/screenshots/in-game-after-feeding.png)

## Getting started

Prerequisites: Python 3.10+, .NET 8 SDK, Visual Studio 2022 C++ build tools, LLVM 18+
(clang-cl), and netrecomp's `unity2018` branch next to this repo (or `--netrecomp <dir>`).

```
py -3 tools\setup.py                 faithful build
py -3 tools\setup.py --qol           with the opt-in QoL mod (docs/qol.md)
```

Setup finds the game in your Steam libraries, copies it to `game\steam\` (your install
is never touched), recompiles, compiles `mono-2.0-bdwgc.dll` (20-40 minutes the first
time) and installs it into the copy (the original is kept as `.orig`). Run
`Play Despotism 3k.cmd` with the Steam client running.

The game quits when `steam_appid.txt` exists, so the launcher sets `SteamAppId`
instead, which steam_api treats the same way.

## The QoL mod (opt-in)

`--qol` compiles `mod\*.cs` and hooks it into the game at lift time with netrecomp's
`--mod` (`[Replace]`/`[Postfix]` on game methods). It makes the economy about 15-20%
gentler (power drain, health drain, food production, starting food, upgrade costs),
makes arrow-key map scrolling frame-rate independent, shortens key repeat and tooltip
delays. Every change has a switch; `qol.ini` next to the exe overrides any value.
Saves made in either build load in the other. With the balance changes on,
achievements are off, the same rule the game applies to its own Easy mode.
Details, original values and rejected ideas: [docs/qol.md](docs/qol.md).

## Testing without touching your profile

`tools/run.sh NAME SECS [SHOT,SECS...]` runs the copy on a hidden desktop, muted
(`NR_MUTE`), with in-engine screenshots (`NR_SHOT`), saves redirected to
`work\userdata` (`NR_DATA_DIR`) and the PlayerPrefs registry key put back afterwards.
`NR_INPUT=<file>` plays from a command file (`key VK`, `wait MS`, `move X Y`).

## License

MIT. Despotism 3k is (c) Konfa Games; nothing from it is in this repo.
