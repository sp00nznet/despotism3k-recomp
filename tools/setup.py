"""Set up Despotism 3k on netrecomp, end to end.

    py -3 tools\\setup.py [--game <folder>] [--qol] [--netrecomp <dir>]

  1. find your Steam copy of the game (or --game) and check its version
  2. copy it to game\\steam\\ (your install is never modified)
  3. recompile the managed code to C (work\\gen; work\\gen-qol with --qol)
  4. compile mono-2.0-bdwgc.dll (x64, clang-cl)
  5. install it into the copy (the original is kept as .orig) and write a launcher

--qol builds the opt-in quality-of-life / "slightly less brutal" mod
(mod\\*.cs, see docs\\qol.md) into the recompile. Without it the build is the
faithful game. Steps already done are skipped, so a rerun resumes.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, winreg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSIONS = json.load(open(os.path.join(ROOT, "tools", "versions.json")))
CSC = r"C:\Windows\Microsoft.NET\Framework\v4.0.30319\csc.exe"
APPID = "699920"


def say(m): print(m, flush=True)


def fail(m): sys.exit("\nSetup stopped: " + m)


def run(args, **kw):
    r = subprocess.run(args, capture_output=True, text=True, **kw)
    if r.returncode:
        print((r.stdout + r.stderr)[-4000:])
    return r


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def steam_libraries():
    out = []
    try:
        steam = winreg.QueryValueEx(winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"), "SteamPath")[0]
        out.append(os.path.join(steam, "steamapps"))
        vdf = os.path.join(steam, "steamapps", "libraryfolders.vdf")
        for line in open(vdf, encoding="utf-8", errors="replace") if os.path.exists(vdf) else []:
            if '"path"' in line:
                out.append(os.path.join(line.split('"')[3].replace("\\\\", "\\"), "steamapps"))
    except OSError:
        pass
    return [os.path.join(d, "common", "Despotism 3k") for d in out]


def managed(d): return os.path.join(d, "Despotism3k_Data", "Managed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game")
    ap.add_argument("--qol", action="store_true", help="build the quality-of-life mod in (docs/qol.md)")
    ap.add_argument("--netrecomp", default=os.environ.get("NETRECOMP", os.path.join(os.path.dirname(ROOT), "netrecomp")))
    a = ap.parse_args()

    say("[1/5] Finding the game")
    src = next((d for d in ([a.game] if a.game else steam_libraries()) if d and os.path.exists(os.path.join(managed(d), "Assembly-CSharp.dll"))), None)
    if not src:
        fail("no copy of Despotism 3k found. Pass --game \"<game folder>\".")
    ver = VERSIONS.get(sha256(os.path.join(managed(src), "Assembly-CSharp.dll")))
    if not ver:
        fail("this copy of the game isn't a version this repo knows (see tools/versions.json).")
    say(f"  {src} ({ver['id']})")

    game = os.path.join(ROOT, "game", ver["store"])
    say(f"[2/5] Copying it to {os.path.relpath(game, ROOT)}")
    if not os.path.exists(os.path.join(game, "Despotism3k.exe")):
        r = subprocess.run(["robocopy", src, game, "/E", "/NFL", "/NDL", "/NJH", "/NP", "/R:1", "/W:1"], capture_output=True, text=True)
        if r.returncode >= 8:
            fail("copying the game failed.")

    nr = a.netrecomp
    if not os.path.exists(os.path.join(nr, "tools", "build.py")):
        fail(f"netrecomp not found at {nr}. Clone it next to this repo or pass --netrecomp.")
    flavour = "qol" if a.qol else "faithful"
    work = os.path.join(ROOT, "work")
    gen = os.path.join(work, "gen-qol" if a.qol else "gen")
    say(f"[3/5] Recompiling the managed code ({flavour})")
    if run(["dotnet", "build", "-c", "Release", os.path.join(nr, "tools", "netrecomp")]).returncode:
        fail("the recompiler didn't build (is the .NET 8 SDK installed?).")
    nrdll = os.path.join(nr, "tools", "netrecomp", "bin", "Release", "net8.0", "netrecomp.dll")
    lift = ["dotnet", nrdll, "lift", managed(game), "-o", gen, "--report", os.path.join(work, f"lift-failures-{flavour}.txt")]
    if a.qol:
        pub = os.path.join(work, "pub")
        os.makedirs(pub, exist_ok=True)
        if run(["dotnet", nrdll, "publicize", os.path.join(managed(game), "Assembly-CSharp.dll"), os.path.join(pub, "Assembly-CSharp.dll")]).returncode:
            fail("publicizing Assembly-CSharp failed.")
        mod = os.path.join(work, "Despotism3kQoL.dll")
        refs = [f"-r:{os.path.join(managed(game), x)}" for x in ("mscorlib.dll", "System.dll", "System.Core.dll", "UnityEngine.CoreModule.dll", "UnityEngine.dll", "Newtonsoft.Json.dll")]
        srcs = [os.path.join(ROOT, "mod", f) for f in os.listdir(os.path.join(ROOT, "mod")) if f.endswith(".cs")]
        if run([CSC, "-nologo", "-nostdlib", "-noconfig", "-t:library", "-out:" + mod] + refs + [f"-r:{os.path.join(pub, 'Assembly-CSharp.dll')}"] + srcs).returncode:
            fail("the QoL mod didn't compile.")
        lift += ["--mod", mod]
    r = run(lift)
    if r.returncode:
        fail("recompiling failed.")
    say("  " + next(l for l in r.stdout.splitlines() if l.startswith("lifted")))

    say("[4/5] Compiling mono-2.0-bdwgc.dll (20-40 minutes the first time)")
    out = os.path.join(work, f"build-{flavour}", "mono-2.0-bdwgc.dll")
    if run([sys.executable, os.path.join(nr, "tools", "build.py"), "--gen", gen, "--out", out, "--arch", "x64", "--opt=-O1"]).returncode:
        fail("compiling failed.")

    say("[5/5] Installing it into the copy")
    dst = os.path.join(game, "MonoBleedingEdge", "EmbedRuntime", "mono-2.0-bdwgc.dll")
    if not os.path.exists(dst + ".orig"):
        shutil.copy2(dst, dst + ".orig")
    shutil.copy2(out, dst)
    if a.qol and not os.path.exists(os.path.join(game, "qol.ini")):
        shutil.copy2(os.path.join(ROOT, "mod", "qol.ini"), os.path.join(game, "qol.ini"))
    # The game quits when steam_appid.txt exists; SteamAppId tells steam_api the same thing.
    with open(os.path.join(ROOT, "Play Despotism 3k.cmd"), "w") as f:
        f.write(f'@echo off\r\nset SteamAppId={APPID}\r\nset SteamGameId={APPID}\r\ncd /d "%~dp0{os.path.relpath(game, ROOT)}"\r\nstart "" Despotism3k.exe %*\r\n')
    say(f"\nDone ({flavour}). Run \"Play Despotism 3k.cmd\" with the Steam client running.")


if __name__ == "__main__":
    main()
