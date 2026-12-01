# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 zSnow

"""Public exception types for AetherSolver OSS."""


class AetherSolverError(Exception):
    """Base class for library-specific failures."""


class InvalidInputError(AetherSolverError, ValueError):
    """Raised when a solver input cannot be validated."""


class SearchExhaustedError(AetherSolverError, TimeoutError):
    """Raised when a bounded proof-of-work search finds no solution."""


class ImageDecodeError(InvalidInputError):
    """Raised when image bytes or Base64 input cannot be decoded safely."""
