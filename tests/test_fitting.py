"""F3: wrapping and shrinking a Caption text until it fits (T1-T13, T16, T17 in the plan)."""

import math

import pytest
from PIL import ImageFont

from caption_rules import (
    LINE_WIDTH_SHARE,
    MIN_FONT_SIZE,
    SQUARE,
    TOLERANCE,
    assert_fits,
    block_height_limit,
    fit,
    measure_block,
    repeat_word,
    typeface,
)
from meme_generator.fitting import FittedCaption, initial_font_size


def words_per_line(font: ImageFont.FreeTypeFont, max_width: float) -> int:
    count = 1
    while measure_block((repeat_word(count + 1),), font)[0] <= max_width:
        count += 1
    return count


def stack_words(count: int, per_line: int) -> tuple[str, ...]:
    """The lines a greedy wrap makes from `count` equal words, `per_line` per line."""
    return tuple(repeat_word(min(per_line, count - start)) for start in range(0, count, per_line))


# Expected results


def assert_nothing_cut(fitted: FittedCaption, text: str) -> None:
    assert all(line.strip() for line in fitted.lines)
    assert " ".join(fitted.lines) == " ".join(text.split())


# AK1: start at 1/10 of the image height, never below 14 px


def test_short_text_starts_at_a_tenth_of_the_image_height() -> None:
    fitted = assert_fits(fit("HI", (400, 1000)), (400, 1000))
    assert fitted.font.size == pytest.approx(100, abs=TOLERANCE)
    assert fitted.lines == ("HI",)


@pytest.mark.parametrize(("image_height", "expected"), [(149, 14), (150, 15)])
def test_initial_font_size_is_a_tenth_but_at_least_14(image_height: int, expected: int) -> None:
    assert initial_font_size(image_height) == expected


def test_low_image_starts_at_14_px() -> None:
    fitted = assert_fits(fit("HI", (400, 100)), (400, 100))
    assert fitted.font.size == MIN_FONT_SIZE


# AK2: wrap at word boundaries at 90 % of the image width


def one_line_width(text: str, image_height: int) -> float:
    return measure_block((text,), typeface(initial_font_size(image_height)))[0]


def test_line_just_narrower_than_90_percent_stays_one_line() -> None:
    text = "HELLO WORLD"
    width = math.ceil(one_line_width(text, 400) / LINE_WIDTH_SHARE) + 1
    fitted = assert_fits(fit(text, (width, 400)), (width, 400))
    assert fitted.lines == (text,)


def largest_size_fitting_the_block(lines: tuple[str, ...], image_height: int) -> int:
    """Two lines never fit at the start size, so wrapping is checked at this size."""
    size = initial_font_size(image_height)
    while measure_block(lines, typeface(size))[1] > block_height_limit(image_height):
        size -= 1
    return size


def test_line_just_wider_than_90_percent_wraps_at_the_word_boundary() -> None:
    text = "HELLO WORLD"
    font = typeface(largest_size_fitting_the_block(("HELLO", "WORLD"), 400))
    width = math.ceil(measure_block((text,), font)[0] / LINE_WIDTH_SHARE) - 2
    fitted = assert_fits(fit(text, (width, 400)), (width, 400))
    assert fitted.lines == ("HELLO", "WORLD")


def test_line_breaks_tabs_and_repeated_spaces_are_word_boundaries() -> None:
    text = "WHEN\nTHE  CODE\tWORKS   ON THE\n\nFIRST TRY AND NOBODY KNOWS WHY"
    fitted = assert_fits(fit(text, SQUARE), SQUARE)
    assert_nothing_cut(fitted, text)


def test_pf1_wraps_into_lines_within_90_percent(pf1_text: str) -> None:
    fitted = fit(pf1_text, SQUARE)
    assert fitted is not None
    assert len(fitted.lines) > 1
    assert measure_block(fitted.lines, fitted.font)[0] <= LINE_WIDTH_SHARE * SQUARE[0] + TOLERANCE
    assert_nothing_cut(fitted, pf1_text)


# AK3: shrink while the block is higher than 1/4 of the image minus the margin


