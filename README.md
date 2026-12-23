# FM27 Swiss football pyramid 2026/27

Editor file for the Football Manager 27 pre-game editor that builds the Swiss football pyramid for 2026/27 as published by the SFV
(Super League down to the regional 5. Liga), plus the cups. Intended as a base for community extensions (real squads, real stadiums,
corrections).

- `SFV_Schweiz_2026-27_v1.0.fmf` – the editor file (load it in the pre-game editor, game version FM27).
- `INDEX.md` – every league with its clubs, IDs, reputation and the added players. Readable without the editor.
- `docs/index.html` – searchable, sortable club and player index (single static page; open locally or via GitHub Pages).
- `docs/LEAGUES.md` – league overview with club counts and promotion/relegation places.
- `data/clubs.csv`, `data/players.csv` – the same data as CSV.
- `docs/promotion_relegation.csv` – promotion/relegation places per group (SFV Modalitäten, Art. 2.5).
- `tools/` – scripts that generate the CSVs and the index.

## Contents

- Levels 2–5 (2. Liga Interregional, 2. Liga, 3. Liga, 4. Liga, 5. Liga): 181 regional groups, all clubs of the SFV active lists.
  Clubs that did not exist in the game database were created as new clubs without squad (reputation: 2. Liga 1800, 3. Liga 1400,
  4. Liga 1000, 5. Liga 700). Second/third teams are linked to their parent club as reserve teams.
- Competition levels: 2. Liga Interregional = 5, 2. Liga = 6, 3. Liga = 7, 4. Liga = 8, 5. Liga = 9. One parent competition per level,
  per-group promotion/relegation places set from the SFV rules.
- 1. Liga Classic: 3 groups of 16. Promotion league: 18 teams, 1 up, 2 down. Super/Challenge League: as in the base database.
- Cups: 38 cup records (regional and national, men and women; rules for 20 of them).
- 310 players: top 3 scorers of every new 2. Liga club, top 2 of every new 3. Liga club, derived from the 2025/26 scorer lists.
  **Names and clubs are real, everything else is estimated**: nationality Switzerland, birth year 1991–2004, position and
  CA/PA derived from goals and league level, amateur contract until 2029. Not full squads. Replace them with real data where you have it.
  The invented birth dates are only inside the `.fmf`, they are deliberately not published in the CSV/index.

## Known limits

- The Super League / Challenge League relegation play-off cannot be modelled in the editor rules.
- 1. Liga promotion play-off: 6 clubs / 2 promoted (real: 8 clubs); the engine needs a count divisible by the 3 groups.
- Club short names were not unified; the editor has no filter for them.
- `INDEX.md` / the CSVs were built from editor screenshots (OCR) and the build plans, not by decoding the `.fmf`.
  About 800 reserve-team entries come from the plan only (no editor ID). Names marked `ocr-cleaned` in `name_quelle` may be slightly off.
- The file passes the editor's rules check and a season-start test (no errors). It has not been played through multiple seasons.

## Loading

Copy the file to `Documents/Sports Interactive/Football Manager 27/editor data/` and open it in the pre-game editor.

## Contributing

See `CONTRIBUTING.md`. Corrections to club data, stadiums and real squads are welcome.

## Disclaimer

Unofficial fan project, not affiliated with the SFV or Sports Interactive. Football Manager is a trademark of Sports Interactive.
Player names come from public league scorer lists; all player attributes are invented estimates, not statements about real people.
Licensed under MIT (see `LICENSE`) for the tools and the data compiled here; the `.fmf` is an editor add-on for the game.
