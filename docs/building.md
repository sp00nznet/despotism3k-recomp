# Building and testing Despotism 3k

## Prerequisites

Python 3.10+, .NET 8 SDK, Visual Studio 2022 C++ build tools, LLVM 18+
(clang-cl), and netrecomp's `unity2018` branch next to this repo (or
`--netrecomp <dir>`).

## Setup

```
py -3 tools\setup.py                 faithful build
py -3 tools\setup.py --qol           with the opt-in QoL mod (docs/qol.md)
```

Setup finds the game in your Steam libraries, copies it to `game\steam\` (your
install is never touched), recompiles, compiles `mono-2.0-bdwgc.dll` (20-40
minutes the first time) and installs it into the copy (the original is kept as
`.orig`). Run `Play Despotism 3k.cmd` with the Steam client running.

The game quits when `steam_appid.txt` exists, so the launcher sets `SteamAppId`
instead, which steam_api treats the same way.

## The QoL mod

`--qol` compiles `mod\*.cs` and hooks it into the game at lift time with
netrecomp's `--mod` (`[Replace]`/`[Postfix]` on game methods). Details,
original values and rejected ideas: [qol.md](qol.md).

## Testing without touching your profile

`tools/run.sh NAME SECS [SHOT,SECS...]` runs the copy on a hidden desktop, muted
(`NR_MUTE`), with in-engine screenshots (`NR_SHOT`), saves redirected to
`work\userdata` (`NR_DATA_DIR`) and the PlayerPrefs registry key put back
afterwards. `NR_INPUT=<file>` plays from a command file (`key VK`, `wait MS`,
`move X Y`).
