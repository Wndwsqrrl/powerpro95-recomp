English replacement artwork for the "English Graphics" feature, in DuckStation texture-replacement format (see psxrecomp/docs/DUCKSTATION_TEXTURE_FORMAT.md). Files in replacements/ keep the dumped filenames.

- team-panels/: the four disc blocks holding all 14 team-name panels (Versus pre-game).
- stadium-panels/: the 11 stadium titles, the shared info body (Lines / Center / Surface) and the natural-grass overlay (stadium select).

- menus/: mode banners, buttons, pills, position badges and bench headers (main menu, Versus and lineup screens), in every palette the game draws them with.
- match/: the match HUD labels, umpire calls, pitch names, play results and the team names of the pre-game scene.
- substitutions/: the in-match time-out screens (pitching, fielding, pinch hitter and pinch runner).
- frontend/: Sound Select, the Versus options, the pennant screens (settings, schedule, standings, rankings, player stats) and the pitcher and player lineup screens, and Scenario mode (info panel, cleared stamp and result screens).
- kaimakuban/: the art *'95 Kaimakuban* (SLPS-00067) repacked, redrew or added (main menu, Camp mode, controller screen, match labels), drawn from translations/pp95k_graphics_en.toml, plus its copy of the Giants and Tigers team panel.

The panels are made from the dumps with tools/make_panel_art.py; menus/, match/, substitutions/ and frontend/ are drawn from translations/pp95_graphics_en.toml with its --sheets mode (font: Arial Black, rendered only).
