# F3 Lange Captions: Fortschritt

Ticket: `gh issue view 3 -R BoP-haeger/meme-generator-kata`
Ordner: `docs/F3-lange-captions/`
Branch: `feature/F3-lange-captions`

## Stand vor dem Start

- `scripts/verify.sh`: grün (lint, format, types, unit, e2e).
- `scripts/render_samples.py`: Der Text läuft heute in einer Zeile über beide Bildränder (z. B. `samples/pf1-150-chars-400x400.jpg`).
- Betroffener Code laut `AGENTS.md`: `src/meme_generator/fitting.py` (Schriftgröße), `src/meme_generator/rendering.py` (Zeichnen), `src/meme_generator/app.py` (422), eventuell `src/meme_generator/index.html` (Meldung).

## Checkliste

Der Orchestrator kopiert hier die Checkliste aus `docs/workflow.md` hinein und hakt ab.

## Log

Neueste Einträge unten. Jeder Eintrag: wer, was, selbst getroffene Entscheidungen.

## Learnings
