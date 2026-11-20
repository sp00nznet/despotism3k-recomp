# QoL / "slightly less brutal" mod (opt-in)

Source: `mod/Despotism3kQoL.cs`. It is applied at lift time only when the mod is selected; the faithful build is
unchanged. Every number lives in `Despotism3kQoL.QoLConfig`. An optional `qol.ini` next to the exe
(`Application.dataPath + "/../qol.ini"`, `key=value`, `#` comments, keys case-insensitive) overrides any field,
e.g. `Balance=0` turns off all balance changes and leaves only the controls/UI fixes.

## How the balance changes are applied

All economy numbers come from encrypted JSON in `StreamingAssets` (`data.dat`, then `mode_<mode>.dat` and
`collection_<collection>[2].dat` laid over it by `JSONLoader.LoadSettings`/`AmendSettings`). The mod replaces
`JSONLoader::LoadFile` and scales the values in each of those files as it is read. Every collection
(Original, Hard, Hell, Planet...) is softened relative to its own values; the game code is not touched.

The values are read when a game is built (`Game`, `P`, `Device`, `Pool`, `Producer`... constructors) and the
live ones are stored in the save. So a save made without the mod keeps its numbers, and a save made with the
mod keeps the softer ones. No save fields are added, and a save from either build loads in the other.

## Changes

| What | Where | Original | New | Why | Switch |
|---|---|---|---|---|---|
| Energy drained per feeding | `levels[].lossPerPeriod` → `P.lossPerPeriod` (charged in `P.Feeding` every `Game.FeedingTimer` = 20 s) | 25, 50, 90, 140 … 1700 (25 campaign levels) | ×0.85 (21, 42, 76, 119 … 1445) | Losing to an energy deficit (`Game.IsGameLost`, `Power < 0`) is the main way runs end | `PowerLossMult=0.85` |
| How fast a working human loses health | `Pool.timeToLoseHealth[]` → `Device.LoseHealthTime` (`Device` line ~287: `Health -= dt/(LoseHealthTime*HealthMult)`) | 70, 120, 190, 250 … 900 s (by Pool level) | ×1.2 (84, 144, 228 …) | Less micromanaging to rotate humans before they die | `HealthLossTimeMult=1.2` |
| Pool heal time | `Pool.timeToRestoreHealth` → `Pool.restoreHealthTime` | 70 s | 60 s (×0.85) | Same | `HealthRestoreTimeMult=0.85` |
| Food production interval | `Producer.period` | 12 s (Easy collection: 9) | 10 s (×0.85) | Each human eats 1 food per feeding (`HumanRegistry.Feed`, ×`FeedMult`); if food runs out, the worst humans are killed | `FoodPeriodMult=0.85` |
| Starting food | `Game.InitialFood` → `Game.Food` | 40 | 50 | A gentler start | `InitialFoodAdd=10` |
| Upgrade costs | `{Pool,Generator,Reproductor,Producer,Reactor}.upgradeCost[]`, `Manipulator.upgradeCost[]` | 0, 60, 170, 420, 1100 … 50000; manipulator 30 … 12000 | ×0.9 (rounded) | Fewer dead-end upgrade choices | `UpgradeCostMult=0.9` |
| Endless mode loss | `levelsEndless[].lossPerPeriod` | as in the data | not changed by default | Leaves endless high scores comparable | `TouchEndless=0` |
| Achievements | `Achievement::Disabled` (Replace) | off only when the collection is `Easy` | also off whenever `Balance` is on | The game already locks achievements out of its own Easy mode; we follow the same rule | `DisableAchievements=1` |
| Keyboard map scroll | `MapScrollAction::TryKeyboard` (Replace) | 8 px per OnGUI key event: 480 px/s at 60 fps, faster at high fps | 720 px/s, frame-rate independent (dt capped at 0.05 s) | Map scrolling with the arrow keys is slow and uneven | `MapScrollFix=1`, `MapScrollPxPerSec=720` |
| Held-key repeat | `InputManager::Awake` (Postfix) → every `DigitalInputAction` | first repeat after 0.5 s, then every 0.2 s | 0.35 s, then every 0.10 s | Holding ↑/↓ to move humans in or out of a device, or holding U/M | `KeyRepeat=1`, `KeyFirstRepeat`, `KeyRepeatEvery` |
| Tooltip delay | `Tooltip::Start` (Postfix) and `Navigation::NavigateOut` (Postfix; that method hard-resets `wait` to 0.5) | `Tooltip.wait` = 0.5 s | 0.25 s | Device stats and tooltips are the game's main info layer | `TooltipFast=1`, `TooltipDelay=0.25` |
| Fast-forward factor | `TimeScaleButton::OnValueChanged` (Replace) | ×2 | ×2 (unchanged; can be set) | Lets a player pick a different fast-forward speed | `FastSpeedMult=2` |

Taken together the balance block is about 15–20% gentler. That is a little softer than the original game and
still harder than the built-in Easy collection (cheaper upgrades, Producer period 9, 8 starting humans).

Risk: none of the hooks reimplements a large method. `LoadFile` is one line originally,
`TryKeyboard`/`OnValueChanged`/`Disabled` are under 10 lines, and the rest are postfixes that set fields.

## Controls audit (no change needed)

The keyboard and pad coverage is already good. Pause is P or Space (`GameLayer.Update`). Speed is `.` and `,`
(`TimeScaleButton.Update`). Shoot mode is A (`SkillButton`). The level timer is T, the map is Tab, mutators
are I, the menu is Esc, upgrades are U and M, devices are ←→, add/remove humans is ↑↓, and dialog choices are
1–9 (`DialogScreen`). On the map, Q/W/E/A/D/Z/X/C select a direction, [ and ] add or remove a human, and
Enter sends. The Steam Input action sets cover the pad. No missing hotkey was worth a hook.

## Candidates not implemented

- **Longer feeding period** (`Game.FeedingTimer` 20). This also stretches the level clock, the timer bonus
  (`Game.OnTimerClicked`) and every device's production per period, so it changes the whole pacing rather than
  making things a little easier. `PowerLossMult` does the same job more precisely.
- **Food eaten per human** (`HumanRegistry.FeedMult`, 1). Mutators already change this at run time
  (`GlobalFeedLess`/`GlobalFeedMore`), and a base change would fight with them.
- **Random event frequency and severity.** There is one random dialog per level (`DialogManager.StartRandomDialog`).
  The weights are the `dialogs.*.weight` defaults in `Settings`, and each outcome is in `dialogs.dat`. Softening
  them means editing the outcomes of each event; that is a content mod, not a tuning change.
- **Campaign 2 raids/encounters** (`Map.EncountersConst` in `mode_campaign2`: PowerCoeff 0.35, FoodCoeff 0.2,
  HumansCoeff 0.03, TotalTime 3550, MinTime 25). These are easy to add to `PatchSettings` if wanted. They were
  left out for now because the trade-offs of the C2 map are not understood yet.
- **Shot cost/cooldown** (`Game.ShotCost` 15, `ShotCooldown` 4). Shooting is a deliberate sacrifice mechanic,
  not a pain point.
- **Tooltips while auto-paused** (`Tooltip.OnPause` hides them under dialogs, `showOnPause`). Showing them
  would risk tooltips drawing over dialog and popup screens.
- **The tooltip coroutine** (`Tooltip._Show`) is an iterator; replacing it would mean rewriting the coroutine.
  Setting the field is enough.
- **A third speed step or a slow-motion key.** This needs new UI state in `TimeScaleButton`, a toggle with two
  states. `FastSpeedMult` covers most of what it would give.
