import pytest
from PIL import Image, ImageChops

from caption_rules import (
    BLOCK_HEIGHT_SHARE,
    SQUARE,
    TOLERANCE,
    assert_fits,
    block_height_limit,
    fit,
    margin,
    measure_block,
    repeat_word,
)
from meme_generator.rendering import CaptionPosition, CaptionTooLong, render_caption

TOP, BOTTOM = CaptionPosition.TOP, CaptionPosition.BOTTOM


def changed_rows(before: Image.Image, after: Image.Image) -> tuple[int, int]:
    bbox = ImageChops.difference(before, after).getbbox()
    assert bbox is not None
    return bbox[1], bbox[3]


def square_image() -> Image.Image:
    return Image.new("RGB", (400, 400), (60, 120, 160))


def test_top_text_only_changes_top_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, "hello", None))
    assert top < 20
    assert bottom < source.height // 4 + 10


def test_bottom_text_only_changes_bottom_band() -> None:
    source = Image.new("RGB", (400, 300), (60, 120, 160))
    top, bottom = changed_rows(source, render_caption(source, None, "hello"))
    assert top > source.height * 3 // 4 - 10
    assert bottom > source.height - 20


def test_render_does_not_modify_source() -> None:
    source = Image.new("RGB", (200, 100), "black")
    render_caption(source, "x", None)
    assert source.getbbox() is None or source.getextrema() == ((0, 0), (0, 0), (0, 0))


# F3 (T14, T15, T18-T21 in the plan)


def test_top_text_is_not_affected_by_a_long_bottom_text(pf1_text: str) -> None:
    source = square_image()
    quarter = (0, 0, source.width, source.height // 4)
    alone = render_caption(source, "HI", None).crop(quarter)
    with_bottom = render_caption(source, "HI", pf1_text).crop(quarter)
    assert ImageChops.difference(alone, with_bottom).getbbox() is None


@pytest.mark.parametrize("position", [TOP, BOTTOM])
def test_pf1_stays_inside_its_quarter_and_90_percent_of_the_width(
    pf1_text: str, position: CaptionPosition
) -> None:
    source = square_image()
    width, height = source.size
    top_text, bottom_text = (pf1_text, None) if position is TOP else (None, pf1_text)
    bbox = ImageChops.difference(source, render_caption(source, top_text, bottom_text)).getbbox()
    assert bbox is not None
    left, upper, right, lower = bbox
    assert left >= 0.05 * width - 1
    assert right <= 0.95 * width + 1
    if position is TOP:
        assert lower <= height / 4 + 1
    else:
        assert upper >= height * 3 / 4 - 1


@pytest.mark.parametrize("position", [CaptionPosition.TOP, CaptionPosition.BOTTOM])
def test_drawn_block_that_just_fits_stays_inside_its_quarter_with_its_margin(
    position: CaptionPosition,
) -> None:
    text = repeat_word(5)  # shrinks to two lines that just fit on SQUARE
    fitted = assert_fits(fit(text, SQUARE), SQUARE)
    assert (
        measure_block(fitted.lines, fitted.font)[1] > block_height_limit(SQUARE[1]) - 2 * TOLERANCE
    )
    source = Image.new("RGB", SQUARE, (60, 120, 160))
    top_text, bottom_text = (text, None) if position is CaptionPosition.TOP else (None, text)
    ink = ImageChops.difference(source, render_caption(source, top_text, bottom_text)).getbbox()
    assert ink is not None
    _, ink_top, _, ink_bottom = ink
    height = SQUARE[1]
    if position is CaptionPosition.TOP:
        assert margin(height) - TOLERANCE <= ink_top
        assert ink_bottom <= BLOCK_HEIGHT_SHARE * height + TOLERANCE
    else:
        assert (1 - BLOCK_HEIGHT_SHARE) * height - TOLERANCE <= ink_top
        assert ink_bottom <= height - margin(height) + TOLERANCE


@pytest.mark.parametrize(
    ("top_long", "bottom_long", "positions"),
    [(True, False, (TOP,)), (False, True, (BOTTOM,)), (True, True, (TOP, BOTTOM))],
)
def test_caption_too_long_names_every_position_that_does_not_fit(
    pf2_text: str, top_long: bool, bottom_long: bool, positions: tuple[CaptionPosition, ...]
) -> None:
    top_text = pf2_text if top_long else "HI"
    bottom_text = pf2_text if bottom_long else "HI"
    with pytest.raises(CaptionTooLong) as raised:
        render_caption(square_image(), top_text, bottom_text)
    assert raised.value.positions == positions


def test_caption_positions_are_the_field_labels_on_the_page() -> None:
    assert str(TOP) == "Top text"
    assert str(BOTTOM) == "Bottom text"
