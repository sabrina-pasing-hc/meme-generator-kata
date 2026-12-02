# F3 Lange Captions: Plan

Ticket: `gh issue view 3 -R BoP-haeger/meme-generator-kata`
Ziel laut Ticket: Top text und Bottom text werden unabhängig voneinander eingepasst. Heute läuft ein langer Text in einer Zeile über den Bildrand hinaus.

## Akzeptanzkriterien

- **AK1** Die Schrift startet bei etwa 1/10 der Bildhöhe.
- **AK2** Der Text bricht an Wortgrenzen auf etwa 90 % der Bildbreite um.
- **AK3** Solange der Textblock höher ist als etwa 1/4 des Bilds, wird die Schrift kleiner.
- **AK4** Untergrenze ist etwa 1/30 der Bildhöhe, mindestens 14 px. Passt der Text dann noch nicht, antwortet die API mit 422 und die Seite zeigt die Meldung.
- **AK5** Text wird nie stillschweigend abgeschnitten, auch kein einzelnes Wort, das breiter ist als eine Zeile.

Zusätzlich aus „Was“: **AK0** Top text und Bottom text werden unabhängig voneinander eingepasst.

Prüffälle:

- **PF1** 150 Zeichen auf einem Bild mit 400 × 400 px
- **PF2** ein einzelnes Wort mit 60 Zeichen

## Entscheidungen aus Gate 1

- **Frage 1 (entschieden):** Ein überlanges Wort wird nicht getrennt. PF2 auf einem quadratischen Bild endet mit 422; das ist gewollt.
- **Frage 2 (entschieden):** Die 422-Meldung nennt, ob Top text oder Bottom text zu lang ist (bei beiden: beide). Umgesetzt über `CaptionPosition` und `CaptionTooLong.positions` (siehe Schnittstellen), Teilschritte c) bis e).

## Korrektur nach Gate 2

Entscheidung des Menschen nach der Testphase (2026-12-02), Testfälle T1–T30 inhaltlich unverändert:

- **Blockgrenze ist `Höhe / 4 − Rand`, nicht `Höhe / 4`.** Rand `max(4, Höhe // 40)` (10 px bei 400 px Höhe). Grund: Mit `Höhe / 4` ragt PF1 auf 400 × 400 px oben bis y = 109 statt ≤ 101 (T15, T26). Geändert in Auslegung, Schnittstellen (`caption_margin`, Rand-Konstanten), Teilschritt b), Testfall-Hinweisen und T8–T10, T15, T17, T26.
- **T12:** „Schrift dafür verkleinert“ gestrichen. PF2 auf 1600 × 400 px passt schon bei der Startgröße 40 px (1144 px < 1440 px).

## Auslegung

