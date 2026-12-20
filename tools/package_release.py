"""Package build/release into a portable Windows zip.

    python tools/package_release.py [--version 1.0.0] [--out build/dist]

Writes PowerPro95-recomp-v<version>-win64.zip and its .sha256. Build first:

    python tools/build.py ORIGINAL.cue --mode release

Only the files listed here go in, so settings, saves, logs, debug symbols and
build files stay out. The staged folder and the finished zip are both checked.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "psxrecomp"
BUILD = ROOT / "build/release"
TOP = "PowerPro95"
EXE = "PowerPro95.exe"
ENGLISH = "mods/bundled/slps-00016.english"
RUNTIME_FILES = (EXE, "PowerPro95.execution.json", "game.toml", "psx_game_version.txt",
                 "bios/openbios.bin", "bios/OpenBIOS.LICENSE")
RUNTIME_TREES = ("assets", "mods/bundled")
PROJECT_FILES = {"README.md": "docs/release-README.md", "recomplauncher.json": "recomplauncher.json",
                 "LICENSE": "LICENSE", "NOTICES.md": "NOTICES.md"}
FORBIDDEN = re.compile(
    r"(^|/)(saves|disc|cache|diagnostics|overlay_captures[^/]*|settings\.toml|state\.toml|keybinds\.ini|input\.ini"
    r"|disc\.cfg|HANDOFF\.md)(/|$)|\.(pdb|map|log|cue|iso|img|chd|mcd|mcr|pst|7z|c|cpp|o|a)$", re.I)

sys.path.insert(0, str(ENGINE / "tools"))
from package_title_release import PackagingError, payload_gates  # noqa: E402


def fail(message):
    sys.exit("package_release: " + message)


def copy(source, target):
    if not source.is_file():
        fail(f"{source} is missing; build the release first")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def files_in(folder):
    return {p.relative_to(folder).as_posix(): p for p in sorted(folder.rglob("*")) if p.is_file()}


def check_build_is_current():
    """The build must hold the package and the sources as they are in the repository."""
    repo = files_in(ROOT / "mods/preloaded/packages/slps-00016.english")
    built = files_in(BUILD / ENGLISH)
    if repo.keys() != built.keys() or any(repo[n].read_bytes() != built[n].read_bytes() for n in repo):
        fail("the bundled English package differs from the repository; rebuild the release")
    exe = BUILD / EXE
    if not exe.is_file():
        fail(f"{exe} is missing; build the release first")
    sources = [p for d in ("src", "translations", "aot", "seeds") for p in (ROOT / d).rglob("*") if p.is_file()]
    newer = [p for p in (*sources, ROOT / "game.toml", ROOT / "title.toml")
             if p.name != "pp95_graphics_en.toml" and p.stat().st_mtime > exe.stat().st_mtime]
    if newer:
        fail(f"{newer[0].relative_to(ROOT)} is newer than the build; rebuild the release")


def toolchain():
    cache = (BUILD / "CMakeCache.txt").read_text(encoding="utf-8", errors="replace")
    match = re.search(r"^CMAKE_C_COMPILER:\w+=(.+)$", cache, re.M)
    if not match:
        fail("the release build does not name its compiler")
    return Path(match.group(1).strip()).parents[1]


def stage_licenses(stage):
    """Notices for everything linked into the program or shipped beside it."""
    out, tools, ui = stage / "licenses", toolchain(), ROOT / "recomp-ui"
    for notice in sorted((ENGINE / "runtime/licenses").iterdir()):
        copy(notice, out / notice.name)
    for name in ("LICENSE", "PERMISSIONS.md", "THIRD_PARTY_ATTRIBUTION.md"):
        copy(ENGINE / name, out / ("psxrecomp-" + name))
    copy(ENGINE / "external/shared-cores/recomp-compression-core/LICENSE", out / "recomp-compression-core-LICENSE")
    copy(ui / "LICENSE", out / "recomp-ui-LICENSE")
    for sub in ("fonts", "img"):
        copy(ui / "assets/common" / sub / "NOTICE.md", stage / "assets" / sub / "NOTICE.md")
    copy(tools / "LICENSE.TXT", out / "LLVM-LICENSE.txt")
    copy(tools / "deps/share/licenses/SDL3/LICENSE.txt", out / "SDL3-LICENSE.txt")
    for notice in sorted((tools / "x86_64-w64-mingw32/share/mingw32").glob("COPYING*")):
        copy(notice, out / ("MinGW-w64-" + notice.name))
    zlib = (tools / "deps/include/zlib.h").read_text(encoding="utf-8")
    (out / "zlib-LICENSE.txt").write_text(zlib.split("*/", 1)[0] + "*/\n", encoding="utf-8", newline="\n")


def check_stage(stage):
    bad = [name for name in files_in(stage) if FORBIDDEN.search(name)]
    if bad:
        fail("must not be packaged: " + ", ".join(bad))
    try:
        payload_gates(stage, "windows", EXE)
    except PackagingError as error:
        fail(str(error))
    program = (stage / EXE).read_bytes().lower()
    for folder in (str(ROOT), str(Path.home())):
        for spelling in {folder, folder.replace("\\", "/")}:
            if any(spelling.lower().encode(codec) in program for codec in ("utf-8", "utf-16-le")):
                fail("the program contains a path of this computer")
    manifest = json.loads((stage / "recomplauncher.json").read_text(encoding="utf-8"))
    if not any((stage / program).is_file() for program in manifest["start"]["program"]):
        fail("recomplauncher.json starts a program that is not in the package")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", default="1.0.0")
    parser.add_argument("--out", type=Path, default=ROOT / "build/dist")
    args = parser.parse_args()
    version = args.version.removeprefix("v")
    if not re.fullmatch(r"\d+\.\d+\.\d+(-[0-9A-Za-z.]+)?", version):
        fail("the version must look like 1.0.0")
    check_build_is_current()

    stage = args.out / "stage" / TOP
    if stage.exists():
        shutil.rmtree(stage)
    for name in RUNTIME_FILES:
        copy(BUILD / name, stage / name)
    for tree in RUNTIME_TREES:
        shutil.copytree(BUILD / tree, stage / tree)
    for name, source in PROJECT_FILES.items():
        copy(ROOT / source, stage / name)
    subprocess.run([sys.executable, str(ENGINE / "tools/mod_channel_filter.py"), str(stage / "mods/bundled"), "--quiet"],
                   check=True)
    stage_licenses(stage)
    check_stage(stage)

    archive = args.out / f"PowerPro95-recomp-v{version}-win64.zip"
    staged = files_in(stage)
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, path in staged.items():
            z.write(path, f"{TOP}/{name}")
    with zipfile.ZipFile(archive) as z:
        if z.testzip() or sorted(z.namelist()) != sorted(f"{TOP}/{name}" for name in staged):
            fail(f"{archive} is damaged")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    Path(str(archive) + ".sha256").write_text(f"{digest}  {archive.name}\n", encoding="ascii", newline="\n")
    shutil.rmtree(stage.parent)

    built = (BUILD / "psx_game_version.txt").read_text(encoding="utf-8").strip()
    if built != version:
        print(f"note: the program was built as version {built} (see VERSION), not {version}")
    print(f"{archive}: {archive.stat().st_size / 1e6:.1f} MB, {len(staged)} files")


if __name__ == "__main__":
    main()
