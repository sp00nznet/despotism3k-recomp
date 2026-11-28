#!/bin/sh
# run.sh NAME SECS [SHOT,SECS,...]: run the work copy on a hidden desktop, muted.
# Logs and in-engine screenshots land in work/NAME.* and work/NAME/shot_*.png.
R=$(cd "$(dirname "$0")/.." && { pwd -W 2>/dev/null || pwd; }); n=$1; secs=$2
export NR_INPUT="${NR_INPUT:-}" SteamAppId=699920 SteamGameId=699920 NR_MUTE=1 NR_NO_STEAM=1 NR_LOG="$R/work/$n.nr.log" NR_SHOT="${3:-}" NR_SHOT_DIR="$R/work/$n"
rm -rf "$R/work/$n" "$R/work/$n".*; mkdir -p "$R/work/$n"
# Keep the player's real data untouched: saves go to work/userdata, and the
# PlayerPrefs registry key (window size etc.) is put back after the run.
export NR_DATA_DIR="$R/work/userdata"
K='HKCU\Software\Konfa Games\Despotism3k'
MSYS_NO_PATHCONV=1 reg export "$K" "$R/work/prefs-before.reg" /y >/dev/null
cd "$R/game/steam" && py -3 "$R/tools/hiddenrun.py" --secs $secs --out "$R/work/$n" -- "$R/game/steam/Despotism3k.exe" -logFile "$R/work/$n.player.log" -force-d3d11 -screen-fullscreen 0 -screen-width 1280 -screen-height 720
MSYS_NO_PATHCONV=1 reg delete "$K" /f >/dev/null 2>&1; MSYS_NO_PATHCONV=1 reg import "$R/work/prefs-before.reg" >/dev/null 2>&1