- **„etwa“ bei den Anteilen:** Ganzzahlig abgerundet: Startgröße `max(14, Höhe // 10)` (so rechnet `initial_font_size` schon heute), Untergrenze `max(14, Höhe // 30)`, Zeilenbreite höchstens `0.9 × Breite`, Blockhöhe höchstens `Höhe / 4 − Rand` mit Rand `max(4, Höhe // 40)` (Korrektur nach Gate 2: der Block muss samt Rand in sein Viertel passen; 400 × 400 px → 100 − 10 = 90 px). Pixelgenaue Rundung hat keinen fachlichen Wert, Tests dürfen ±1 px Toleranz haben.
- **Startgröße unter 14 px:** Bei Bildern unter 150 px Höhe sind Start- und Untergrenze beide 14 px; es wird nur diese eine Größe versucht. Das folgt direkt aus „mindestens 14 px“.
- **Schrift wird kleiner:** In Schritten von 1 px, bis der Block passt oder die Untergrenze erreicht ist. Das ist die einfachste Lesart von „wird kleiner“; gemessen sind das selbst bei 1600 px Bildhöhe unter 20 ms.
- **„Passt“ heißt:** Jede Zeile (inklusive schwarzer Kontur) ist höchstens 90 % der Bildbreite breit **und** der ganze Block (inklusive Kontur und Zeilenabstand) ist höchstens `Höhe / 4 − Rand` hoch. Die Breite gehört dazu, weil sonst AK5 nicht erfüllbar ist. Der Rand wird abgezogen, weil der Block um den Rand vom Bildrand abgerückt steht und sonst über das Viertel hinausragt (PF1 auf 400 × 400 px: Tinte bis y = 109 statt ≤ 100).
- **Wort breiter als eine Zeile (AK5, PF2):** Das Wort wird nicht getrennt und nicht gekürzt (in Gate 1 bestätigt). Es steht allein in seiner Zeile; ist diese Zeile zu breit, gilt der Text bei dieser Größe als „passt nicht“, die Schrift wird kleiner und notfalls kommt 422. Folge: 60 × „A“ ist in Anton etwa 30 × Schriftgröße breit; bei einer Untergrenze von Höhe/30 passt das Wort erst ab einem Seitenverhältnis von etwa 1,1 : 1 (Breite : Höhe). Auf einem quadratischen Bild endet PF2 deshalb mit 422, auf einem breiten Bild mit einem Meme. Beides erfüllt AK5.
- **Großschreibung:** Gemessen wird der Text so, wie er gezeichnet wird, also in Großbuchstaben. `rendering.py` wandelt vor dem Einpassen um.
- **Zeilenumbrüche und Mehrfach-Leerzeichen in der Eingabe:** Wortgrenze ist jeder Whitespace (`str.split()`); eigene Zeilenumbrüche des Nutzers werden wie Leerzeichen behandelt. Das Ticket verlangt keine erzwungenen Umbrüche.
- **Zeilen sind zentriert,** wie die bisherige einzeilige Caption. Zeilenabstand ist Pillows Standard; Messen und Zeichnen nutzen denselben.
- **Lage der Blöcke:** Top text hängt wie bisher am oberen Rand (Abstand `caption_margin` = `max(4, Höhe // 40)`), Bottom text steht auf dem unteren Rand. Weil jeder Block samt Rand in sein Viertel passt (`Höhe / 4 − Rand`), bleibt er im oberen bzw. unteren Viertel und die Blöcke überlappen nie.
- **Meldung:** Die Seite zeigt Fehler im Format `{"error", "message"}` heute schon als `Error <status>: <message>` an (`index.html`, `errorMessage`). Weil die Position im Text von `message` steht, braucht AK4 „die Seite zeigt die Meldung“ voraussichtlich keine Änderung an `index.html`, nur den Nachweis per e2e. Kein zusätzliches JSON-Feld für die Position: Gefordert ist nur, dass die Meldung sie nennt.
- **Text der Meldung (Gate 1, Frage 2):** Englisch wie die übrigen API-Meldungen und nennt die Caption mit dem Namen ihres Formularfelds auf der Seite („Top text“, „Bottom text“). Passen beide nicht, nennt sie beide, damit der Nutzer nicht zweimal kürzen und neu senden muss; dafür werden immer beide Captions eingepasst, bevor der Fehler entsteht. Format, ohne Verb, damit Ein- und Mehrzahl gleich lauten:
  - `"Too long for the image, even at the smallest font size: Top text. Please shorten it."`
  - `"Too long for the image, even at the smallest font size: Bottom text. Please shorten it."`
  - `"Too long for the image, even at the smallest font size: Top text and Bottom text. Please shorten it."`
- **Wo die Position bekannt ist:** `fitting.py` rechnet für einen Text und weiß nicht, wo er steht. `rendering.py` ruft das Einpassen je Position auf und kennt sie deshalb; dort entsteht der Fehler mit der Position. `app.py` übersetzt nur noch in HTTP.

## Schnittstellen

### `src/meme_generator/fitting.py` (rechnet, zeichnet nicht)

Modul-Docstring anpassen (heute: „No wrapping or shrinking.“).

