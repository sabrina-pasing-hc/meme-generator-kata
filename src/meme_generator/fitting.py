"""Caption fitting: font size, outline width and wrapping at word boundaries."""

from dataclasses import dataclass

from PIL import ImageFont

MIN_FONT_SIZE = 14
START_FONT_HEIGHT_DIVISOR = 10
MAX_LINE_WIDTH_RATIO = 0.9


@dataclass(frozen=True)
class FittedCaption:
    lines: tuple[str, ...]
    font: ImageFont.FreeTypeFont
    stroke_width: int


def initial_font_size(image_height: int) -> int:
    return max(MIN_FONT_SIZE, image_height // START_FONT_HEIGHT_DIVISOR)


def stroke_width(font_size: int) -> int:
    return max(1, font_size // 15)


def fit_caption(
    text: str, image_size: tuple[int, int], font: ImageFont.FreeTypeFont
) -> FittedCaption:
    """Wrap `text` at word boundaries to 90 % of the image width, at the start size.

    `text` is measured as given (the caller upper-cases it). `font` is the typeface;
    its size is ignored, the start size comes from `font.font_variant(size=...)`.
    """
    width, height = image_size
    size = initial_font_size(height)
    sized_font = font.font_variant(size=size)
    stroke = stroke_width(size)
    lines = _wrap_words(text.split(), sized_font, stroke, MAX_LINE_WIDTH_RATIO * width)
    return FittedCaption(lines, sized_font, stroke)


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
