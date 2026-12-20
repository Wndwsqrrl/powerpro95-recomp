# Jikkyou Powerful Pro Yakyuu '95 Recompiled

A native PC port of *Jikkyou Powerful Pro Yakyuu '95* (PlayStation, Japan,
Rev 1, SLPS-00016), made by static recompilation with
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp). It includes an
optional English translation.

No game data is included. You need your own copy of the original disc.
OpenBIOS is built in, so no PlayStation BIOS image is needed.

## English translation

The `slps-00016.english` package is bundled and on by default. Each half can
be switched off (see [Settings](#settings)):

| Feature | What it does |
| --- | --- |
| English Text | Menu, team, stat, memory card and scenario text, and player names |
| English Graphics | Text baked into artwork: menus, team and stadium panels, match HUD, pennant and scenario screens |

English Graphics needs the OpenGL renderer, which is the default. Other
renderers show the original artwork.

The title logo, menu wallpaper, team flags and stadium adverts stay in
Japanese on purpose.

## Playing

1. Download the release zip and extract all of it to a folder of its own.
2. Start `PowerPro95.exe` and choose your disc image (`.cue`) when it asks.

That is the whole setup. The disc is remembered, so from then on the game starts
straight away. Memory cards are kept in the `saves` folder.

### RecompLauncher

The game also works with [RecompLauncher](https://recomplauncher.com), which
checks your disc, starts the game and has all of its settings: English text and
graphics, window, resolution, screen filter, volume and keyboard.

### Settings

Press F10 while playing for fullscreen, window size and volume.

Without RecompLauncher, the other settings are in a separate window that opens
only when you ask for it:

```powershell
.\PowerPro95.exe --launcher
```

English Text and English Graphics are under **Mods** there.

## Controls & Controller Support

Controllers work through SDL3: Xbox, PlayStation (DualShock and DualSense),
Switch Pro, and other XInput or DirectInput gamepads. The game sees a standard
PS1 Digital Controller. The keyboard works too.

| PS1 button | Controller | Keyboard |
| --- | --- | --- |
| D-pad | D-pad or left stick | Arrow keys |
| Cross | Bottom button (Xbox A) | X |
| Circle | Right button (Xbox B) | S |
| Square | Left button (Xbox X) | Z |
| Triangle | Top button (Xbox Y) | A |
| L1 / R1 | Shoulder buttons | Q / W |
| L2 / R2 | Triggers | E / R |
| Start | Start / Menu / Options / + | Enter |
| Select | Back / View / Share / - | Right Shift |

In the menus, Circle confirms and Cross goes back. Change keys in
RecompLauncher, or keys and buttons in the [settings window](#settings).

## Disc image

Use a `.cue`/`.bin` dump of the Japanese Rev 1 disc. The data track must match:

| | |
| --- | --- |
| Size | 146,409,648 bytes |
| MD5 | `5ccb0070440fc50c618b26c3c53cd3b5` |
| SHA-1 | `6e6d26fb587c79a70867f67e3454009545f7d1c0` |

For building, put it in `disc/`, which Git ignores.

## Building on Windows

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

To pack the release build into a portable zip in `build/dist`:

```powershell
python tools/package_release.py --version 1.0.0
```

## Editing the translation

| File | Contents |
| --- | --- |
| `translations/pp95_en.toml` | Text strings |
| `translations/pp95_players_en.toml` | Player names |
| `translations/pp95_graphics_en.toml` | Layout of the English menu, match and scenario artwork |

Text and name changes need a rebuild. To redraw the artwork (needs Pillow):

```powershell
python tools/make_panel_art.py --sheets translations/pp95_graphics_en.toml OUTDIR C:/Windows/Fonts/ariblk.ttf
```

Then copy the folders in `OUTDIR` into
`mods/preloaded/packages/slps-00016.english/1.0.0/textures/replacements/` and
rebuild.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by Konami.
The game and its trademarks belong to their owners. Do not share disc images
or builds that contain game data.
