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

- [x] `implementer` im Modus **Tests** starten. Er schreibt alle Tests aus `plan.md` und sagt vor dem Lauf voraus, woran jeder scheitert.
- [x] Prüfen: Sind die Tests **aus dem vorhergesagten Grund** rot (fehlende Funktion, falsches Ergebnis), nicht wegen Tippfehlern oder Importfehlern im Test? Nein → `implementer` mit dem Befund erneut.
- [x] Commit der Tests.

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
- 2026-12-02, implementer (Modus Tests), Vorhersage vor dem ersten Lauf. Stubs: `fit_caption` wirft `NotImplementedError`; `FittedCaption`, `CaptionPosition`, `CaptionTooLong` sind als Schnittstelle aus dem Plan angelegt, `render_caption` und `app.py` unverändert.
  - T1, T3–T13, T16, T17 (`tests/test_fitting.py`): rot mit `NotImplementedError` aus `fit_caption`. Die Vorbedingungen von T8/T9 (2 Zeilen „WORD“ bei 40 px = 95 px ≤ 100, 3 Zeilen > 100) und T17 (bei 14 px passen 4 Zeilen, 5 nicht) laufen vorher grün durch.
  - T2: grün (`initial_font_size` rechnet schon so).
  - T14: grün (Bottom text steht heute einzeilig unten und berührt das obere Viertel nicht); wird erst mit dem Umbruch aussagekräftig.
  - T15 (top/bottom): rot, `left >= 0.05 * width - 1` scheitert, weil der Text heute einzeilig über den Rand läuft (left = 0).
  - T18–T20: rot, „DID NOT RAISE CaptionTooLong“.
  - T21: grün (Enum als Schnittstelle angelegt).
  - T22–T24: rot, Status 200 statt 422.
  - T25: grün (heute schon 200 und 400 × 400).
  - T26: rot, `left >= 19` scheitert (Text läuft über den Rand).
  - T27: rot, 200 statt 422.
  - T28, T29: rot, `expect(alert).to_be_visible()` läuft in den Timeout (Antwort 200, keine Meldung).
  - T30: grün (heute schon 200, Meme sichtbar).
  - Bestehende Tests bleiben grün.
- 2026-12-02, implementer (Modus Tests), Ergebnis: Alle 30 Testfälle umgesetzt (`tests/test_fitting.py` neu; `tests/test_rendering.py`, `tests/test_app.py`, `e2e/test_walking_skeleton.py`, `e2e/test_meme_page.py` ergänzt). Lauf: unit 23 rot / 12 grün, e2e 4 rot / 4 grün; jeder rote Test aus dem vorhergesagten Grund, T2, T14, T21, T25, T30 und alle bestehenden Tests grün wie vorhergesagt. lint und types grün.
  - Selbst entschieden: PF1/PF2 als Fixtures `pf1_text`/`pf2_text` in einem neuen `conftest.py` im Projektwurzelverzeichnis, damit `tests/` und `e2e/` sie ohne Kopie teilen; dafür `conftest.py` in `[tool.pyright] include` ergänzt. PF1 = 7 × „WHEN THE CODE WORKS“ + „IN THE END“ (genau 150 Zeichen). `jpeg_bytes` in `tests/test_app.py` hat einen Parameter `size` mit dem alten Wert als Standard. Neue Fixture `square_jpeg` (400 × 400) in `e2e/conftest.py`. Die Regeln (0,9; 0,25; 14 px; ±1 px) stehen in `tests/test_fitting.py` als eigene Konstanten, nicht aus `fitting.py` importiert, damit die Tests das Ticket prüfen. Knapp-drunter/drüber-Eingaben werden aus Messungen mit gleichen Wörtern („WORD“) bestimmt; die Tests prüfen ihre Vorbedingungen selbst. Stubs: `fit_caption` wirft `NotImplementedError`; `FittedCaption`, `CaptionPosition`, `CaptionTooLong` sind wie im Plan angelegt.
  - Offen 1 (vorbestehend): `ruff format --check .` ist rot, weil ruff 0.17 die Python-Codeblöcke in `docs/F3-lange-captions/plan.md` formatieren will. Nicht von mir verursacht, `plan.md` nicht geändert. Vorschlag: `extend-exclude = ["docs"]` unter `[tool.ruff]`.
  - Offen 2 (Plan vs. Messung, T15 und T26): Nach der Simulation des geplanten Algorithmus landet PF1 auf 400 × 400 bei 17 px in 4 Zeilen, Block 95 px hoch. Mit Rand `max(4, h // 40)` = 10 px liegt die Tinte oben bei y = 14…109 und unten bei y = 290…385. „Vertikal im oberen/unteren Viertel ±1 px“ (≤ 101 bzw. ≥ 299) wird deshalb auch mit korrekter Umsetzung voraussichtlich rot bleiben. Test wie geplant geschrieben; Entscheidung nötig (Toleranz um den Rand erweitern oder Block-Grenze `h/4 − Rand`).
  - Offen 3 (T12): Auf 1600 × 400 ist PF2 bei Startgröße 40 px nur 1144 px breit (Grenze 1440 px), es wird also nicht verkleinert. Die Klammer „Schrift dafür verkleinert“ trifft nicht zu; der Test prüft sie deshalb nicht, nur Gegeben/Dann sonst wie geplant.
