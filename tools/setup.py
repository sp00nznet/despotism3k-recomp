r"""Set up Despotism 3k on netrecomp, end to end. Setup.cmd runs this.

    py -3 tools\setup.py [--game <folder>] [--qol] [--netrecomp <dir>] [--yes]

  1. check the prerequisites (asks before installing any)
  2. find your Steam copy of the game (or --game) and check its version
  3. copy it to game\steam\ (your install is never modified)
  4. get netrecomp, branch unity2018 (--netrecomp, NETRECOMP, ../netrecomp-u18,
     or a clone in tools\netrecomp)
  5. recompile the managed code to C (work\gen; work\gen-qol with --qol)
  6. compile mono-2.0-bdwgc.dll (x64, clang-cl)
  7. install it into the copy (the original is kept as .orig) and write a launcher

--qol builds the opt-in quality-of-life / "slightly less brutal" mod
(mod\*.cs, see docs\qol.md) into the recompile. Without it the build is the
faithful game. Steps already done are skipped, so a rerun resumes. Details
go to setup.log; a failure stops with one sentence on what to do.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, winreg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "setup.log")
VERSIONS = json.load(open(os.path.join(ROOT, "tools", "versions.json")))
CSC = r"C:\Windows\Microsoft.NET\Framework\v4.0.30319\csc.exe"
APPID = "699920"
NETRECOMP_URL = "https://github.com/sp00nznet/netrecomp"
NETRECOMP_BRANCH = "unity2018"
ASSUME_YES = False


def log(m):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(m + "\n")


def say(m):
    print(m, flush=True)
    log(m)


def fail(m):
    say("\nSetup stopped: " + m)
    say(f"Details are in {LOG}")
    sys.exit(1)


def run(args, **kw):
    log("$ " + " ".join(f'"{a}"' if " " in a else a for a in args))
    r = subprocess.run(args, capture_output=True, text=True, **kw)
    log(r.stdout[-20000:] + r.stderr[-20000:])
    return r


def ask(q):
    if ASSUME_YES:
        return True
    return input(q + " [y/N] ").strip().lower().startswith("y")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def refresh_path():
    """PATH as the registry has it now. A tool winget just installed is on the
    machine's PATH, not on this process's: Windows copied that at its start."""
    parts = []
    for root, key in ((winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
                      (winreg.HKEY_CURRENT_USER, r"Environment")):
        try:
            with winreg.OpenKey(root, key) as k:
                parts.append(os.path.expandvars(winreg.QueryValueEx(k, "Path")[0]))
        except OSError:
            pass
    os.environ["PATH"] = os.pathsep.join(parts + [os.environ.get("PATH", "")])


def winget(pkg, what, size):
    if not ask(f"{what} is missing. Install it with winget ({pkg}, about {size})?"):
        fail(f"{what} is needed. Install it, then run Setup again.")
    if run(["winget", "install", "-e", "--id", pkg, "--accept-package-agreements", "--accept-source-agreements"]).returncode:
        fail(f"winget couldn't install {what}. Install it by hand, then run Setup again.")
    refresh_path()


def check_prereqs():
    say("[1/7] Checking prerequisites")
    # A tool an earlier run installed is on the machine's PATH, not always on
    # this process's (a terminal or the installer opened before it).
    refresh_path()
    if sys.version_info < (3, 10):
        fail("Python 3.10 or newer is needed.")
    r = run(["dotnet", "--list-sdks"]) if shutil.which("dotnet") else None
    if not r or not any(l.startswith(("8.", "9.", "10.")) for l in r.stdout.splitlines()):
        winget("Microsoft.DotNet.SDK.8", "The .NET 8 SDK (the recompiler runs on it)", "200 MB")
    vswhere = r"C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe"
    vs = run([vswhere, "-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationPath"]).stdout.strip() if os.path.exists(vswhere) else ""
    if not vs:
        winget("Microsoft.VisualStudio.2022.BuildTools", "Visual Studio 2022 Build Tools with the C++ workload (headers and libraries)", "2 GB")
        say("  In the Visual Studio Installer, add 'Desktop development with C++', then run Setup again.")
        fail("the C++ workload needs adding in the Visual Studio Installer.")
    if not os.path.exists(r"C:\Program Files\LLVM\bin\clang-cl.exe"):
        winget("LLVM.LLVM", "LLVM (clang-cl, the C compiler used for the generated code)", "400 MB")
    if not shutil.which("git"):
        winget("Git.Git", "Git (to fetch the netrecomp toolkit)", "60 MB")
    say("  ok")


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


def get_netrecomp(given):
    # Not ../netrecomp: that is often main, or another game's branch.
    say("[4/7] Getting netrecomp")
    for d in [given, os.environ.get("NETRECOMP"), os.path.join(os.path.dirname(ROOT), "netrecomp-u18"), os.path.join(ROOT, "tools", "netrecomp")]:
        if d and os.path.exists(os.path.join(d, "tools", "build.py")):
            say(f"  using {d}")
            return d
    d = os.path.join(ROOT, "tools", "netrecomp")
    if run(["git", "clone", "--depth", "1", "-b", NETRECOMP_BRANCH, NETRECOMP_URL, d]).returncode:
        fail(f"netrecomp couldn't be cloned from {NETRECOMP_URL}. Put its {NETRECOMP_BRANCH} branch next to this repo or set NETRECOMP.")
    say(f"  cloned {NETRECOMP_BRANCH} into {d}")
    return d


def main():
    global ASSUME_YES
    ap = argparse.ArgumentParser()
    ap.add_argument("--game")
    ap.add_argument("--qol", action="store_true", help="build the quality-of-life mod in (docs/qol.md)")
    ap.add_argument("--netrecomp")
    ap.add_argument("--yes", action="store_true", help="install missing prerequisites without asking")
    ap.add_argument("--skip-prereqs", action="store_true")
    a = ap.parse_args()
    ASSUME_YES = a.yes
    open(LOG, "w").close()
    if not a.skip_prereqs:
        check_prereqs()

    say("[2/7] Finding the game")
    src = next((d for d in ([a.game] if a.game else steam_libraries()) if d and os.path.exists(os.path.join(managed(d), "Assembly-CSharp.dll"))), None)
    if not src:
        fail("no copy of Despotism 3k found. Run Setup with --game \"<game folder>\".")
    ver = VERSIONS.get(sha256(os.path.join(managed(src), "Assembly-CSharp.dll")))
    if not ver:
        fail("this copy of the game isn't a version this repo knows (see tools/versions.json).")
    say(f"  {src} ({ver['id']})")

    game = os.path.join(ROOT, "game", ver["store"])
    say(f"[3/7] Copying it to {os.path.relpath(game, ROOT)}")
    if os.path.exists(os.path.join(game, "Despotism3k.exe")):
        say("  already there")
    elif run(["robocopy", src, game, "/E", "/NFL", "/NDL", "/NJH", "/NP", "/R:1", "/W:1"]).returncode >= 8:
        fail("copying the game failed (see the robocopy output in the log).")

    nr = get_netrecomp(a.netrecomp)
    flavor = "qol" if a.qol else "faithful"
    work = os.path.join(ROOT, "work")
    gen = os.path.join(work, "gen-qol" if a.qol else "gen")
    say(f"[5/7] Recompiling the managed code ({flavor})")
    if run(["dotnet", "build", "-c", "Release", os.path.join(nr, "tools", "netrecomp")]).returncode:
        fail("the recompiler didn't build (is the .NET 8 SDK installed?).")
    nrdll = os.path.join(nr, "tools", "netrecomp", "bin", "Release", "net8.0", "netrecomp.dll")
    lift = ["dotnet", nrdll, "lift", managed(game), "-o", gen, "--report", os.path.join(work, f"lift-failures-{flavor}.txt")]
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
    say("  " + next((l for l in r.stdout.splitlines() if l.startswith("lifted")), "lifted"))

    say("[6/7] Compiling mono-2.0-bdwgc.dll (20-40 minutes the first time)")
    out = os.path.join(work, f"build-{flavor}", "mono-2.0-bdwgc.dll")
    if run([sys.executable, os.path.join(nr, "tools", "build.py"), "--gen", gen, "--out", out, "--arch", "x64", "--opt=-O1"]).returncode:
        fail("compiling failed.")

    say("[7/7] Installing it into the copy")
    dst = os.path.join(game, "MonoBleedingEdge", "EmbedRuntime", "mono-2.0-bdwgc.dll")
    if not os.path.exists(dst + ".orig"):
        shutil.copy2(dst, dst + ".orig")
    shutil.copy2(out, dst)
    if a.qol and not os.path.exists(os.path.join(game, "qol.ini")):
        shutil.copy2(os.path.join(ROOT, "mod", "qol.ini"), os.path.join(game, "qol.ini"))
    # The game quits when steam_appid.txt exists; SteamAppId tells steam_api the same thing.
    with open(os.path.join(ROOT, "Play Despotism 3k.cmd"), "w") as f:
        f.write(f'@echo off\r\nset SteamAppId={APPID}\r\nset SteamGameId={APPID}\r\ncd /d "%~dp0{os.path.relpath(game, ROOT)}"\r\nstart "" Despotism3k.exe %*\r\n')
    say(f"\nDone ({flavor}). Run \"Play Despotism 3k.cmd\" with the Steam client running.")


if __name__ == "__main__":
    main()
