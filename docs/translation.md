# English translation

The English package (`slps-00016.english`) is included and on by default. It has two parts, which can be turned on or off separately:

| Feature | What it does |
| --- | --- |
| English text | Menu, team, stat, memory card and scenario text, and player names |
| English graphics | Text drawn into the artwork: menus, team and stadium panels, match display, pennant and scenario screens |

Change them in RecompLauncher, or under **Mods** in the [settings window](getting-started.md#settings).

The title logo, menu wallpaper, team flags and stadium adverts stay in Japanese on purpose.

## Editing the translation

| File | Contents |
| --- | --- |
| `translations/pp95_en.toml` | Text strings |
| `translations/pp95_players_en.toml` | Player names |
| `translations/pp95_graphics_en.toml` | Layout of the English menu, match and scenario artwork |
| `translations/pp95k_players_en.toml` | Player names in *'95 Kaimakuban* |
| `translations/pp95k_graphics_en.toml` | Artwork *'95 Kaimakuban* added or redrew; it builds on the '95 layout |

Text and name changes need a rebuild. To redraw the artwork (needs Pillow):

```powershell
python tools/make_panel_art.py --sheets translations/pp95_graphics_en.toml OUTDIR C:/Windows/Fonts/ariblk.ttf
python tools/make_panel_art.py --sheets translations/pp95k_graphics_en.toml OUTDIR C:/Windows/Fonts/ariblk.ttf
```

Then copy the folders in `OUTDIR` into
`mods/preloaded/packages/slps-00016.english/1.0.0/textures/replacements/` and
rebuild.
