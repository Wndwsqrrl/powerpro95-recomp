"""Build this title through the engine's shared entry, without leaving changes
in the user's Windows environment.

psxrecomp's toolchain step adds its compiler pack to the user's permanent PATH
and sets RETCOMM_TOOLCHAIN_DIR on every build, with no option to disable it.
This wrapper removes only what a build added; entries that already existed
before the build are kept.

Usage: python tools/build.py ORIGINAL.cue [--mode release|debug|quick|qa] [--title kaimakuban]
"""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
VARIABLE = "RETCOMM_TOOLCHAIN_DIR"


def is_pack_entry(entry):
    return "\\retcomm\\toolchains\\" in entry.lower()


def read(key, name):
    import winreg
    try:
        return winreg.QueryValueEx(key, name)
    except FileNotFoundError:
        return None


def open_environment(write=False):
    import winreg
    access = winreg.KEY_READ | (winreg.KEY_SET_VALUE if write else 0)
    return winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, access)


def snapshot():
    with open_environment() as key:
        path = read(key, "Path")
        entries = {p.lower() for p in (path[0] if path else "").split(";")}
        return entries, read(key, VARIABLE)


def clean(before):
    import winreg
    old_entries, old_variable = before
    with open_environment(write=True) as key:
        path = read(key, "Path")
        if path:
            parts = path[0].split(";")
            kept = [p for p in parts if not is_pack_entry(p) or p.lower() in old_entries]
            if kept != parts:
                winreg.SetValueEx(key, "Path", 0, path[1], ";".join(kept))
                print("Removed the PATH entry added by this build.")
        if read(key, VARIABLE) and old_variable is None:
            winreg.DeleteValue(key, VARIABLE)
            print("Removed " + VARIABLE + " added by this build.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc", type=Path)
    parser.add_argument("--mode", default="release", choices=("quick", "release", "debug", "qa"))
    parser.add_argument("--title", default="", help="folder of another version, e.g. kaimakuban")
    parser.add_argument("--cmake-arg", action="append", default=[],
                        help="extra CMake option, e.g. --cmake-arg=-DCMAKE_BUILD_TYPE=Release")
    args = parser.parse_args()
    project = ROOT / args.title if args.title else ROOT
    windows = sys.platform == "win32"
    before = snapshot() if windows else None
    try:
        return subprocess.call([sys.executable, "-X", "utf8", str(ROOT / "psxrecomp/tools/title.py"), "build",
                                "--project-root", str(project), "--mode", args.mode,
                                "--disc", str(args.disc.resolve()),
                                *("--cmake-arg=" + a for a in args.cmake_arg)], cwd=project)
    finally:
        if windows:
            clean(before)


if __name__ == "__main__":
    sys.exit(main())
