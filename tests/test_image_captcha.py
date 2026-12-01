# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 zSnow

import base64
import io

import pytest
from PIL import Image

from aethersolver.errors import ImageDecodeError, InvalidInputError
from aethersolver.image_captcha import (
    clean_captcha,
    decode_base64_image,
    solve_base64,
    solve_image,
)


def _png_bytes() -> bytes:
    image = Image.new("RGB", (2, 1), "white")
    image.putpixel((0, 0), (10, 10, 10))
    image.putpixel((1, 0), (200, 200, 200))
    output = io.BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def test_decode_base64_accepts_plain_data_uri_and_whitespace() -> None:
    raw = _png_bytes()
    encoded = base64.b64encode(raw).decode("ascii")

    assert decode_base64_image(encoded) == raw
    assert decode_base64_image(f"data:image/png;base64,{encoded}") == raw
    assert decode_base64_image(f"  {encoded[:20]}\n{encoded[20:]}  ") == raw


@pytest.mark.parametrize("value", ["%%%", "data:image/png,not-base64", ""])
def test_decode_base64_rejects_malformed_input(value: str) -> None:
    with pytest.raises(ImageDecodeError):
        decode_base64_image(value)


def test_decode_base64_enforces_decoded_size_limit() -> None:
    encoded = base64.b64encode(b"12345").decode("ascii")

    with pytest.raises(ImageDecodeError):
        decode_base64_image(encoded, max_bytes=4)


def test_clean_captcha_outputs_binary_grayscale_png() -> None:
    cleaned = clean_captcha(_png_bytes(), threshold=85)

    with Image.open(io.BytesIO(cleaned)) as image:
        assert image.format == "PNG"
        assert image.mode == "L"
        assert list(image.get_flattened_data()) == [0, 255]


@pytest.mark.parametrize("threshold", [-1, 256])
def test_clean_captcha_rejects_threshold_outside_byte_range(threshold: int) -> None:
    with pytest.raises(InvalidInputError):
        clean_captcha(_png_bytes(), threshold=threshold)


def test_clean_captcha_rejects_corrupt_image() -> None:
    with pytest.raises(ImageDecodeError):
        clean_captcha(b"not-an-image")


def test_solve_image_uses_lazy_ocr_and_normalizes_text(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeOcr:
        def classification(self, image: bytes) -> str:
            assert image == _png_bytes()
            return "  A8B2\n"

    monkeypatch.setattr("aethersolver.image_captcha._get_ocr", lambda: FakeOcr())

    result = solve_image(_png_bytes(), preprocess=False)

    assert result.text == "A8B2"
    assert result.elapsed_seconds >= 0


def test_solve_base64_decodes_before_ocr(monkeypatch: pytest.MonkeyPatch) -> None:
    raw = _png_bytes()

    class FakeOcr:
        def classification(self, image: bytes) -> str:
            assert image == raw
            return "7K"

    monkeypatch.setattr("aethersolver.image_captcha._get_ocr", lambda: FakeOcr())
    encoded = base64.b64encode(raw).decode("ascii")

    assert solve_base64(encoded, preprocess=False).text == "7K"