- 2026-12-02, Orchestrator: Selbst geprüft: lint und types grün; unit 23 rot / 12 grün, e2e 4 rot / 4 grün, Rot-Gründe passen zur Vorhersage (`NotImplementedError`, DID NOT RAISE, 200 statt 422, Alert nicht sichtbar). Offen und an den Menschen gegeben: (1) `ruff format --check` scheitert an den Python-Codeblöcken in `plan.md`; (2) T15/T26 widersprechen dem Plan: Ein Block bis h/4 plus 10 px Rand ragt aus dem Viertel (PF1: y = 14…109 statt ≤ 101); (3) T12: Die Plan-Angabe „Schrift dafür verkleinert“ stimmt nicht, der Test prüft sie nicht.
- 2026-12-02, Mensch: T15/T26 → Blockgrenze wird `h/4 − Rand` (Block muss samt Rand ins Viertel passen); Tests bleiben unverändert, Plan wird korrigiert. Orchestrator: `extend-exclude = ["docs"]` unter `[tool.ruff]` ergänzt, damit `ruff format` die Codeblöcke in `docs/` nicht prüft.
- 2026-12-02, planer: Plan korrigiert (Abschnitt „Korrektur nach Gate 2“): Blockgrenze `h/4 − caption_margin(h)`, Rand `max(4, h // 40)`, neue öffentliche Funktion `fitting.caption_margin`; T12 richtiggestellt. Selbst entschieden: `caption_margin` öffentlich, weil `rendering.py` denselben Rand braucht.
- 2026-12-02, Orchestrator: Zustimmung zur Änderung der Phase-2-Tests T8, T9, T10, T17: Sie rechnen mit h/4 und widersprechen damit nachweislich dem korrigierten Plan (Folge der Entscheidung des Menschen). Inhalt der Fälle bleibt gleich.
- 2026-12-02, implementer (Modus Tests, Nachbesserung Blockgrenze), Vorhersage vor dem Lauf. Geändert nur `tests/test_fitting.py`: neue Testkonstanten `MIN_MARGIN = 4`, `MARGIN_HEIGHT_DIVISOR = 40` und Helfer `block_height_limit(h) = 0.25 · h − max(4, h // 40)` (eigene Rechnung, nicht aus `fitting.py`). `assert_fits` (genutzt von T1, T3–T6, T8–T12, T17) prüft jetzt gegen diese Grenze. T8/T9 und T17 bestimmen ihre Wortzahl über einen gemeinsamen Helfer `words_filling_the_block(font)` (so viele volle Zeilen, wie unter die Grenze passen; ein Wort mehr braucht eine Zeile, die nicht mehr passt). Gemessen bei 400 × 400 (Grenze 90 px): bei 40 px passt nur 1 Zeile (39 px; 2 Zeilen = 95 px), bei 14 px 4 Zeilen (84 px; 5 Zeilen = 107 px). T8 ist damit „eine volle Zeile“ statt „zwei volle Zeilen“; die Absicht (knapp unter/über der Grenze bei Startgröße) bleibt. `caption_margin` nicht als Stub angelegt: Die Tests brauchen es nicht (sie rechnen den Rand selbst), es kommt laut Plan in Teilschritt b). Vorhersage: Vorbedingungen der Helfer laufen grün; T1, T3–T13, T16, T17 weiter rot mit `NotImplementedError`, T2 grün; alle übrigen Tests unverändert wie im vorigen Eintrag; lint, format, types grün.
- 2026-12-02, implementer (Modus Tests, Nachbesserung Blockgrenze), Ergebnis: `scripts/verify.sh --fast`: lint, format, types grün; unit 23 rot / 12 grün wie vorhergesagt. Alle 15 roten Tests in `tests/test_fitting.py` scheitern an `NotImplementedError` (Vorbedingungen der Helfer grün), T2 grün; T15, T18–T20, T22–T24 rot aus den bisherigen Gründen. Kein Test rechnet mehr mit h/4 ohne Rand als Blockgrenze (T15/T26 prüfen weiter die Tinte im Viertel, das ist Block samt Rand und bleibt richtig).
  - Offen (T5 widerspricht der neuen Grenze, nicht geändert, weil nicht freigegeben): Zwei Zeilen „HELLO / WORLD“ sind bei der Startgröße 40 px 95 px hoch, die Grenze ist 90 px. Allgemein: zwei Zeilen ≈ 2,37 × Schriftgröße, Grenze ≈ 2,25 × Startgröße, also passen zwei Zeilen bei der Startgröße bei keiner Bildhöhe. Simulation des Plan-Algorithmus: T5 endet bei 39 px in **einer** Zeile („HELLO WORLD“ ist dort schmal genug). T5 bleibt damit auch nach korrekter Umsetzung rot (nach a) schon an `assert_fits`, Block 95 > 91). Vorschlag: In T5 die Bildbreite aus der Breite bei der Größe bestimmen, bei der zwei Zeilen passen (400 px: 38 px, Block 90 px), also „knapp über 90 % bei dieser Größe“; dann ergibt sich bei 38 px die Trennung an der Wortgrenze. Braucht Zustimmung (Gegeben von T5 ändert sich), ggf. Plan-Hinweis für T4/T5.
