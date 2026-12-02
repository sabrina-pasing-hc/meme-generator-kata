"""Walking skeleton: a JPEG with Top text over HTTP."""

import io
from typing import cast

import httpx
from PIL import Image, ImageChops

JPEG_NOISE = 30


def band_changed(before: Image.Image, after: Image.Image, top: int, bottom: int) -> bool:
    box = (0, top, before.width, bottom)
    diff = ImageChops.difference(before.convert("L").crop(box), after.convert("L").crop(box))
    # JPEG re-encoding shifts pixels slightly everywhere; text changes them a lot.
    _, strongest = cast(tuple[int, int], diff.getextrema())
    return strongest > JPEG_NOISE


def test_health(client: httpx.Client) -> None:
    assert client.get("/health").status_code == 200


def test_jpeg_with_top_text_returns_meme_with_text_in_top_band(
    client: httpx.Client, jpeg: bytes
) -> None:
    response = client.post(
        "/memes", files={"image": ("a.jpg", jpeg, "image/jpeg")}, data={"top_text": "hello"}
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
    meme = Image.open(io.BytesIO(response.content))
    source = Image.open(io.BytesIO(jpeg))
    assert meme.format == "JPEG"
    assert meme.size == source.size
    assert band_changed(source, meme, 0, meme.height // 4)
    assert not band_changed(source, meme, meme.height // 4 + 20, meme.height)


# F3 (T26, T27 in the plan)


def changed_box(before: Image.Image, after: Image.Image) -> tuple[int, int, int, int]:
    diff = ImageChops.difference(before.convert("L"), after.convert("L"))
    # Subtracting the noise level leaves only the strong changes, such as text.
    noise = Image.new("L", diff.size, JPEG_NOISE)
    box = ImageChops.subtract(diff, noise).getbbox()
    assert box is not None
    return box


def test_pf1_as_top_text_stays_in_the_top_quarter_within_90_percent(
    client: httpx.Client, square_jpeg: bytes, pf1_text: str
) -> None:
    response = client.post(
        "/memes",
        files={"image": ("a.jpg", square_jpeg, "image/jpeg")},
        data={"top_text": pf1_text},
    )
    assert response.status_code == 200
    source = Image.open(io.BytesIO(square_jpeg))
    left, _, right, lower = changed_box(source, Image.open(io.BytesIO(response.content)))
    assert left >= 0.05 * source.width - 1
    assert right <= 0.95 * source.width + 1
    assert lower <= source.height / 4 + 1


def test_pf2_as_top_text_is_422_naming_top_text(
    client: httpx.Client, square_jpeg: bytes, pf2_text: str
) -> None:
    response = client.post(
        "/memes",
        files={"image": ("a.jpg", square_jpeg, "image/jpeg")},
        data={"top_text": pf2_text},
    )
    assert response.status_code == 422
    body = response.json()
    assert body["error"] == "caption_too_long"
    assert "Top text" in body["message"]
