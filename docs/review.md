# Review: Lenses und Qualitätsanforderungen

Gilt für den `reviewer` als Prüfliste und für den `implementer` schon beim Schreiben.

Leitgedanke: kleiner, selbsterklärender Code ohne Vorsorge-Ballast. Wer reviewt, muss jede Zeile vertreten können. Bei jeder Zeile fragen: Was würde passieren, wenn sie fehlt?

## Lenses

Eine Lens pro Durchgang, in dieser Reihenfolge. Jede endet mit ihrer Frage „Was noch?“.

### L1 Akzeptanzkriterien

Erfüllt die Änderung jedes Akzeptanzkriterium und jeden Prüffall des Tickets? Prüfe am Verhalten, nicht am Namen einer Funktion.
**Was noch?** Welche Aussage des Tickets ist nur teilweise oder nur für den Normalfall erfüllt?

### L2 Grenzfälle

Leerer Text, nur Leerzeichen, Zeilenumbruch in der Eingabe, ein einziges sehr langes Wort, sehr kleine, sehr breite und sehr hohe Bilder, Werte genau auf einer Grenze.
**Was noch?** Welche Eingabe würde ein neugieriger Nutzer als Nächstes probieren?

### L3 Tests

- Jede Prüfung und jede Bedingung im Code hat einen Test, der rot wird, wenn sie fehlt. Bei Schwellen und Heuristiken gilt das für jede Teilbedingung.
- Tests prüfen die Regel aus dem Ticket, nicht zufällige Details der Implementierung.
- Interne Helfer werden über die öffentliche Einstiegsfunktion getestet, nicht mit eigenen Tests.
**Was noch?** Welcher Fehler im Code würde von keinem Test bemerkt?

### L4 Umfang

Steht etwas im Diff, das das Ticket nicht verlangt? Altcode wird nicht nebenbei umbenannt oder umgebaut; die Änderung bleibt fokussiert.
**Was noch?** Was kann raus, ohne dass ein Akzeptanzkriterium bricht?

### L5 Clean Code

Prüfe Qualitätsniveau und Benennung unten: Passt der Code zum Stil des Projekts? Hat jedes Modul und jede Funktion genau eine Verantwortung? Sind Abhängigkeiten explizit? Sagt jeder Name, was passiert?
**Was noch?** Welche Funktion müsste man lesen, um zu verstehen, was sie tut, obwohl ihr Name es sagen sollte?

### L6 Schlanker Code

Prüfe die Qualitätsanforderungen unten.
**Was noch?** Welche Zeile würdest du nicht vertreten wollen?

## Qualitätsniveau

Schreibe Python-Code so, wie ein Senior Backend Developer ihn schreiben würde, im Stil, den das Projekt schon hat:

- **Stil des Projekts:** Module mit klarer Aufgabe (`fitting.py` rechnet, `rendering.py` zeichnet, `app.py` übersetzt in HTTP, `limits.py` hält Grenzwerte), darin Funktionen auf Modulebene. Neue Logik kommt in das Modul, zu dessen Aufgabe sie gehört. Klassen nur, wo sie Daten bündeln, z. B. ein unveränderliches Ergebnis als `@dataclass(frozen=True)`, oder als eigene Exception.
- **Klare Verantwortlichkeiten (Single Responsibility):** Jedes Modul und jede Funktion hat genau einen Grund, sich zu ändern. Berechnen, Zeichnen und HTTP-Fehler bleiben getrennt.
- **Kleine Funktionen.** Wird eine Funktion lang, zuerst fragen, welche verschiedenen Aufgaben sie erledigt, und danach trennen, nicht mechanisch nach Zeilen.
- **Explizite Abhängigkeiten:** Funktionen bekommen, was sie brauchen, als Parameter (z. B. den Font oder die Bildmaße) und lesen keinen veränderlichen globalen Zustand. Unveränderliche Konstanten auf Modulebene sind im Projekt üblich und erlaubt (`limits.py`, `FONT_PATH`), ebenso der vorhandene Font-Cache.
- **Bestehender Code:** Vorhandene Funktionen werden nur so weit umgebaut, wie das Ticket es erfordert (siehe L4).

