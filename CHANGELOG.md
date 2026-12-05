# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[SemVer](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-04

### Added
- `Setup.cmd`, around `tools\setup.py`, which now checks the prerequisites and
  asks before installing any (`--yes`), clones netrecomp's `unity2018` branch
  when it is not beside the repo, and writes `setup.log`.
- `launcher/launcher.json` and a hand-run installer workflow for
  recomp-launcher (it builds on pushes and `v*` tags, and a tag's release carries the installers).
- Despotism 3k (Steam 1.2.19; Unity 2018.4, x64) on netrecomp's `unity2018`
  branch: `tools/setup.py` finds the Steam copy, copies it to `game\steam\`,
  lifts it, builds `mono-2.0-bdwgc.dll` (x64), installs it into the copy and
  writes a launcher that sets `SteamAppId`.
- In game: the main menu, chip select, credits, and Continue loads a save and
  the simulation runs.
- The opt-in QoL mod (`--qol`): `mod/Despotism3kQoL.cs` and `qol.ini`, hooked
  in at lift time with netrecomp's `--mod` ([docs/qol.md](docs/qol.md)).
- `tools/run.sh` and `tools/hiddenrun.py`: test runs on a hidden desktop,
  muted, with in-engine screenshots, saves in `work\userdata` and the
  PlayerPrefs key put back afterwards.
- `docs/building.md`: prerequisites, setup and test runs.

### Changed
- `tools/run.sh` finds the checkout from its own path; it named one folder.
- Test runs get their own hidden desktop each time and run with `-force-d3d11`.
- `tools/run.sh` sets `NR_NO_STEAM`: test runs make no Steam Cloud writes, and
  New Game, Campaign 1 is the tested path.
- Retested on netrecomp `unity2018` 838b51a, f1fa751 and 433b70a (the last with
  the Steam API off): in game each time.
- README in the house order: the QoL mod in its own section, the other netrecomp
  games in the introduction; CHANGELOG and ROADMAP added.

### Fixed
- LICENSE names the same copyright holder as the other repos.
