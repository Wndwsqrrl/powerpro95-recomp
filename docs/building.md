# Building on Windows

Put your disc image (`.cue` and `.bin`) in `disc/`, which Git ignores. It must be the [supported version](https://github.com/Wndwsqrrl/powerpro95-recomp#supported-game-version).

You need Git, Python 3, CMake 3.20 or later, Ninja and a C/C++ compiler.
psxrecomp's [build requirements](https://github.com/RetroPortingToolKit/psxrecomp#build-requirements)
describe a ready-made toolchain.

Get the source with its submodules. From a clone of this repository:

```powershell
git submodule update --init --recursive
```

Build (the code is generated from your disc):

```powershell
python tools/build.py "disc/Jikkyou Powerful Pro Yakyuu '95 (Japan) (Rev 1).cue" --mode release
```

The result is `build/release/PowerPro95.exe`. Use `--mode quick` for faster
development builds, which go to `build/quick`.

*'95 Kaimakuban* (SLPS-00067) lives in `kaimakuban/` and shares the engine. Put its
disc in `kaimakuban/disc/` and build it with:

```powershell
python tools/build.py "kaimakuban/disc/Jikkyou Powerful Pro Yakyuu '95 - Kaimakuban (Japan).cue" --title kaimakuban --mode release
```

The result is `kaimakuban/build/release/PowerPro95Kaimakuban.exe`. It uses the same English
package. Its own player names and artwork layout are in
`translations/pp95k_players_en.toml` and `translations/pp95k_graphics_en.toml`.

To pack the release build into a portable zip in `build/dist`:

```powershell
python tools/package_release.py --version 1.0.0
```

## Repository layout

| Path | Contents |
| --- | --- |
| `src/` | The English text and player name code |
| `translations/` | The translated text, names and artwork layout |
| `mods/preloaded/` | The English package, with its artwork |
| `game.toml`, `title.toml`, `seeds/`, `aot/` | How the disc is recompiled |
| `assets/` | The program icon |
| `kaimakuban/` | How *'95 Kaimakuban* is recompiled |
| `tools/` | Build, packaging and translation tools |
| `packaging/` | Files for release packages |
| `recomplauncher.json` | Setup and settings for RecompLauncher |
| `psxrecomp/`, `recomp-ui/` | The engine and its interface (submodules) |