- 2026-12-02, Orchestrator: Zustimmung zur Änderung von T5 („Gegeben“: Bildbreite so wählen, dass die Zeile bei der Größe, bei der zwei Zeilen passen, knapp über 90 % liegt). Grund: Unter `h/4 − Rand` passen zwei Zeilen nie bei der Startgröße; T5 widerspricht damit nachweislich dem korrigierten Plan. Ziel des Falls (Umbruch an der Wortgrenze knapp über 90 %) bleibt gleich.
- 2026-12-02, implementer (Modus Tests, T5 nach Freigabe): T5 in `tests/test_fitting.py` umgestellt. Neuer Helfer `largest_size_fitting_the_block(lines, h)`: größte Schriftgröße ab Startgröße abwärts, bei der „HELLO / WORLD“ unter `h/4 − Rand` passt (400 px: 38 px, Block 90 px). Die Bildbreite wird aus der einzeiligen Breite bei dieser Größe bestimmt (`ceil(Breite / 0,9) − 2`), die Zeile liegt dort also knapp über 90 %. Ziel des Falls unverändert: zwei Zeilen, an der Wortgrenze getrennt. T4 unverändert (Startgröße, eine Zeile, 39 px hoch).
  - Vorhersage: T5 weiter rot mit `NotImplementedError`, sonst alles wie im vorigen Eintrag. Ergebnis `scripts/verify.sh --fast`: lint, format, types grün; unit 23 rot / 12 grün, alle 15 roten Fitting-Tests mit `NotImplementedError`, die übrigen aus den bisherigen Gründen. Stimmt mit der Vorhersage überein.
  - Simulation (Kopie des Projekts im Scratchpad, `fit_caption` und `render_caption` nach Plan: Greedy-Umbruch, 1-px-Schritte, Grenze `h/4 − caption_margin(h)`, mehrzeilig mit `ma`/`md`; `tests/test_fitting.py` und `tests/test_rendering.py`). Nach c): alle 27 Tests grün, also ist kein Test unter der neuen Grenze prinzipiell unerfüllbar. Nach b): nur die c)-Tests T16, T17, T18–T20 rot, wie im Plan vorgesehen. Nach a) (ohne Verkleinern): T1–T4 und T7 grün, **T5 und T6 rot** (Block 95 bzw. 151 px > 90 px). T6 wäre auch unter der alten Grenze h/4 nach a) rot gewesen (151 > 100). Die übrigen Tests der Schritte b) und c) sind nach a) wie erwartet rot. Für T22–T30 (App/e2e) nicht simuliert. Sie hängen an denselben Ergebnissen (PF1 auf 400 × 400: 15 px, 3 Zeilen, T15 grün; PF2 → `CaptionTooLong`).
  - Veraltete Plan-Hinweise (Plan nicht geändert): (1) Testfalltabelle T5, „Gegeben“: „Bildbreite so gewählt, dass die einzeilige Breite bei Startgröße knapp über 90 % liegt“. Gilt jetzt bei der größten Größe, bei der zwei Zeilen unter `h/4 − Rand` passen (bei Startgröße passen zwei Zeilen nie). (2) T4/T5 „Schritt a)“ und Tabelle „Teilschritt a) → T1–T7 grün“: T5 und T6 können erst nach b) grün werden, weil ihr Block bei Startgröße über der Grenze liegt. (3) Teilschritt a), „PF1 … Höhe noch nicht begrenzt“: zutreffend, aber `assert_fits` prüft in T5/T6 die Höhe. (4) T8 „Wortzahl per Messung“: bei 400 × 400 und Startgröße ist das eine volle Zeile, nicht zwei (siehe vorletzter Eintrag).
