"""Rendering: draw the Caption on one frame."""

from enum import StrEnum
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from meme_generator.fitting import FittedCaption, fit_caption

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
def _font() -> ImageFont.FreeTypeFont:
    """The typeface; `fit_caption` picks the size."""
    return ImageFont.truetype(FONT_PATH)


def load_font() -> None:
    """Fail at startup, not on the first request, if the font is missing."""
    _font()


def render_caption(
    frame: Image.Image, top_text: str | None, bottom_text: str | None
) -> Image.Image:
    """Return a copy of `frame` with the Caption drawn in Meme style."""
    meme = frame.copy()
    width, height = meme.size
    font = _font()
    margin = max(4, height // 40)
    draw = ImageDraw.Draw(meme)

    def write(xy: tuple[float, float], fitted: FittedCaption, anchor: str) -> None:
        draw.multiline_text(
            xy,
            "\n".join(fitted.lines),
            anchor=anchor,
            align="center",
            font=fitted.font,
            fill=FILL,
            stroke_width=fitted.stroke_width,
            stroke_fill=OUTLINE,
        )

    if top_text:
        write((width / 2, margin), fit_caption(top_text.upper(), meme.size, font), "ma")
    if bottom_text:
        write((width / 2, height - margin), fit_caption(bottom_text.upper(), meme.size, font), "md")
    return meme
