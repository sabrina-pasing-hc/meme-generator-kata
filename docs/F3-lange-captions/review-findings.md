# Review-Befunde F3-lange-captions, Basis 677bd96

Teilschritte d) und e), Runde 2. Diff `git diff 677bd96 -- src tests e2e` (uncommitted: `src/meme_generator/app.py`, `tests/test_app.py`, `e2e/test_meme_page.py`; `index.html` unverändert).

Geprüft: `scripts/verify.sh` komplett grün (lint, format, types, unit, e2e).

Mutationen in einer Kopie (danach gelöscht, Worktree unverändert):
- Zeile `if (body.message) return …` in `index.html` entfernt → neuer e2e-Test `test_too_long_top_text_shows_the_message_as_a_sentence` rot (1 failed, 4 passed); T28/T29 bleiben wie erwartet grün.
- `len(error.positions) > 1` zu `>= 1` geändert → neuer Unit-Test `test_caption_too_long_message_asks_to_shorten_one_or_both_texts` (Fall eine Caption, „it“) rot. Der Fall beider Captions („them“) deckt die andere Richtung ab.

## Status Runde 1

- **B1 [sollte] e2e-Tests merken rohes JSON nicht:** erledigt. Neuer Test in `e2e/test_meme_page.py:41-49` prüft den Alert-Text vollständig als Literal; T28/T29 wie entschieden unverändert. Per Mutation belegt (siehe oben).
- **B2 [sollte] Meldungsformat als Modulkonstante:** erledigt. Meldung steht als f-String direkt im `_error`-Aufruf (`src/meme_generator/app.py:73-78`), wie die übrigen Fehlermeldungen in `create_meme`.
- **B3 [Hinweis] „Please shorten it“ bei zwei Texten:** erledigt. „it“ bei einer, „them“ bei beiden Captions (`src/meme_generator/app.py:72`), beide Zweige mit Unit-Test (`tests/test_app.py:84-102`).

## Runde 2

Keine neuen Befunde.

Lenses durchgegangen:
- L1: AK4 („API antwortet mit 422 und die Seite zeigt die Meldung“) im Verhalten erfüllt; die Meldung nennt die Position(en) wie in Gate 1 verlangt.
- L2: eine Caption, die andere, beide zu lang: alle drei Fälle über die bestehenden Tests und den neuen Unit-Test abgedeckt.
- L3: jede neue Bedingung (Zweig `body.message` in der Seite, Einzahl/Mehrzahl) hat einen Test, der bei ihrem Fehlen rot wird (belegt).
- L4: Diff beschränkt sich auf den 422-Zweig und die zugehörigen Tests.
- L5/L6: Namen (`positions`, `pronoun`) sagen, was sie sind; keine wirkungslosen Zeilen; Meldungstext je Testdatei höchstens zweimal als Literal.

Bewusst nicht erneut gemeldet: Bisektion, Test für `MIN_MARGIN`, Stil-Hinweise aus b)/c), Änderung an T28/T29, „unter 76 px Höhe passt nichts“ (Risiko für die Abnahme).