```python
from dataclasses import dataclass
from PIL import ImageFont

MIN_FONT_SIZE = 14               # absolute Untergrenze in px (AK4); auch in initial_font_size statt Literal 14
START_FONT_HEIGHT_DIVISOR = 10   # Startgröße = Bildhöhe / 10 (AK1); in initial_font_size statt Literal 10
MIN_FONT_HEIGHT_DIVISOR = 30     # Untergrenze = Bildhöhe / 30 (AK4)
MAX_LINE_WIDTH_RATIO = 0.9       # Zeile höchstens 90 % der Bildbreite (AK2)
MAX_BLOCK_HEIGHT_RATIO = 0.25    # Block samt Rand höchstens 1/4 der Bildhöhe (AK3)
MIN_MARGIN = 4                   # Rand zum Bildrand in px, mindestens
MARGIN_HEIGHT_DIVISOR = 40       # Rand = Bildhöhe / 40


@dataclass(frozen=True)
class FittedCaption:
    lines: tuple[str, ...]           # Wörter je Zeile, mit einem Leerzeichen verbunden, keine leere Zeile
    font: ImageFont.FreeTypeFont     # Font in der gewählten Größe (font.size)
    stroke_width: int                # Konturbreite passend zur Größe, aus stroke_width()


def initial_font_size(image_height: int) -> int: ...   # unverändert im Verhalten
def stroke_width(font_size: int) -> int: ...            # unverändert
def caption_margin(image_height: int) -> int: ...       # neu: max(MIN_MARGIN, image_height // MARGIN_HEIGHT_DIVISOR), bisher lokal in render_caption


def fit_caption(
    text: str, image_size: tuple[int, int], font: ImageFont.FreeTypeFont
) -> FittedCaption | None:
    """Wrap `text` at word boundaries and shrink it until the block fits.

    `text` is measured as given (the caller upper-cases it). `font` is the typeface;
    its size is ignored, each tried size comes from `font.font_variant(size=...)`.
    Return None if it does not fit at the minimum size.
    """
```

Gegenüber der ersten Fassung (Gate 1, Frage 2): `fit_caption` wirft nicht mehr selbst, sondern liefert `None`, und `CaptionTooLong` zieht nach `rendering.py`. Grund: Nur `rendering.py` kennt die Position; so gibt es genau eine Exception, die die Position von Anfang an trägt, ohne Fangen und Neu-Werfen.

Private Helfer in `fitting.py` (Namen mit Verb, getestet nur über `fit_caption`):

- `_wrap_words(words: list[str], font: ImageFont.FreeTypeFont, stroke: int, max_width: float) -> tuple[str, ...]`: greedy; ein Wort, das allein schon zu breit ist, bekommt eine eigene Zeile und wird nicht getrennt.
- `_measure_block(lines: tuple[str, ...], font: ImageFont.FreeTypeFont, stroke: int) -> tuple[int, int]`: Breite und Höhe des Blocks über Pillows `ImageDraw.multiline_textbbox` (Bordmittel) mit `align="center"` und derselben Kontur wie beim Zeichnen, auf einer Mess-Fläche, die in der Funktion entsteht (kein globaler Zustand).

Keine weiteren öffentlichen Funktionen; die Untergrenze `max(MIN_FONT_SIZE, image_height // MIN_FONT_HEIGHT_DIVISOR)` und die Blockgrenze `image_height * MAX_BLOCK_HEIGHT_RATIO - caption_margin(image_height)` sind lokale Variablen in `fit_caption`. `caption_margin` ist öffentlich, weil `rendering.py` denselben Rand zum Platzieren braucht (eine Stelle für die Regel).

### `src/meme_generator/rendering.py` (zeichnet)

Neu (Gate 1, Frage 2):

```python
from enum import StrEnum


class CaptionPosition(StrEnum):
    """Where a Caption text stands; the value is its label on the page."""

    TOP = "Top text"
    BOTTOM = "Bottom text"


class CaptionTooLong(Exception):
    """A Caption text does not fit on the image, even at the smallest font size."""

    def __init__(self, positions: tuple[CaptionPosition, ...]) -> None:
        super().__init__(*positions)
        self.positions = positions   # in Bildreihenfolge (TOP vor BOTTOM), nie leer
```