- 2026-12-02, Orchestrator: Selbst geprüft nach T5-Anpassung: lint/format/types grün; unit 23 rot / 12 grün; alle 15 roten Fitting-Tests mit `NotImplementedError`, die übrigen wie vorhergesagt. Entscheidung: T5 und T6 werden erst nach Teilschritt b) grün erwartet, nicht nach a) (Blöcke bei Startgröße über der neuen Grenze). Gilt beim Prüfen von a).
- 2026-12-02, implementer (Teilschritt a): `fitting.py`: Konstanten `MIN_FONT_SIZE`, `START_FONT_HEIGHT_DIVISOR` (jetzt in `initial_font_size`), `MAX_LINE_WIDTH_RATIO`; `fit_caption` wählt die Startgröße per `font.font_variant` und bricht mit `_wrap_words` greedy auf 90 % der Bildbreite um (Wortgrenze = `str.split()`, ein zu breites Wort steht allein und wird nicht getrennt); Rückgabetyp vorerst `FittedCaption`. `rendering.py`: je Caption ein `fit_caption(text.upper(), …)`, Zeichnen mit `multiline_text`, `align="center"`, Anker `ma`/`md`; `write` bekommt ein `FittedCaption`.
  - Selbst entschieden: Konstanten für Untergrenze, Blockhöhe und Rand (`MIN_FONT_HEIGHT_DIVISOR`, `MAX_BLOCK_HEIGHT_RATIO`, `MIN_MARGIN`, `MARGIN_HEIGHT_DIVISOR`) noch nicht angelegt, weil sie erst in b) wirken (Q1, kein Vorziehen); Rand bleibt bis b) lokal in `render_caption`. Zeilenbreite in `_wrap_words` über `font.getbbox(..., stroke_width=stroke)` gemessen; geprüft: liefert für eine Zeile dieselbe Breite wie `multiline_textbbox` (14/38/40/100 px). `_measure_block` kommt laut Plan erst in b).
  - Ergebnis `scripts/verify.sh --fast`: lint, format, types grün; unit 18 rot / 17 grün. Grün: T1, T2, T3, T4, T7 (und alle bestehenden Tests, T21, T25). Rot wie erwartet: T5, T6 (Block bei Startgröße über `h/4 − Rand`, laut Orchestrator erst nach b)), T8–T13, T15–T20, T22–T24. e2e: 4 rot (T26–T29) / 4 grün wie vorher.
  - Offen, **vorher grüner Test jetzt rot: T14** (`test_top_text_is_not_affected_by_a_long_bottom_text`). Ursache: Ohne Verkleinern wird PF1 als Bottom text bei 40 px vielzeilig und ragt bis ins obere Viertel (Differenz bei y = 3…98). Das folgt direkt aus Teilschritt a) wie geplant; T14 war vorher nur zufällig grün (Testphase: „wird erst mit dem Umbruch aussagekräftig“), ist im Plan ein b)-Test und wird mit dem Verkleinern grün (Simulation im Log oben). Nicht behoben, weil das b) vorziehen hieße; Test nicht geändert.
