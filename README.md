# Power Pro '95 Recomp

[![Download](https://img.shields.io/github/v/release/Wndwsqrrl/powerpro95-recomp?include_prereleases&style=for-the-badge&label=Download&logo=windows&logoColor=white&color=C8202C&labelColor=0B2038)](https://github.com/Wndwsqrrl/powerpro95-recomp/releases/latest) [![Total downloads](https://img.shields.io/github/downloads/Wndwsqrrl/powerpro95-recomp/total?style=for-the-badge&label=downloads&color=E0B14F&labelColor=0B2038)](https://github.com/Wndwsqrrl/powerpro95-recomp/releases) [![License: MIT](https://img.shields.io/badge/License-MIT-3A8763?style=for-the-badge&labelColor=0B2038)](LICENSE) [![Platform: Windows x64](https://img.shields.io/badge/Platform-Windows%20x64-245A91?style=for-the-badge&labelColor=0B2038)](docs/getting-started.md)

<a href="https://recomplauncher.com"><picture><source media="(prefers-color-scheme: dark)" srcset="https://recomplauncher.com/assets/press/launcher/badge-light.svg"><img alt="Get it on RecompLauncher" src="https://recomplauncher.com/assets/press/launcher/badge-dark.svg" height="48"></picture></a>

A native Windows port of **Jikkyou Powerful Pro Yakyuu '95** (実況パワフルプロ野球'95) for PlayStation, made by static recompilation with [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), with an English translation you can switch off.

**Windows x64 · OpenGL · English / 日本語 · No BIOS needed**

<p align="center">
  <img src="docs/images/batting.png" alt="Nomura of the Hiroshima Carp takes a slider for a strike, with the English match display" width="720">
</p>

<p align="center"><em>Hiroshima vs. Kintetsu at Fujiidera Stadium, with English text and graphics.</em></p>

[Releases](https://github.com/Wndwsqrrl/powerpro95-recomp/releases) · [Getting started](docs/getting-started.md) · [Known issues](docs/known-issues.md) · [Build from source](docs/building.md) · [Report an issue](https://github.com/Wndwsqrrl/powerpro95-recomp/issues)

## A look inside

| Choose your mode | Set your lineup |
| :---: | :---: |
| [![English main menu](docs/images/main-menu.png)](docs/images/main-menu.png) | [![Hiroshima lineup with English names and positions](docs/images/lineup.png)](docs/images/lineup.png) |
| Versus, Pennant, Scenario and Sound | Batting order, bench and bullpen |

| Pick the matchup | Take on a scenario |
| :---: | :---: |
| [![Hiroshima Carp against Kintetsu Buffaloes](docs/images/matchup.png)](docs/images/matchup.png) | [![Scenario select with the Walk-Off Homer! scenario](docs/images/scenario-select.png)](docs/images/scenario-select.png) |
| All 12 clubs of the 1994 season, plus two all-star teams | 12 situations to turn around |

[View more gameplay and menus](docs/screenshots.md).

## What this project includes

- The game running as a native Windows program, drawn at 4x resolution by default.
- English menus, team names, stats, memory card messages, match display and player names.
- The original Japanese title logo, menu wallpaper, team flags and stadium adverts, kept on purpose.
- Keyboard and controller support for Xbox, PlayStation, Switch Pro and other gamepads.
- Save states, fast forward, an optional CRT filter and fullscreen.

| English | Original Japanese |
| :---: | :---: |
| ![Main menu in English](docs/images/main-menu.png) | ![Main menu in Japanese](docs/images/main-menu-japanese.png) |

English text and English graphics can be turned on or off separately. See [the translation](docs/translation.md).

## Quick start

You need your own copy of the **Japanese PlayStation disc** (SLPS-00016, Rev 1) as a `.cue` and `.bin`. No game data is included here or in the downloads.

1. Download the zip from [Releases](https://github.com/Wndwsqrrl/powerpro95-recomp/releases) and extract all of it to a folder of its own.
2. Start **PowerPro95.exe** and choose your `.cue` file when it asks.

That is the whole setup. The disc is remembered, so from then on the game starts straight away.

Using [RecompLauncher](https://recomplauncher.com)? It checks your disc, starts the game and has all the settings: English on or off, window, resolution, screen filter, volume and keyboard.

## Controls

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

In the menus, **Circle confirms** and **Cross goes back**, as on Japanese consoles. Press **F10** while playing for fullscreen, window size and volume. [More keys and settings](docs/getting-started.md#settings).

## Supported game version

| Field | Supported value |
| --- | --- |
| Platform / region | PlayStation / Japan |
| Serial | SLPS-00016 (Rev 1) |
| Data track size | 146,409,648 bytes |
| MD5 | `5ccb0070440fc50c618b26c3c53cd3b5` |
| SHA-1 | `6e6d26fb587c79a70867f67e3454009545f7d1c0` |

Other versions of the disc are not supported.

## Help improve the port

For a crash or gameplay problem, [open an issue](https://github.com/Wndwsqrrl/powerpro95-recomp/issues) with the release version, the mode and what you did. For a translation problem, add a screenshot and say where it appears. Please do not attach disc images or BIOS files.

## Acknowledgements

Built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) and [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui), with [OpenBIOS](https://github.com/grumpycoders/pcsx-redux) and [SDL3](https://www.libsdl.org).

## Notices

This is an unofficial fan project, unaffiliated with KONAMI or the game's rights holders. The code in this repository is under the [MIT License](LICENSE). psxrecomp has its own [noncommercial license](https://github.com/RetroPortingToolKit/psxrecomp/blob/master/LICENSE), which also covers the built program. See [NOTICES](NOTICES.md).