Signatur von `render_caption` bleibt:

```python
def render_caption(frame: Image.Image, top_text: str | None, bottom_text: str | None) -> Image.Image:
    """Return a copy of `frame` with the Caption drawn in Meme style.

    Raises CaptionTooLong naming every position whose text does not fit.
    """
```

Änderungen:

- Für Top text und Bottom text je ein eigener Aufruf `fit_caption(text.upper(), meme.size, _font(initial_font_size(height)))` (AK0: unabhängig).
- Erst beide einpassen, dann zeichnen: Liefert `fit_caption` für eine oder beide Positionen `None`, wirft `render_caption` **einmal** `CaptionTooLong` mit allen betroffenen Positionen, bevor gezeichnet wird.
- Gezeichnet wird mit `draw.multiline_text("\n".join(fitted.lines), anchor="ma"` bzw. `"md"`, `align="center"`, `font=fitted.font`, `stroke_width=fitted.stroke_width`, …)`. Pillow unterstützt `ma`/`md` für mehrzeiligen Text (geprüft mit Pillow 13.0.0).
- Die innere Funktion `write` bekommt statt `text` ein `FittedCaption`.
- Der Rand kommt aus `caption_margin(height)` statt aus der lokalen Rechnung `max(4, height // 40)`.
- `_font`, `load_font`, `FONT_PATH`, Farben bleiben.

### `src/meme_generator/app.py` (übersetzt in HTTP)

Konstante auf Modulebene (Format an genau einer Stelle, `docs/review.md` Q6):

```python
CAPTION_TOO_LONG_MESSAGE = "Too long for the image, even at the smallest font size: {positions}. Please shorten it."
```

In `create_meme` um `render_caption(...)`:

```python
try:
    meme = render_caption(source.convert("RGB"), top, bottom)
except CaptionTooLong as error:
    positions = " and ".join(error.positions)
    return _error(422, "caption_too_long", CAPTION_TOO_LONG_MESSAGE.format(positions=positions))
```

Antwort: Status 422, Body `{"error": "caption_too_long", "message": "<Text aus Auslegung „Text der Meldung“>"}`; `message` nennt „Top text“, „Bottom text“ oder beide. `app.py` importiert `CaptionTooLong` aus `rendering.py`.

### `src/meme_generator/index.html`

Voraussichtlich keine Änderung (siehe Auslegung „Meldung“): Die Seite zeigt `Error 422: <message>` und damit auch „Top text“ bzw. „Bottom text“. Nur falls der e2e-Nachweis in Teilschritt e) zeigt, dass die Meldung nicht erscheint, wird `errorMessage`/`showError` angepasst.

### Nicht betroffen

`limits.py` (`MAX_TEXT_CHARS` bleibt unangewendet, eigenes Thema), `logs.py`, `scripts/render_samples.py` (fängt Exceptions schon und schreibt `.txt`).

## Teilschritte

Jeder Schritt endet mit grünem `scripts/verify.sh`.

