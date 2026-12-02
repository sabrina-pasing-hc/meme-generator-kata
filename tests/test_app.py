import io
from collections.abc import Iterator

import httpx
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from meme_generator.app import create_app


@pytest.fixture
def client() -> Iterator[httpx.Client]:
    with TestClient(create_app()) as test_client:
        yield test_client


def jpeg_bytes(size: tuple[int, int] = (200, 100)) -> bytes:
    out = io.BytesIO()
    Image.new("RGB", size, "teal").save(out, format="JPEG")
    return out.getvalue()


def test_health(client: httpx.Client) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_root_serves_the_meme_page(client: httpx.Client) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "/memes" in response.text


def test_meme_without_caption_is_400(client: httpx.Client) -> None:
    response = client.post("/memes", files={"image": ("a.jpg", jpeg_bytes())})
    assert response.status_code == 400
    assert response.json()["error"] == "caption_missing"


@pytest.fixture
def docs_off_client(monkeypatch: pytest.MonkeyPatch) -> Iterator[httpx.Client]:
    monkeypatch.setenv("MEME_DOCS_ENABLED", "false")
    with TestClient(create_app()) as test_client:
        yield test_client


def test_docs_can_be_disabled(docs_off_client: httpx.Client) -> None:
    assert docs_off_client.get("/docs").status_code == 404
    assert docs_off_client.get("/openapi.json").status_code == 404


# F3 (T22-T25 in the plan)


def post_square_meme(client: httpx.Client, captions: dict[str, str]) -> httpx.Response:
    files = {"image": ("a.jpg", jpeg_bytes((400, 400)), "image/jpeg")}
    return client.post("/memes", files=files, data=captions)


@pytest.mark.parametrize(
    ("long_fields", "named", "not_named"),
    [
        (["top_text"], ["Top text"], ["Bottom text"]),
        (["bottom_text"], ["Bottom text"], ["Top text"]),
        (["top_text", "bottom_text"], ["Top text", "Bottom text"], []),
    ],
)
def test_caption_too_long_is_422_naming_the_position(
    client: httpx.Client,
    pf2_text: str,
    long_fields: list[str],
    named: list[str],
    not_named: list[str],
) -> None:
    response = post_square_meme(client, {field: pf2_text for field in long_fields})
    assert response.status_code == 422
    body = response.json()
    assert body["error"] == "caption_too_long"
    assert all(label in body["message"] for label in named)
    assert not any(label in body["message"] for label in not_named)


@pytest.mark.parametrize(
    ("long_fields", "message"),
    [
        (
            ["top_text"],
            "Too long for the image, even at the smallest font size: Top text. Please shorten it.",
        ),
        (
            ["top_text", "bottom_text"],
            "Too long for the image, even at the smallest font size: Top text and Bottom text. "
            "Please shorten them.",
        ),
    ],
)
def test_caption_too_long_message_asks_to_shorten_one_or_both_texts(
    client: httpx.Client, pf2_text: str, long_fields: list[str], message: str
) -> None:
    response = post_square_meme(client, {field: pf2_text for field in long_fields})
    assert response.json()["message"] == message


def test_long_caption_that_fits_is_200(client: httpx.Client, pf1_text: str) -> None:
    response = post_square_meme(client, {"top_text": pf1_text})
    assert response.status_code == 200
    assert Image.open(io.BytesIO(response.content)).size == (400, 400)
