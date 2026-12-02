"""Rendering: draw the Caption on one frame."""

from enum import StrEnum
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from meme_generator.fitting import (
    FittedCaption,
    calculate_caption_margin,
    fit_caption,
    measure_ink,
)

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
    margin = calculate_caption_margin(height)
    draw = ImageDraw.Draw(meme)

    def write(fitted: FittedCaption, position: CaptionPosition) -> None:
        """Put the ink at the margin, not the ascender line: `fit_caption` measures the ink."""
        _, ink_top, _, ink_bottom = measure_ink(fitted)
        y = margin - ink_top if position is CaptionPosition.TOP else height - margin - ink_bottom
        draw.multiline_text(
            (width / 2, y),
            "\n".join(fitted.lines),
            anchor="ma",
            align="center",
            font=fitted.font,
            fill=FILL,
            stroke_width=fitted.stroke_width,
            stroke_fill=OUTLINE,
        )

    if top_text:
        write(fit_caption(top_text.upper(), meme.size, font), CaptionPosition.TOP)
    if bottom_text:
        write(fit_caption(bottom_text.upper(), meme.size, font), CaptionPosition.BOTTOM)
    return meme
