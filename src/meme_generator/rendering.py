"""Rendering: draw the Caption on one frame."""

from enum import StrEnum
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from meme_generator.fitting import initial_font_size, stroke_width

FONT_PATH = Path(__file__).resolve().parents[2] / "assets" / "fonts" / "Anton-Regular.ttf"
FILL = "white"
OUTLINE = "black"


class CaptionPosition(StrEnum):
    """Where a Caption text stands; the value is its label on the page."""

    TOP = "Top text"
    BOTTOM = "Bottom text"


class CaptionTooLong(Exception):
    """A Caption text does not fit on the image, even at the smallest font size."""

    def __init__(self, positions: tuple[CaptionPosition, ...]) -> None:
        super().__init__(*positions)
        self.positions = positions


@cache
def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


def load_font() -> None:
    """Fail at startup, not on the first request, if the font is missing."""
    _font(initial_font_size(1000))


def render_caption(
    frame: Image.Image, top_text: str | None, bottom_text: str | None
) -> Image.Image:
    """Return a copy of `frame` with the Caption drawn in Meme style."""
    meme = frame.copy()
    width, height = meme.size
    size = initial_font_size(height)
    font = _font(size)
    margin = max(4, height // 40)
    draw = ImageDraw.Draw(meme)
    outline = stroke_width(size)

    def write(xy: tuple[float, float], text: str, anchor: str) -> None:
        draw.text(
            xy,
            text.upper(),
            anchor=anchor,
            font=font,
            fill=FILL,
            stroke_width=outline,
            stroke_fill=OUTLINE,
        )

    if top_text:
        write((width / 2, margin), top_text, "ma")
    if bottom_text:
        write((width / 2, height - margin), bottom_text, "md")
    return meme
