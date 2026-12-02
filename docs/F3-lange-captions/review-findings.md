# Review-Befunde F3-lange-captions, Basis 324c27d

Teilschritt c), Diff `git diff 324c27d -- src tests` (uncommitted: `fitting.py`, `rendering.py`).

Geprüft: `scripts/verify.sh --fast` lint/format/types grün, unit 3 rot / 36 grün (rot nur T22–T24, Teilschritt d). e2e 3 rot / 5 grün (T27–T29, d/e), wie vorher. Mutationen in einer Kopie, jede von mindestens einem Test bemerkt: Untergrenze nicht mehr probiert (`min_size` statt `min_size - 1`), nur die erste Position gemeldet (`too_long[:1]`), letzte Fassung statt `None` zurückgegeben, Höhenprüfung entfernt.

Keine Befunde der Stufen „muss“ oder „sollte“.

## B1 [Hinweis] `assert` nur zur Typverengung im Produktionscode
Lens: L6 Schlanker Code · Ort: `src/meme_generator/rendering.py:85`
Befund: `assert caption is not None` steht nur für pyright da (Typverengung: pyright weiß nach dem `raise` nicht, dass kein `None` mehr im Dict steht). Sonst gibt es in `src/` kein `assert`.
Warum: Q1/Q11: Die Zeile bewirkt zur Laufzeit nichts und weicht vom Muster des Projekts ab. Die Auswirkung ist gering.
Vorschlag: Behalten oder die eingepassten Captions nach der Prüfung typisiert sammeln, z. B. `drawn = {p: c for p, c in fitted.items() if c is not None}` vor dem `raise` und dann über `drawn` zeichnen. Nur umsetzen, wenn es ohne zusätzliche Zeilen geht.

## B2 [Hinweis] Veralteter Kommentar in T16
Lens: L3 Tests · Ort: `tests/test_fitting.py:168`
Befund: Der Kommentar „Until it reports "does not fit" (None), fit_caption returns the caption at the lower limit.“ beschreibt den Stand nach b). Seit c) gibt `fit_caption` an der Untergrenze `None` zurück.
Warum: Der Kommentar widerspricht jetzt dem Code. Die Prüfung selbst bleibt richtig, und die Mutation „bis 19 px verkleinern“ wird weiter bemerkt.
Vorschlag: Kommentar streichen. Die Zeile ist nicht Teil dieses Diffs, deshalb nur nebenbei, wenn die Datei ohnehin angefasst wird.

## B3 [Hinweis] Bilder unter 76 px Höhe lehnen jede Caption ab
Lens: L2 Grenzfälle · Ort: `src/meme_generator/fitting.py:49-55`
Befund: Gemessen: Erst ab 76 px Bildhöhe passt eine Caption aus einem Zeichen („A“, „HI“). Darunter liefert `fit_caption` immer `None`, `render_caption` wirft `CaptionTooLong`. Vor c) wurde der Text bei 14 px gezeichnet und ragte dabei aus dem Viertel. Das entspricht dem Ticket (AK4: passt es an der Untergrenze nicht, 422). Der Implementer hat den Nebeneffekt im Log genannt.
Warum: Die Meldung aus d) bittet darum, den Text zu kürzen. Bei einem sehr kleinen Bild hilft das nicht, ein neugieriger Nutzer stolpert darüber.
Vorschlag: Kein Code-Umbau in c). Als Risiko in `acceptance.md` aufnehmen.
