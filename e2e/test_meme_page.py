"""The meme page in a real browser (pytest-playwright)."""

from pathlib import Path

from playwright.sync_api import FilePayload, Page, expect


def test_jpeg_with_top_text_shows_meme(page: Page, jpeg_path: Path) -> None:
    page.goto("/")
    page.get_by_label("Image").set_input_files(jpeg_path)
    page.get_by_label("Top text").fill("hello")
    page.get_by_role("button", name="Create meme").click()

    meme = page.get_by_role("img", name="Meme")
    expect(meme).to_be_visible()
    expect(meme).to_have_js_property("naturalWidth", 800)


# F3 (T28-T30 in the plan)


def create_square_meme(page: Page, square_jpeg: bytes, top_text: str, bottom_text: str) -> None:
    image: FilePayload = {"name": "square.jpg", "mimeType": "image/jpeg", "buffer": square_jpeg}
    page.goto("/")
    page.get_by_label("Image").set_input_files(image)
    page.get_by_label("Top text").fill(top_text)
    page.get_by_label("Bottom text").fill(bottom_text)
    page.get_by_role("button", name="Create meme").click()


def test_too_long_top_text_shows_the_message(page: Page, square_jpeg: bytes, pf2_text: str) -> None:
    create_square_meme(page, square_jpeg, pf2_text, "")

    alert = page.get_by_role("alert")
    expect(alert).to_be_visible()
    expect(alert).to_contain_text("422")
    expect(alert).to_contain_text("Top text")
    expect(page.get_by_role("img", name="Meme")).to_be_hidden()


def test_too_long_top_text_shows_the_message_as_a_sentence(
    page: Page, square_jpeg: bytes, pf2_text: str
) -> None:
    create_square_meme(page, square_jpeg, pf2_text, "")

    expect(page.get_by_role("alert")).to_have_text(
        "Error 422: Too long for the image, even at the smallest font size: Top text. "
        "Please shorten it."
    )


def test_too_long_bottom_text_shows_the_message_naming_bottom_text(
    page: Page, square_jpeg: bytes, pf2_text: str
) -> None:
    create_square_meme(page, square_jpeg, "HI", pf2_text)

    alert = page.get_by_role("alert")
    expect(alert).to_be_visible()
    expect(alert).to_contain_text("Bottom text")
    expect(alert).not_to_contain_text("Top text")


def test_long_top_text_that_fits_shows_the_meme(
    page: Page, square_jpeg: bytes, pf1_text: str
) -> None:
    create_square_meme(page, square_jpeg, pf1_text, "HI")

    meme = page.get_by_role("img", name="Meme")
    expect(meme).to_be_visible()
    expect(meme).to_have_js_property("naturalWidth", 400)
    expect(page.get_by_role("alert")).to_be_hidden()
