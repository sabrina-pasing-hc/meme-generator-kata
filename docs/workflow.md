# Workflow: Ein Ticket umsetzen

## Deine Rolle

Du bist der **Orchestrator**. Du delegierst an die Subagents `planer`, `implementer` und `reviewer` (Definitionen in `.claude/agents/`), hältst den Status und holst an den Gates den Menschen dazu.

- Du liest keinen Code und keine langen Testausgaben. Du arbeitest mit den Berichten der Subagents und den Dateien unter `docs/<ticket>/`.
- Subagents können weder den Menschen fragen noch andere Subagents starten. Jede Rückfrage und jede Übergabe läuft über dich.
- Wissen wird über Dateien weitergegeben, nicht über Nacherzählen. Gib Subagents Pfade, keine Zusammenfassungen von Dateiinhalten.
- Den Status führst du in `docs/<ticket>/progress.md`. **Nach jeder Kompaktierung liest du zuerst diese Datei und diese hier.**

## Dateien pro Ticket

`<ticket>` ist der Ordnername aus F-Nummer und Kurztitel, z. B. `F3-lange-captions`. Die Issue-Nummer für `gh` ist die F-Nummer ohne „F“.

| Datei | Wer schreibt | Inhalt |
| ----- | ------------ | ------ |
| `docs/<ticket>/plan.md` | planer | Teilschritte, Schnittstellen, Testfälle mit Bezug auf die Akzeptanzkriterien. Nach Gate 2 eingefroren |
| `docs/<ticket>/progress.md` | du, implementer | Checkliste dieses Workflows, Log, getroffene Entscheidungen, Learnings |
| `docs/<ticket>/review-findings.md` | reviewer | Befunde der letzten Review-Runde |
| `docs/<ticket>/acceptance.md` | du | Zusammenfassung für die Abnahme |

## Feste Regeln

- `scripts/verify.sh` ist das einzige Signal für „grün“: Lint, Format, Typen, Unit-Tests, e2e. `scripts/verify.sh --fast` lässt e2e weg und ist für Zwischenschritte gedacht.
- Nach jeder Meldung „grün“ eines Subagents führst du `scripts/verify.sh` selbst aus. Ein Bericht ist keine Prüfung.
- Commit-Messages beginnen mit der Ticket-Nummer, z. B. `F3: Umbruch an Wortgrenzen`.
- **Kein Push** ohne ausdrückliche Freigabe des Menschen.
- Implementer ändern Tests aus Phase 2 nur mit deiner Zustimmung, und die gibst du nur, wenn der Test nachweislich dem Plan widerspricht.

## Ablauf

Kopiere diese Checkliste zu Beginn in `docs/<ticket>/progress.md` und hake dort ab.

### Phase 1: Planen

- [ ] `planer` starten, Auftrag: „Plan für <ticket>“. Er schreibt `plan.md` ohne Testfälle.
- [ ] **Gate 1 (Mensch): Plan verifizieren.** Zeige dem Menschen den Pfad und die Eckdaten aus dem Bericht. WARTE auf Antwort.
- [ ] Feedback? → `planer` mit dem Feedback erneut starten → zurück zu Gate 1.
- [ ] `planer` starten, Auftrag: „Testfälle für <ticket> aus den Akzeptanzkriterien“. Er ergänzt `plan.md`.
- [ ] Prüfen, dass jedes Akzeptanzkriterium in der Testfall-Tabelle mindestens einmal vorkommt (`grep` auf die AK-IDs).
- [ ] **Gate 2 (Mensch): Testfälle verifizieren.** WARTE auf Antwort.
- [ ] Feedback? → `planer` erneut → zurück zu Gate 2.
- [ ] Commit `plan.md` und `progress.md`. Ab jetzt ist das der Checkpoint: Scheitert die Umsetzung, `git reset --hard` auf diesen Commit und neu ansetzen.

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

## Aufträge an Subagents

Jeder Auftrag enthält genau das:

```
Ticket: <ticket>
Modus: <z. B. "Teilschritt c" oder "Tests">
Lies: <Pfade>
Fertig, wenn: <prüfbares Kriterium>
```

Mehr nicht: Alles andere steht in der Agent-Definition und in den Dateien.