- [x] a) **Umbruch bei Startgröße (AK1, AK2, AK0, PF1 teilweise).** `fitting.py`: Konstanten, `FittedCaption`, `fit_caption` mit Startgröße `initial_font_size` und `_wrap_words` auf 90 % der Bildbreite, noch ohne Verkleinern; Rückgabetyp bis Teilschritt c) nur `FittedCaption`. `initial_font_size` nutzt `MIN_FONT_SIZE` und `START_FONT_HEIGHT_DIVISOR`. `rendering.py`: je Caption ein `fit_caption`, Zeichnen mehrzeilig und zentriert. Danach liegt PF1-Text auf 400 × 400 in mehreren Zeilen innerhalb von 90 % der Breite (Höhe noch nicht begrenzt).
- [x] b) **Verkleinern (AK3, AK0, AK5 teilweise, PF1).** `fit_caption` verkleinert in 1-px-Schritten, solange der Block höher als `Höhe / 4 − Rand` ist (Rand aus `caption_margin`, kommt in diesem Schritt hinzu; `rendering.py` nutzt ihn ebenfalls) oder eine Zeile breiter als 90 % der Bildbreite (ein zu langes Wort), bis zur Untergrenze `max(14, Höhe // 30)`. `_measure_block` kommt hinzu. Top und Bottom bekommen dabei unabhängig ihre Größe. Bei Erreichen der Untergrenze ohne Passung liefert `fit_caption` in diesem Schritt noch die Fassung bei der Untergrenze (Verhalten wie bisher: zeichnen).
- [x] c) **Untergrenze überschritten → `CaptionTooLong` mit Position (AK4 Rechnung, AK5, PF2, Gate-1-Frage 2).** Passt der Block bei der Untergrenze nicht (zu hoch oder ein Wort zu breit), liefert `fit_caption` `None`, statt etwas, das über den Rand ragt. `rendering.py` bekommt `CaptionPosition` und `CaptionTooLong(positions)`; `render_caption` passt beide Captions ein und wirft dann einmal `CaptionTooLong` mit allen Positionen, die nicht passen (nur TOP, nur BOTTOM oder beide), ohne zu zeichnen.
- [ ] d) **API antwortet 422 mit Position (AK4 API, Gate-1-Frage 2).** `app.py` fängt `CaptionTooLong`, baut die Meldung aus `CAPTION_TOO_LONG_MESSAGE` und `error.positions` und antwortet mit 422 `caption_too_long`; `message` nennt „Top text“, „Bottom text“ oder beide. Andere Antworten bleiben unverändert.
- [ ] e) **Seite zeigt die Meldung mit Position (AK4 Seite, Gate-1-Frage 2).** Nachweis im Browser (e2e), dass bei zu langer Caption die Meldung aus der API sichtbar ist und „Top text“ bzw. „Bottom text“ nennt. Code-Änderung an `index.html` nur, falls der Nachweis rot ist.

## Selbstprüfung

| AK/PF | Teilschritt |
| ----- | ----------- |
| AK0 unabhängig | a), b) |
| AK1 Start 1/10 | a) |
| AK2 Umbruch 90 % | a) |
| AK3 Verkleinern bis 1/4 − Rand | b) |
| AK4 Untergrenze, 422, Meldung | b) (Untergrenze), c), d), e) |
| AK5 nie abschneiden | b), c) |
| PF1 150 Zeichen 400 × 400 | a), b) |
| PF2 Wort mit 60 Zeichen | c) (auf breitem Bild: b)) |
| Gate 1, Frage 2: Meldung nennt Top/Bottom text | c) (Position im Fehler), d) (API), e) (Seite) |

Jeder Teilschritt deckt mindestens ein AK ab, jedes AK ist abgedeckt. Kein Teilschritt ohne AK; die Konstanten-Benennung in `initial_font_size` ist nötig, weil dieselben Werte in `fit_caption` gebraucht werden (`docs/review.md`, Qualitätsanforderung 6).

## Testfälle

Hinweise für alle Fälle:

