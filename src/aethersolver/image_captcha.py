# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 zSnow

"""Local image CAPTCHA preprocessing and OCR helpers."""

from __future__ import annotations

import base64
import binascii
import io
import re
import time
from dataclasses import dataclass
from typing import Protocol

from PIL import Image, UnidentifiedImageError

from .errors import ImageDecodeError, InvalidInputError

DEFAULT_MAX_IMAGE_BYTES = 8 * 1024 * 1024
_ocr_instance: _OcrEngine | None = None


class _OcrEngine(Protocol):
    def classification(self, image: bytes) -> str: ...


@dataclass(frozen=True, slots=True)
class ImageCaptchaResult:
    """Recognized text and local inference time."""

    text: str
    elapsed_seconds: float


def _validate_image(image: bytes) -> None:
    try:
        with Image.open(io.BytesIO(image)) as source:
            source.verify()
    except (Image.DecompressionBombError, UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageDecodeError("image bytes are not a supported image") from exc


def _get_ocr() -> _OcrEngine:
    global _ocr_instance
    if _ocr_instance is None:
        import ddddocr

        _ocr_instance = ddddocr.DdddOcr(show_ad=False)
    return _ocr_instance


def decode_base64_image(value: str, *, max_bytes: int = DEFAULT_MAX_IMAGE_BYTES) -> bytes:
    """Decode strict standard Base64 or a Base64 data URI within ``max_bytes``."""

    if not isinstance(value, str) or not value.strip():
        raise ImageDecodeError("image Base64 must be a non-empty string")
    if not isinstance(max_bytes, int) or max_bytes <= 0:
        raise InvalidInputError("max_bytes must be a positive integer")

    encoded = value.strip()
    if encoded.lower().startswith("data:"):
        metadata, separator, payload = encoded.partition(",")
        if not separator or ";base64" not in metadata.lower():
            raise ImageDecodeError("data URI must use Base64 encoding")
        encoded = payload

    encoded = re.sub(r"\s+", "", encoded)
    if not encoded:
        raise ImageDecodeError("image Base64 payload is empty")
    maximum_encoded_length = ((max_bytes + 2) // 3) * 4
    if len(encoded) > maximum_encoded_length:
        raise ImageDecodeError("encoded image exceeds max_bytes")

    try:
        decoded = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ImageDecodeError("image contains malformed Base64") from exc
    if len(decoded) > max_bytes:
        raise ImageDecodeError("decoded image exceeds max_bytes")
    return decoded


def clean_captcha(image: bytes, *, threshold: int = 85) -> bytes:
    """Return a binary grayscale PNG using an inclusive RGB darkness threshold."""

    if not isinstance(image, bytes) or not image:
        raise ImageDecodeError("image must contain bytes")
    if not isinstance(threshold, int) or not 0 <= threshold <= 255:
        raise InvalidInputError("threshold must be an integer from 0 to 255")

    try:
        with Image.open(io.BytesIO(image)) as source:
            rgb = source.convert("RGB")
            cleaned = Image.new("L", rgb.size, 255)
            cleaned.putdata([
                0 if red < threshold and green < threshold and blue < threshold else 255
                for red, green, blue in rgb.get_flattened_data()
            ])
            output = io.BytesIO()
            cleaned.save(output, format="PNG")
            return output.getvalue()
    except (Image.DecompressionBombError, UnidentifiedImageError, OSError, ValueError) as exc:
        raise ImageDecodeError("image bytes are not a supported image") from exc


def solve_image(
    image: bytes,
    *,
    preprocess: bool = True,
    threshold: int = 85,
) -> ImageCaptchaResult:
    """Recognize a CAPTCHA image locally with lazy-loaded ``ddddocr``."""

    if not isinstance(image, bytes) or not image:
        raise ImageDecodeError("image must contain bytes")
    _validate_image(image)
    started = time.perf_counter()
    prepared = clean_captcha(image, threshold=threshold) if preprocess else image
    recognized = _get_ocr().classification(prepared)
    text = str(recognized or "").strip()
    elapsed = max(0.0, time.perf_counter() - started)
    return ImageCaptchaResult(text=text, elapsed_seconds=elapsed)


def solve_base64(
    value: str,
    *,
    preprocess: bool = True,
    threshold: int = 85,
    max_bytes: int = DEFAULT_MAX_IMAGE_BYTES,
) -> ImageCaptchaResult:
    """Decode a Base64 image and recognize it locally."""

    image = decode_base64_image(value, max_bytes=max_bytes)
    return solve_image(image, preprocess=preprocess, threshold=threshold)
