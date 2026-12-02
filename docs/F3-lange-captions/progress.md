# F3 Lange Captions: Fortschritt

Ticket: `gh issue view 3 -R BoP-haeger/meme-generator-kata`
Ordner: `docs/F3-lange-captions/`
Branch: `feature/F3-lange-captions`

## Stand vor dem Start

- `scripts/verify.sh`: grün (lint, format, types, unit, e2e).
- `scripts/render_samples.py`: Der Text läuft heute in einer Zeile über beide Bildränder (z. B. `samples/pf1-150-chars-400x400.jpg`).
- Betroffener Code laut `AGENTS.md`: `src/meme_generator/fitting.py` (Schriftgröße), `src/meme_generator/rendering.py` (Zeichnen), `src/meme_generator/app.py` (422), eventuell `src/meme_generator/index.html` (Meldung).

## Checkliste

### Phase 1: Planen

- [x] `planer` starten, Auftrag: „Plan für <ticket>“. Er schreibt `plan.md` ohne Testfälle.
- [x] **Gate 1 (Mensch): Plan verifizieren.** Zeige dem Menschen den Pfad und die Eckdaten aus dem Bericht. WARTE auf Antwort.
- [x] Feedback? → `planer` mit dem Feedback erneut starten → zurück zu Gate 1.
- [x] `planer` starten, Auftrag: „Testfälle für <ticket> aus den Akzeptanzkriterien“. Er ergänzt `plan.md`.
- [x] Prüfen, dass jedes Akzeptanzkriterium in der Testfall-Tabelle mindestens einmal vorkommt (`grep` auf die AK-IDs).
- [x] **Gate 2 (Mensch): Testfälle verifizieren.** WARTE auf Antwort.
- [x] Feedback? → `planer` erneut → zurück zu Gate 2. (kein Feedback)
- [x] Commit `plan.md` und `progress.md`. Ab jetzt ist das der Checkpoint: Scheitert die Umsetzung, `git reset --hard` auf diesen Commit und neu ansetzen.

### Phase 2: Tests umsetzen

- [ ] `implementer` im Modus **Tests** starten. Er schreibt alle Tests aus `plan.md` und sagt vor dem Lauf voraus, woran jeder scheitert.
- [ ] Prüfen: Sind die Tests **aus dem vorhergesagten Grund** rot (fehlende Funktion, falsches Ergebnis), nicht wegen Tippfehlern oder Importfehlern im Test? Nein → `implementer` mit dem Befund erneut.
- [ ] Commit der Tests.

### Phase 3: Implementieren (pro Teilschritt aus `plan.md`)

Wiederhole für jeden offenen Teilschritt:

- [ ] `implementer` im Modus **Teilschritt <x>** starten (immer ein frischer Agent).
- [ ] `scripts/verify.sh --fast` selbst ausführen: Die Tests des Teilschritts müssen grün sein, keine vorher grünen Tests dürfen rot werden.
- [ ] `reviewer` starten mit Ticket-Nummer und Basis-Commit des Teilschritts.
- [ ] Befunde der Stufe „muss“ oder „sollte“? → `implementer` mit Pfad zu `review-findings.md` starten → zurück zum Review. Befunde, die du bewusst nicht umsetzt, mit Grund in `progress.md` notieren.
- [ ] `scripts/verify.sh` (komplett) grün → Commit → Teilschritt in `plan.md` abhaken.

**Abbruchregel:** Bleibt ein Teilschritt nach drei Implementer-Läufen rot oder im Review hängen, dann `git reset --hard` auf den letzten Commit und ein frischer `implementer` mit dem Hinweis „Prüfe jede Annahme einzeln, bevor du darauf aufbaust“. Scheitert auch das, frag den Menschen.

**Optional:** Ist ein Teilschritt offen in der Lösung (z. B. Layout), kannst du mehrere `implementer` parallel in eigenen Git-Worktrees starten und das beste Ergebnis übernehmen. Standard ist ein Implementer.

### Phase 4: Abnahme