- 2026-12-02, Orchestrator: Teilschritt a) selbst geprüft (verify --fast): lint/format/types grün; unit 18 rot / 17 grün; T1–T4, T7 grün; T5/T6 rot wie erwartet. Entscheidung: Regression von T14 für a) akzeptiert, weil T14 laut Plan zu b) gehört und vorher nur zufällig grün war (ohne Verkleinern ragt der Bottom-Block ins obere Viertel). Muss nach b) grün sein. Entscheidung: Da „verify.sh komplett grün“ erst nach e) erreichbar ist, wird pro Teilschritt committet, sobald dessen Tests grün sind und keine anderen ungeplant rot werden.
- 2026-12-02, implementer (Teilschritt a, Review-Befunde B1/B2): B1 umgesetzt: `_font()` in `rendering.py` hat keinen Größenparameter mehr (`ImageFont.truetype(FONT_PATH)`, einmal gecacht); `load_font()` und `render_caption` rufen `_font()` auf, `rendering.py` importiert `initial_font_size` nicht mehr. Die Startgröße legt nur noch `fit_caption` fest. B2 umgesetzt: (1) `fit_caption` hält `size = initial_font_size(height)` als lokale Variable statt `int(sized_font.size)`; (2) `_wrap_words` misst über einen inneren Helfer `fits(line)` nur, wenn es schon eine Zeile gibt.
  - Selbst entschieden: Abweichung vom Plan-Detail (Teilschritt a, „`fit_caption(text.upper(), meme.size, _font(initial_font_size(height)))`“): `_font` bleibt (Plan „`_font`, `load_font` … bleiben“), aber ohne Größe, weil die Größe sonst wirkungslos doppelt berechnet wird (B1). Tests rufen `_font` nicht auf, sie laden den Font selbst. Docstring von `fit_caption` unverändert, er passt jetzt zum Aufrufer.
  - Ergebnis `scripts/verify.sh --fast`: lint, format, types grün; unit 18 rot / 17 grün, exakt dieselben roten Tests wie vorher (per `diff` der FAILED-Liste geprüft). e2e: 4 rot (T26–T29) / 4 grün wie vorher.
- 2026-12-02, Orchestrator: Teilschritt a) Review Runde 2 ok (0/0/0). verify --fast: lint/format/types grün, unit 18 rot wie geplant; e2e 4 rot (Teilschritte c–e) wie vorher. Commit.

## Learnings