def words_filling_the_block(
    font: ImageFont.FreeTypeFont, image_size: tuple[int, int] = SQUARE
) -> int:
    """Word count that fills as many full lines as stay within the block height limit.

    One word more starts another line, and the block gets too high.
    """
    per_line = words_per_line(font, LINE_WIDTH_SHARE * image_size[0])
    limit = block_height_limit(image_size[1])
    lines = 1
    while measure_block(stack_words((lines + 1) * per_line, per_line), font)[1] <= limit:
        lines += 1
    count = lines * per_line
    assert measure_block(stack_words(count, per_line), font)[1] <= limit
    assert measure_block(stack_words(count + 1, per_line), font)[1] > limit
    return count


def words_filling_the_block_at_start_size() -> int:
    return words_filling_the_block(typeface(initial_font_size(SQUARE[1])))


def test_block_just_lower_than_the_limit_keeps_the_start_size() -> None:
    fitted = assert_fits(fit(repeat_word(words_filling_the_block_at_start_size()), SQUARE), SQUARE)
    assert fitted.font.size == initial_font_size(SQUARE[1])


def test_block_just_higher_than_the_limit_shrinks() -> None:
    text = repeat_word(words_filling_the_block_at_start_size() + 1)
    fitted = assert_fits(fit(text, SQUARE), SQUARE)
    assert MIN_FONT_SIZE <= fitted.font.size < initial_font_size(SQUARE[1])
    assert_nothing_cut(fitted, text)


def test_pf1_fits_on_400_by_400(pf1_text: str) -> None:
    fitted = assert_fits(fit(pf1_text, SQUARE), SQUARE)
    assert fitted.font.size >= MIN_FONT_SIZE
    assert_nothing_cut(fitted, pf1_text)


# AK4: lower limit 1/30 of the image height, at least 14 px


@pytest.mark.parametrize(("image_height", "lower_limit"), [(449, 14), (450, 15)])
def test_shrinking_stops_at_a_thirtieth_but_at_least_14(
    pf1_text: str, image_height: int, lower_limit: int
) -> None:
    image_size = (600, image_height)
    fitted = assert_fits(fit(pf1_text, image_size), image_size)
    assert lower_limit <= fitted.font.size < initial_font_size(image_height)
    assert_nothing_cut(fitted, pf1_text)


def test_text_that_fits_only_below_a_thirtieth_is_not_shrunk_that_far() -> None:
    image_size = (600, 600)
    lower_limit = image_size[1] // 30
    assert lower_limit > MIN_FONT_SIZE
    text = repeat_word(words_filling_the_block(typeface(lower_limit - 1), image_size))
    fitted = fit(text, image_size)
    # Until it reports "does not fit" (None), fit_caption returns the caption at the lower limit.
    assert fitted is None or fitted.font.size >= lower_limit


# AK5: a word wider than a line is neither split nor cut


def test_pf2_on_a_wide_image_stays_one_whole_line(pf2_text: str) -> None:
    fitted = assert_fits(fit(pf2_text, (1600, 400)), (1600, 400))
    assert fitted.lines == (pf2_text,)


def test_pf2_shrinks_until_it_fits_within_90_percent(pf2_text: str) -> None:
    image_size = (900, 400)
    fitted = assert_fits(fit(pf2_text, image_size), image_size)
    assert fitted.lines == (pf2_text,)
    assert fitted.font.size < initial_font_size(image_size[1])


def test_pf2_on_a_square_image_does_not_fit(pf2_text: str) -> None:
    assert fit(pf2_text, SQUARE) is None


def test_text_that_just_fits_at_the_lower_limit_fits_one_word_more_does_not() -> None:
    count = words_filling_the_block(typeface(MIN_FONT_SIZE))
    text = repeat_word(count)
    assert_nothing_cut(assert_fits(fit(text, SQUARE), SQUARE), text)
    assert fit(repeat_word(count + 1), SQUARE) is None


# AK0: the size depends only on the text itself


def test_short_text_keeps_its_size_next_to_a_long_one(pf1_text: str) -> None:
    short = fit("HI", SQUARE)
    long = fit(pf1_text, SQUARE)
    assert short is not None and long is not None
    assert short.font.size == initial_font_size(SQUARE[1])
    assert long.font.size < short.font.size
