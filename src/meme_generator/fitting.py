"""Caption fitting: font size, outline width, margin, wrapping and shrinking."""

from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

MIN_FONT_SIZE = 14
START_FONT_HEIGHT_DIVISOR = 10
MIN_FONT_HEIGHT_DIVISOR = 30
MAX_LINE_WIDTH_RATIO = 0.9
MAX_BLOCK_HEIGHT_RATIO = 0.25
MIN_MARGIN = 4
MARGIN_HEIGHT_DIVISOR = 40


@dataclass(frozen=True)
class FittedCaption:
    lines: tuple[str, ...]
    font: ImageFont.FreeTypeFont
    stroke_width: int


def initial_font_size(image_height: int) -> int:
    return max(MIN_FONT_SIZE, image_height // START_FONT_HEIGHT_DIVISOR)


def stroke_width(font_size: int) -> int:
    return max(1, font_size // 15)


def calculate_caption_margin(image_height: int) -> int:
    return max(MIN_MARGIN, image_height // MARGIN_HEIGHT_DIVISOR)


def fit_caption(
    text: str, image_size: tuple[int, int], font: ImageFont.FreeTypeFont
) -> FittedCaption:
    """Wrap `text` at word boundaries and shrink it until the block fits.

    `text` is measured as given (the caller upper-cases it). `font` is the typeface;
    its size is ignored, each tried size comes from `font.font_variant(size=...)`.
    If it does not fit at the minimum size, return it at the minimum size.
    """
    width, height = image_size
    max_line_width = MAX_LINE_WIDTH_RATIO * width
    max_block_height = height * MAX_BLOCK_HEIGHT_RATIO - calculate_caption_margin(height)
    min_size = max(MIN_FONT_SIZE, height // MIN_FONT_HEIGHT_DIVISOR)
    words = text.split()
    for size in range(initial_font_size(height), min_size, -1):
        fitted = _wrap_caption(words, font.font_variant(size=size), max_line_width)
        left, top, right, bottom = measure_ink(fitted)
        block_width, block_height = right - left, bottom - top
        if block_width <= max_line_width and block_height <= max_block_height:
            return fitted
    return _wrap_caption(words, font.font_variant(size=min_size), max_line_width)


def _wrap_caption(
    words: list[str], font: ImageFont.FreeTypeFont, max_width: float
) -> FittedCaption:
    stroke = stroke_width(int(font.size))
    return FittedCaption(_wrap_words(words, font, stroke, max_width), font, stroke)


def _wrap_words(
    words: list[str], font: ImageFont.FreeTypeFont, stroke: int, max_width: float
) -> tuple[str, ...]:
    """Greedy: a word too wide on its own gets its own line and is not split."""

    def fits(line: str) -> bool:
        left, _, right, _ = font.getbbox(line, stroke_width=stroke)
        return right - left <= max_width

    lines: list[str] = []
    for word in words:
        if lines and fits(candidate := f"{lines[-1]} {word}"):
            lines[-1] = candidate
        else:
            lines.append(word)
    return tuple(lines)


def measure_ink(fitted: FittedCaption) -> tuple[float, float, float, float]:
    """Bounding box of the block's ink, outline included, as `render_caption` draws it.

    Relative to the anchor point: horizontally to the left edge, vertically to the
    ascender line of the first line, which is the same for the anchors `la` and `ma`.
    """
    draw = ImageDraw.Draw(Image.new("1", (0, 0)))
    return draw.multiline_textbbox(
        (0, 0),
        "\n".join(fitted.lines),
        font=fitted.font,
        align="center",
        stroke_width=fitted.stroke_width,
    )
