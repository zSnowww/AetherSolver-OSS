# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 zSnow

"""Sanitized community solver library from AetherSolver."""

from .altcha import AltchaResult, solve_pow, verify_pow
from .errors import (
    AetherSolverError,
    ImageDecodeError,
    InvalidInputError,
    SearchExhaustedError,
)
from .image_captcha import (
    ImageCaptchaResult,
    clean_captcha,
    decode_base64_image,
    solve_base64,
    solve_image,
)

__all__ = [
    "AetherSolverError",
    "AltchaResult",
    "ImageDecodeError",
    "ImageCaptchaResult",
    "InvalidInputError",
    "SearchExhaustedError",
    "clean_captcha",
    "decode_base64_image",
    "solve_base64",
    "solve_image",
    "solve_pow",
    "verify_pow",
]
