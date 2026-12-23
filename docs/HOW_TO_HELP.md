# How to help

You do not need to be a programmer. Pick what fits you.

## A. Report something (no tools needed)

Open an [issue](../../../issues/new/choose) and tell us: which club/league/player, what is wrong, what it should be, and a source (SFV, footstats,
club website). The editor ID from `INDEX.md` makes it easy to find the entry. Typical things:

- a club is in the wrong group or league, a club is missing or listed twice
- a stadium or a club name is wrong
- a promotion/relegation number does not match the SFV rules (`docs/promotion_relegation.csv`)
- a player name is wrong, the player has left, or you know the real position/age

## B. Improve the players (needs the FM27 editor)

The 309 players only have real name and club. If you know the real data:

1. Open the file in the editor: Datenbank → Personen, filter *Eindeutige ID* or *Name*.
2. Check/adjust nationality, birth date, position (Spielpositionen), CA/PA (Allgemein) and the contract (Vertrag).
3. Add real team mates the same way: *Neu → Spieler*, club via *Vertrag (Verein)*, contract type Amateur, team status Erste Mannschaft.
4. Send us the list (CSV/issue) or a new `.fmf` (see D).

## C. Improve the clubs (needs the editor)

Datenbank → Vereine: stadium (Stadion), reputation (Ansehen), colours, founding year, league. Reserve teams: club page → *Reservemannschaften*.

## D. Send a new `.fmf`

1. Start from the latest `SFV_Schweiz_2026-27_v1.0.fmf`.
2. Make your changes in the editor, run *Regeln überprüfen* (must be valid).
3. Optional but valuable: run *Wettbewerbe überprüfen → Neuen Test erstellen + Gehe zum Tag* for season 2026/27 and check for errors. **Do not save after
   that test**; reload your saved file instead.
4. Describe what you changed (issue or pull request). If you changed clubs/players, also update the rows in `data/*.csv` and run `python3 tools/validate.py`.

## E. Editor pitfalls we ran into

- Clubs copied from another club keep its league field; set the league afterwards.
- In *Reservemannschaften*, if two rows are selected "Löschen" deletes both; deselect first.
- Typing characters like ü or é through automation can silently drop them; always re-check names.
- Level numbers: 2. Liga Interregional = 5, 2. Liga = 6, 3. Liga = 7, 4. Liga = 8, 5. Liga = 9. Don't "fix" them to what the editor warns about.
- The Super League/Challenge League barrage and an 8-club 1. Liga play-off cannot be built with the editor rules.

## F. Wanted

See [`ROADMAP.md`](ROADMAP.md).