- **Ebene `unit`:** `tests/test_fitting.py` (neu, ruft `fit_caption` mit dem echten Font aus `load_font`), `tests/test_rendering.py`, `tests/test_app.py` (in-process `TestClient`). **Ebene `e2e`:** `e2e/test_walking_skeleton.py` (HTTP gegen echten Server) bzw. `e2e/test_meme_page.py` (Browser).
- **Blockgrenze:** „1/4“ in den Fällen heißt immer `Höhe / 4 − Rand` mit Rand `max(4, Höhe // 40)` (Korrektur nach Gate 2); auf 400 × 400 px also 90 px.
- **„Passt“ messen:** Breite/Höhe einer Fassung misst der Test selbst mit Pillow (`ImageDraw.multiline_textbbox` auf `"\n".join(lines)`, `font=fitted.font`, `stroke_width=fitted.stroke_width`, `align="center"`), also über Pillow, nicht über die privaten Helfer. Toleranz ±1 px (Auslegung „etwa“).
- **„Nichts abgeschnitten“** heißt: `" ".join(fitted.lines) == " ".join(text.split())` (alle Wörter vollständig und in Reihenfolge), keine leere Zeile.
- **Testbilder:** einfarbige Bilder, im Test mit `Image.new` erzeugt (keine neue Fixture-Datei nötig). PF1-Text: 150 Zeichen aus gewöhnlichen Wörtern (z. B. wiederholtes `"WHEN THE CODE WORKS "` auf 150 Zeichen gekürzt, an einer Wortgrenze endend); PF2-Text: `"A" * 60`.
- **Knapp drunter/drüber:** Wo der Schwellwert vom Font abhängt, bestimmt der Test die Eingabe selbst aus einer Messung (z. B. Bildbreite aus der gemessenen Textbreite berechnen), statt feste Zahlen anzunehmen.
- **Spalte „Schritt“:** Nach diesem Teilschritt muss der Test grün sein (und bleibt es danach).

