# Contributing

- Open an issue or pull request with the club, league and source of the correction.
- Changes to the `.fmf` must be made in the FM27 pre-game editor. Before sending a new file, run "Regeln überprüfen" (must be valid)
  and the season-start test, then reload the saved file; never save after the test (see `docs/NOTES.md`).
- Keep `data/*.csv` and `INDEX.md` in sync: edit the sources, then run `tools/make_index.py`.
- Real player data: use only information from public sources and do not add private personal data (birth dates, addresses) of amateur players.
- Language: documentation and code in English.

See `docs/HOW_TO_HELP.md` for step-by-step instructions and `docs/ROADMAP.md` for open topics. Run `python3 tools/validate.py` before sending data changes.

## Releases

Every new version of the `.fmf` gets its own GitHub release (tag `vX.Y.Z`) with the file attached, so the newest version is always the latest release. Maintainers: update the version list in the README, then `cp SFV_Schweiz_2026-27.fmf SFV_Schweiz_2026-27_vX.Y.Z.fmf; gh release create vX.Y.Z SFV_Schweiz_2026-27_vX.Y.Z.fmf --title vX.Y.Z --notes "..."`.
