# Getting started

## Requirements

- Windows 10 or 11, 64-bit.
- A graphics card with OpenGL 3.3 or later.
- Your own disc image of Jikkyou Powerful Pro Yakyuu '95 (Japan, Rev 1, SLPS-00016): a `.cue` file with its `.bin` beside it.

No PlayStation BIOS is needed. OpenBIOS is included.

## First start

1. Extract the whole zip to a folder you can write to, such as one in Documents. Do not start the game from inside the zip.
2. Open **PowerPro95.exe**.
3. Read the short message, select **OK** and choose your `.cue` file.

The choice is remembered, so later starts go straight into the game. If you move the disc image, the game asks for it again.

If Windows says it protected your PC, select **More info**, then **Run anyway**. The program is not code-signed.

## RecompLauncher

[RecompLauncher](https://recomplauncher.com) does the setup for you. It checks your disc, starts the game and has these settings on the game's page:

| Group | Settings |
| --- | --- |
| English | English text, English graphics |
| Picture | Window, resolution, screen filter |
| Sound | Volume |
| Controls | Keyboard |

## Controls

Controllers work without setup. The buttons are in the [README](https://github.com/Wndwsqrrl/powerpro95-recomp#controls).

| Key | Action |
| --- | --- |
| F10 or Ctrl+L | In-game menu: fullscreen, window size, volume |
| Alt+Enter | Fullscreen |
| F5 / Shift+F5 | Quick save / quick load |
| F7 | Save state menu |
| Tab (hold) / F9 | Fast forward / keep it on |
| Keypad + / - | Volume |

## Settings

Without RecompLauncher, the rest of the settings are in a separate window that only opens when you ask for it. In the game's folder, run:

```powershell
.\PowerPro95.exe --launcher
```

English Text and English Graphics are under **Mods**. Controller buttons, keyboard keys and video settings have their own pages.

Keyboard keys can also be changed in `keybinds.ini`, which the game writes on its first start.

## Saves

Memory cards are in the `saves` folder next to the program. When you update, extract the new version over the old one, or copy `saves`, `settings.toml` and `disc.cfg` to the new folder.

See [known issues](known-issues.md) for current limits.