- [ ] `uv run python scripts/render_samples.py` ausführen. Die Bilder landen in `samples/`.
- [ ] `acceptance.md` schreiben: Was wurde geändert (Dateien, je ein Satz), welche Entscheidungen haben die Agents selbst getroffen (aus `progress.md`), welche Risiken siehst du, welche Review-Befunde wurden bewusst nicht umgesetzt, wo liegen die Sample-Bilder.
- [ ] **Gate 3 (Mensch): Abnahme.** WARTE auf Antwort.
- [ ] Plan enthält falsche Angaben → zurück zu Phase 1, Gate 1.
- [ ] Konkrete Probleme an Umsetzung und Implementierung → Befunde nach `review-findings.md` → zurück zu Phase 3.
- [ ] Passt alles → Learnings aus dem menschlichen Feedback in `progress.md` festhalten. Was für künftige Tickets gilt, als Vorschlag für `AGENTS.md` oder `docs/review.md` formulieren und dem Menschen zeigen.
- [ ] Push nur auf ausdrückliche Freigabe.

## Log

Neueste Einträge unten. Jeder Eintrag: wer, was, selbst getroffene Entscheidungen.

- 2026-12-02, Orchestrator: Workflow gestartet. Entscheidung: Die Subagents `planer`/`implementer`/`reviewer` sind in der Session nicht registriert (Session läuft im Haupt-Checkout); sie werden als general-purpose-Agents gestartet, die ihre Rolle aus `.claude/agents/<name>.md` übernehmen und im Worktree `meme-generator-kata-F3` arbeiten.
- 2026-12-02, planer: `plan.md` geschrieben (Teilschritte a–e, ohne Testfälle). Selbst entschieden: „etwa“ = ganzzahlig abrunden (Start `max(14, h//10)`, Untergrenze `max(14, h//30)`); Messung mit Kontur und in Großbuchstaben; überlange Wörter werden nie getrennt, sondern die Schrift wird kleiner, sonst 422 (PF2 auf quadratischem Bild → 422); Zeilenumbrüche in der Eingabe = Leerzeichen; `index.html` vermutlich unverändert; zusätzlich AK0 (Top/Bottom unabhängig eingepasst). Offene Fragen an Gate 1: 422 für PF2 gewollt oder Silbentrennung? Meldung mit Angabe Top/Bottom?
- 2026-12-02, Gate 1 (Mensch): Frage 1 ok (überlanges Wort wird nicht getrennt; PF2 auf quadratischem Bild → 422). Frage 2: Die Meldung soll sagen, ob Top text oder Bottom text zu lang ist. Sonst freigegeben. Entscheidung Orchestrator: Weil der Rest freigegeben ist, kein erneutes Gate 1 nach der Nachbesserung; der Orchestrator prüft die Änderung selbst.
- 2026-12-02, planer: Gate-1-Feedback eingearbeitet. Selbst entschieden: `fit_caption` liefert `FittedCaption | None` statt zu werfen; `CaptionPosition` (StrEnum) und `CaptionTooLong(positions)` liegen in `rendering.py`; `render_caption` passt beide Captions ein und wirft einmal mit allen Positionen, die nicht passen; Meldung englisch, ohne Verb: „Too long for the image, even at the smallest font size: {positions}. Please shorten it.“ Orchestrator hat die Änderung per grep geprüft (Abschnitt „Entscheidungen aus Gate 1“, Teilschritte c–e, Selbstprüfungstabelle).
- 2026-12-02, planer: Testfälle T1–T30 ergänzt (25 unit, 5 e2e). Selbst entschieden: Passen misst der Test selbst mit `multiline_textbbox` (±1 px); „nichts abgeschnitten“ = Zeilen ergeben genau die Wörter der Eingabe; Grenzfall-Eingaben werden am Font gemessen; Testbilder per `Image.new`. Offene Frage: T11 (Untergrenze bei 449/450 px) ist schwach, T17 prüft die Untergrenze eigentlich.
- 2026-12-02, Orchestrator: grep auf die Testfall-Tabelle: 30 Zeilen; AK0 4, AK1 3, AK2 5, AK3 5, AK4 15, AK5 7, PF1 8, PF2 11, Gate 1 10. Alle abgedeckt.
- 2026-12-02, Gate 2 (Mensch): Testfälle freigegeben, T11 bleibt wie geplant. Plan ab jetzt eingefroren.

## Learnings
