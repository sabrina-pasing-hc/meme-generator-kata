"""Render sample Memes for a human look at the Caption layout.

Writes one JPEG per sample to samples/. If rendering rejects a Caption,
writes a .txt file with the error instead.
Usage: uv run python scripts/render_samples.py
"""

from pathlib import Path

from PIL import Image

from meme_generator.rendering import render_caption

SAMPLES_DIR = Path(__file__).resolve().parents[1] / "samples"
BACKGROUND = (60, 120, 160)
TEXT_150_CHARS = (
    "WENN DER TEXT LANG GENUG IST MUSS ER SAUBER UMBRECHEN UND DARF NIEMALS UEBER DEN "
    "BILDRAND HINAUSLAUFEN AUCH NICHT AUF KLEINEN BILDERN MIT WENIG PLATZ!"
)
WORD_60_CHARS = "A" * 60

SAMPLES: list[tuple[str, tuple[int, int], str | None, str | None]] = [
    ("short-400x400", (400, 400), "HELLO", "WORLD"),
    ("pf1-150-chars-400x400", (400, 400), TEXT_150_CHARS, None),
    ("pf2-60-char-word-400x400", (400, 400), WORD_60_CHARS, None),
    ("both-long-800x600", (800, 600), TEXT_150_CHARS, TEXT_150_CHARS),
    ("long-top-short-bottom-800x600", (800, 600), TEXT_150_CHARS, "SHORT"),
    ("wide-1200x300", (1200, 300), TEXT_150_CHARS, "BOTTOM"),
    ("tall-300x900", (300, 900), TEXT_150_CHARS, "BOTTOM"),
    ("tiny-200x150", (200, 150), "A FEW WORDS ON A TINY IMAGE", None),
]


def main() -> None:
    assert len(TEXT_150_CHARS) == 150, len(TEXT_150_CHARS)
    SAMPLES_DIR.mkdir(exist_ok=True)
    for name, size, top, bottom in SAMPLES:
        source = Image.new("RGB", size, BACKGROUND)
        try:
            render_caption(source, top, bottom).save(SAMPLES_DIR / f"{name}.jpg")
            print(f"image  {name}")
        except Exception as error:
            (SAMPLES_DIR / f"{name}.txt").write_text(f"{type(error).__name__}: {error}\n")
            print(f"error  {name}: {type(error).__name__}")
    print(f"written to {SAMPLES_DIR}")


if __name__ == "__main__":
    main()
