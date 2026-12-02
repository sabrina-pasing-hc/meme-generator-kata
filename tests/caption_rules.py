"""F3: the rules for a Caption block and helpers to measure it, shared by the unit tests.

The rules are written down independently of fitting.py, so the tests check the ticket.
"""

from PIL import Image, ImageDraw, ImageFont

from meme_generator.fitting import FittedCaption, fit_caption, initial_font_size, stroke_width
from meme_generator.rendering import FONT_PATH

LINE_WIDTH_SHARE = 0.9
BLOCK_HEIGHT_SHARE = 0.25
MIN_MARGIN = 4  # px between block and image edge, at least
MARGIN_HEIGHT_DIVISOR = 40
MIN_FONT_SIZE = 14
TOLERANCE = 1  # px, "etwa" in the ticket
SQUARE = (400, 400)
WORD = "WORD"


# Inputs


def typeface(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_PATH, size)


def fit(text: str, image_size: tuple[int, int]) -> FittedCaption | None:
    return fit_caption(text, image_size, typeface(initial_font_size(image_size[1])))


def repeat_word(count: int) -> str:
    return " ".join([WORD] * count)


# Measuring with Pillow, the same way the Caption is drawn


def measure_block(lines: tuple[str, ...], font: ImageFont.FreeTypeFont) -> tuple[float, float]:
    """Width and height of the block, outline included."""
    draw = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    left, top, right, bottom = draw.multiline_textbbox(
        (0, 0),
        "\n".join(lines),
        font=font,
        stroke_width=stroke_width(int(font.size)),
        align="center",
    )
    return right - left, bottom - top


def margin(image_height: int) -> int:
    return max(MIN_MARGIN, image_height // MARGIN_HEIGHT_DIVISOR)


def block_height_limit(image_height: int) -> float:
    """A quarter of the image minus the margin, so the block and its margin fit in their quarter."""
    return BLOCK_HEIGHT_SHARE * image_height - margin(image_height)


# Expected results


def assert_fits(fitted: FittedCaption | None, image_size: tuple[int, int]) -> FittedCaption:
    assert fitted is not None
    width, height = image_size
    block_width, block_height = measure_block(fitted.lines, fitted.font)
    assert block_width <= LINE_WIDTH_SHARE * width + TOLERANCE
    assert block_height <= block_height_limit(height) + TOLERANCE
    assert fitted.stroke_width == stroke_width(int(fitted.font.size))
    return fitted