| ID | AK/PF | Ebene | Schritt | Gegeben | Wenn | Dann |
| -- | ----- | ----- | ------- | ------- | ---- | ---- |
| T1 | AK1 | unit | a) | Bild 400 × 1000 px, kurzer Text `"HI"` | `fit_caption` | `font.size` ist 1/10 der Bildhöhe (100 ± 1), eine Zeile |
| T2 | AK1, AK4 | unit | a) | Bildhöhen 149 und 150 px | `initial_font_size` | 149 → 14 (Mindestgröße greift, knapp darunter), 150 → 15 (knapp darüber, 1/10) |
| T3 | AK1, AK4 | unit | a) | Bild 400 × 100 px, kurzer Text `"HI"` | `fit_caption` | `font.size == 14` (Start nie unter 14 px) |
| T4 | AK2 | unit | a) | Höhe 400 px; Text aus zwei Wörtern; Bildbreite so gewählt, dass die einzeilige Breite bei Startgröße **knapp unter** 90 % liegt | `fit_caption` | eine Zeile, Zeilenbreite ≤ 90 % der Bildbreite |
| T5 | AK2 | unit | a) | wie T4, Bildbreite so gewählt, dass die einzeilige Breite **knapp über** 90 % liegt | `fit_caption` | zwei Zeilen, an der Wortgrenze getrennt; jede Zeile ≤ 90 % der Bildbreite; nichts abgeschnitten |
| T6 | AK2, AK5 | unit | a) | Bild 400 × 400 px, Text mit Zeilenumbruch, Tabulator und Mehrfach-Leerzeichen zwischen Wörtern | `fit_caption` | Umbruch nur an Wortgrenzen; nichts abgeschnitten (siehe Hinweis); keine leere Zeile |
| T7 | PF1, AK2 | unit | a) | Bild 400 × 400 px, PF1-Text | `fit_caption` | mehr als eine Zeile; jede Zeile ≤ 90 % der Bildbreite; nichts abgeschnitten |
| T8 | AK3 | unit | b) | Bild 400 × 400 px; Text, dessen Block bei Startgröße **knapp unter** `Höhe / 4 − Rand` (90 px) liegt (Wortzahl im Test per Messung bestimmt) | `fit_caption` | `font.size` = Startgröße (keine Verkleinerung), Block ≤ `Höhe / 4 − Rand` |
| T9 | AK3 | unit | b) | wie T8, ein Wort mehr, sodass der Block bei Startgröße **knapp über** `Höhe / 4 − Rand` liegt | `fit_caption` | `font.size` < Startgröße und ≥ Untergrenze; Block ≤ `Höhe / 4 − Rand`; jede Zeile ≤ 90 %; nichts abgeschnitten |
| T10 | PF1, AK3, AK5 | unit | b) | Bild 400 × 400 px, PF1-Text | `fit_caption` | Ergebnis nicht `None`; Block ≤ 90 px (`Höhe / 4 − Rand` = 100 − 10) hoch; jede Zeile ≤ 360 px (90 %); `font.size` ≥ 14; nichts abgeschnitten |
| T11 | AK4 | unit | b) | Bilder 600 × 449 und 600 × 450 px, je ein langer Text, der deutlich verkleinert werden muss, aber passt | `fit_caption` | `font.size` ≥ 14 bei Höhe 449 (Untergrenze 14, knapp darunter) bzw. ≥ 15 bei Höhe 450 (1/30, knapp darüber); Block und Zeilen innerhalb der Grenzen |
| T12 | PF2, AK5 | unit | b) | breites Bild 1600 × 400 px, PF2-Text | `fit_caption` | Ergebnis nicht `None`; genau eine Zeile, gleich dem vollständigen Wort; Zeile ≤ 90 % der Bildbreite (passt schon bei der Startgröße: 1144 px < 1440 px; eine Verkleinerung wird nicht verlangt) |
| T13 | AK0 | unit | b) | Bild 400 × 400 px, kurzer Text `"HI"` und PF1-Text | `fit_caption` für jeden der beiden Texte auf demselben Bild | `"HI"` behält die Startgröße, PF1-Text ist kleiner: die Größe hängt nur vom eigenen Text ab |
| T14 | AK0 | unit | b) | Bild 400 × 400 px, Top text `"HI"` | `render_caption` einmal mit Bottom text `None`, einmal mit PF1-Text als Bottom text | Oberes Viertel beider Ergebnisse ist pixelgleich (Top text wird vom Bottom text nicht beeinflusst) |
| T15 | PF1, AK2, AK3, AK5 | unit | b) | Bild 400 × 400 px, einfarbig | `render_caption` mit PF1-Text als Top text, dann getrennt als Bottom text | Geänderte Pixel liegen horizontal innerhalb 5 % … 95 % der Bildbreite (±1 px) und vertikal im oberen bzw. unteren Viertel (Block samt Rand ≤ 100 px); Rand bleibt unverändert |
| T16 | PF2, AK5, AK4 | unit | c) | Bild 400 × 400 px, PF2-Text | `fit_caption` | `None` (Wort wird weder getrennt noch gekürzt, passt auch bei der Untergrenze nicht) |
| T17 | AK3, AK4 | unit | c) | Bild 400 × 400 px; Text aus vielen kurzen Wörtern, der bei der Untergrenze **knapp passt** (Wortzahl N im Test per Suche bestimmt: N passt, N + 1 nicht) | `fit_caption` mit N und mit N + 1 Wörtern | N: nicht `None`, Block ≤ `Höhe / 4 − Rand`, Zeilen ≤ 90 %, nichts abgeschnitten; N + 1: `None` |
| T18 | AK4, AK5, Gate 1 | unit | c) | Bild 400 × 400 px, Top text = PF2-Text, Bottom text `"HI"` | `render_caption` | wirft `CaptionTooLong` mit `positions == (CaptionPosition.TOP,)` |
| T19 | AK4, Gate 1 | unit | c) | wie T18, aber Top text `"HI"`, Bottom text = PF2-Text | `render_caption` | `CaptionTooLong` mit `positions == (CaptionPosition.BOTTOM,)` |
| T20 | AK4, AK0, Gate 1 | unit | c) | Bild 400 × 400 px, Top text und Bottom text = PF2-Text | `render_caption` | genau eine `CaptionTooLong` mit `positions == (TOP, BOTTOM)` (beide genannt, Bildreihenfolge) |
| T21 | Gate 1 | unit | c) | – | `str(CaptionPosition.TOP)`, `str(CaptionPosition.BOTTOM)` | `"Top text"` bzw. `"Bottom text"` (gleich den Feldnamen der Seite) |
| T22 | AK4, Gate 1 | unit | d) | `TestClient`, JPEG 400 × 400 px, Top text = PF2-Text | `POST /memes` | 422; `error == "caption_too_long"`; `message` enthält `"Top text"`, nicht `"Bottom text"` |
| T23 | AK4, Gate 1 | unit | d) | wie T22, nur Bottom text = PF2-Text | `POST /memes` | 422; `message` enthält `"Bottom text"`, nicht `"Top text"` |
| T24 | AK4, Gate 1 | unit | d) | wie T22, Top und Bottom text = PF2-Text | `POST /memes` | 422; `message` enthält `"Top text"` und `"Bottom text"` |
| T25 | PF1, AK4 | unit | d) | `TestClient`, JPEG 400 × 400 px, Top text = PF1-Text | `POST /memes` | 200, Bild 400 × 400 px (kein 422, wenn der Text passt) |
| T26 | PF1 | e2e | d) | echter Server, JPEG 400 × 400 px, Top text = PF1-Text | `POST /memes` über HTTP | 200; geänderte Pixel gegenüber dem Original liegen horizontal innerhalb 5 % … 95 % der Breite und vertikal im oberen Viertel (Block samt Rand, ±1 px, JPEG-Rauschen per Schwellwert ausblenden) |
| T27 | PF2, AK4, AK5, Gate 1 | e2e | d) | echter Server, JPEG 400 × 400 px, Top text = PF2-Text | `POST /memes` über HTTP | 422; `error == "caption_too_long"`; `message` nennt `"Top text"` |
| T28 | AK4, Gate 1 | e2e | e) | Browser, Seite `/`, JPEG 400 × 400 px, Top text = PF2-Text | „Create meme“ klicken | Fehlermeldung (`role="alert"`) sichtbar, enthält `"422"` und `"Top text"`; kein Meme-Bild sichtbar |
| T29 | AK4, Gate 1 | e2e | e) | wie T28, Top text `"HI"`, Bottom text = PF2-Text | „Create meme“ klicken | Fehlermeldung sichtbar, enthält `"Bottom text"`, nicht `"Top text"` |
| T30 | PF1, AK0 | e2e | e) | Browser, Seite `/`, JPEG 400 × 400 px, Top text = PF1-Text, Bottom text `"HI"` | „Create meme“ klicken | Meme sichtbar, `naturalWidth == 400`; keine Fehlermeldung |