## Benennung (Clean Code)

- **Neue Funktionsnamen enthalten ein Verb** und sagen, was passiert: `fit_caption`, `wrap_words`, nicht `caption`, `lines` oder `process`. Vorhandene Namen ohne Verb (`initial_font_size`) werden nicht nebenbei umbenannt.
- **Klassen sind Substantive,** die ihren Inhalt nennen (`FittedCaption`, `CaptionTooLong`).
- **Boolesche Werte lesen sich als Frage:** `is_too_wide`, `has_room`.
- **Code und Bezeichner auf Englisch.**

## Qualitätsanforderungen

1. **Jede Zeile bewirkt etwas.** Keine Argumente oder Einstellungen, die nur den Standardwert wiederholen oder in diesem Kontext wirkungslos sind. Keine wirkungslosen Annotationen.
2. **Jede Prüfung hat einen belegbaren Nutzen und einen Test.** Sonst fliegt sie raus, auch wenn ein Plan sie nennt.
3. **Bordmittel zuerst.** Was die Standardbibliothek oder eine genutzte Bibliothek (hier vor allem Pillow) kann, wird nicht nachgebaut.
4. **Namen sagen, was der Code tut und was ein Wert ist.** Ein Etikett wie „safe“ muss sich konkret begründen lassen. Eine Funktion, deren Name eine Abfrage verspricht (`is_…`, `has_…`), hat keine versteckten Nebenwirkungen. Ein „and“ im Funktionsnamen ist ein Warnsignal: Tut sie eigentlich eine Sache, heißt sie danach und gibt deren natürliches Ergebnis zurück.
5. **Nicht kopieren.** Gleichartiger Code wird zu einer parametrisierten Funktion zusammengefasst. Aber keine generischen Umwege (etwa eine Funktion mit Funktionsparameter für zwei Aufrufer), wenn einfache, direkte Funktionen reichen.
6. **Keine magischen Zahlen.** Zahlen mit fachlicher Bedeutung (Grenzen, Schwellen, Anteile) werden immer benannt, auch bei einmaliger Verwendung. Der Name sagt, was gemeint ist; zusammengehörige Grenzen folgen einem Schema (`*_MIN_*`/`*_MAX_*`). Ein Format mit Platzhaltern steht an genau einer Stelle vollständig.
7. **Dreimal ist Konstante.** Ein Wert, der mindestens dreimal vorkommt, wird Konstante, auch in Tests. Was ein- oder zweimal vorkommt, bleibt Literal. Eine lokale Variable nur, wenn das Literal allein nichts sagt. Gleichartige Stellen werden gleich behandelt.
8. **Ausnahmen dort behandeln, wo man sinnvoll reagieren kann,** nicht mit Umweg-`except` weiter oben, die nur weiterreichen.
9. **Modul-, Klassen- und Funktionsnamen passen zum ganzen Inhalt** und lassen die Rolle erkennen: Ein Werkzeug heißt nach seiner Tätigkeit, nicht wie ein Datenobjekt. Wächst der Inhalt, wird der Name nachgezogen.
10. **Zusammengehöriges steht beieinander,** z. B. Konstanten nach Art gruppiert. Testhelfer werden nach Rolle getrennt (Eingaben, erwartete Ergebnisse). Wiederholte Prüfketten werden zu sprechenden Helfern. Vor neuen Testhelfern nach vorhandenen suchen; Duplikate zusammenführen.
11. **Muster des Projekts einhalten.** Abweichungen werden begründet oder angeglichen.
12. **Eine Schreibweise im ganzen Code,** passend zum Vokabular der genutzten APIs (z. B. `color`, nicht `colour`). Ein Wert heißt überall gleich.

## Wie Befunde formuliert werden

- Jeder Befund nennt Grund und Auswirkung und gibt einen konkreten Vorschlag.
- Fachbegriffe kurz erklären.
- Abweichungen vom Ticket genau verorten (Datei und Zeile) und nicht übertreiben.
