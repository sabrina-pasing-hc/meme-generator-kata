"""Caption fitting: font size and outline width. No wrapping or shrinking."""

from dataclasses import dataclass

from PIL import ImageFont


@dataclass(frozen=True)
class FittedCaption:
    lines: tuple[str, ...]
    font: ImageFont.FreeTypeFont
    stroke_width: int


def initial_font_size(image_height: int) -> int:
    return max(14, image_height // 10)


def stroke_width(font_size: int) -> int:
    return max(1, font_size // 15)


def fit_caption(
    text: str, image_size: tuple[int, int], font: ImageFont.FreeTypeFont
) -> FittedCaption | None:
    """Stub until F3 step a); the tests in tests/test_fitting.py describe the behavior."""
    raise NotImplementedError