Bestehende Tests (`tests/test_rendering.py`, `tests/test_app.py`, `e2e/`) bleiben unverändert und nach jedem Schritt grün.

### Abdeckung der Testfälle

| AK/PF | Testfälle | Grenzfälle knapp drunter/drüber |
| ----- | --------- | ------------------------------- |
| AK0 unabhängig | T13, T14, T20, T30 | – |
| AK1 Start 1/10 | T1, T2, T3 | T2 (149/150 px) |
| AK2 Umbruch 90 % | T4, T5, T6, T7, T10, T15 | T4/T5 (Zeile knapp unter/über 90 %) |
| AK3 Verkleinern bis 1/4 − Rand | T8, T9, T10, T15, T17 | T8/T9 (Block knapp unter/über 1/4 − Rand) |
| AK4 Untergrenze, 422, Meldung | T2, T3, T11, T16, T17, T18–T20, T22–T25, T27–T29 | T11 (Höhe 449/450), T17 (N passt, N + 1 nicht) |
| AK5 nie abschneiden | T6, T7, T10, T12, T15, T16, T18, T27 | T12/T16 (PF2 breit passt bei Startgröße / quadratisch 422) |
| PF1 150 Zeichen 400 × 400 | T7, T10, T15, T25, T26, T30 | – |
| PF2 Wort mit 60 Zeichen | T12, T16, T18–T20, T22–T24, T27–T29 | – |
| Gate 1, Frage 2: Meldung nennt Top/Bottom text | T18–T24, T27, T28, T29 | – |

| Teilschritt | Muss danach grün sein |
| ----------- | --------------------- |
| a) | T1–T7 |
| b) | zusätzlich T8–T15 |
| c) | zusätzlich T16–T21 |
| d) | zusätzlich T22–T27 |
| e) | zusätzlich T28–T30 |
