# Build notes

- Never save after the editor's "Wettbewerbe überprüfen" season test: it moves promoted/relegated teams in the in-memory database.
  Reload the saved file after a test.
- Clubs copied from another club inherit its league field; always set the league afterwards.
- Reserve rows with "Löschen": if two rows are selected, both are deleted; deselect the other row first.
- Player creation in the editor: no import. Copy a template person (Personen > Kopieren), set names, birth date, club, CA/PA, position.
  Empty attributes are auto-filled from CA/PA and role.
- Typing umlauts via xdotool can silently drop characters: verify names afterwards.
