# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 zSnow

"""Local, standards-oriented ALTCHA proof-of-work helpers."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from collections.abc import Callable
from dataclasses import dataclass

from .errors import InvalidInputError, SearchExhaustedError

HashFactory = Callable[[bytes], "hashlib._Hash"]

_ALGORITHMS: dict[str, tuple[HashFactory, str]] = {
    "sha-256": (hashlib.sha256, "SHA-256"),
    "sha256": (hashlib.sha256, "SHA-256"),
    "sha-384": (hashlib.sha384, "SHA-384"),
    "sha384": (hashlib.sha384, "SHA-384"),
    "sha-512": (hashlib.sha512, "SHA-512"),
    "sha512": (hashlib.sha512, "SHA-512"),
}


@dataclass(frozen=True, slots=True)
class AltchaResult:
    """A solved ALTCHA challenge and its Base64-encoded wire payload."""

    number: int
    algorithm: str
    challenge: str
    salt: str
    signature: str | None
    took_ms: int
    token: str


def _resolve_algorithm(algorithm: str) -> tuple[HashFactory, str]:
    key = (algorithm or "").strip().lower()
    try:
        return _ALGORITHMS[key]
    except KeyError as exc:
        raise InvalidInputError(
            "Unsupported algorithm. Expected SHA-256, SHA-384, or SHA-512."
        ) from exc


def _normalize_challenge(challenge: str, digest_size: int) -> str:
    if not isinstance(challenge, str):
        raise InvalidInputError("challenge must be a hexadecimal string")
    normalized = challenge.strip().lower()
    try:
        decoded = bytes.fromhex(normalized)
    except ValueError as exc:
        raise InvalidInputError("challenge must be valid hexadecimal") from exc
    if len(decoded) != digest_size:
        raise InvalidInputError(f"challenge must contain exactly {digest_size * 2} hex characters")
    return normalized


def verify_pow(
    challenge: str,
    salt: str,
    number: int,
    *,
    algorithm: str = "SHA-256",
) -> bool:
    """Return whether ``number`` solves ``challenge`` for ``salt``."""

    try:
        hash_factory, _ = _resolve_algorithm(algorithm)
        normalized = _normalize_challenge(challenge, hash_factory().digest_size)
        if not isinstance(salt, str) or not isinstance(number, int) or number < 0:
            return False
    except InvalidInputError:
        return False

    candidate = hash_factory(f"{salt}{number}".encode()).hexdigest()
    return hmac.compare_digest(candidate, normalized)


def solve_pow(
    challenge: str,
    salt: str,
    *,
    algorithm: str = "SHA-256",
    max_number: int = 1_000_000,
    start_number: int = 0,
    signature: str | None = None,
) -> AltchaResult:
    """Search the inclusive range for a number satisfying an ALTCHA challenge."""

    hash_factory, canonical_algorithm = _resolve_algorithm(algorithm)
    normalized = _normalize_challenge(challenge, hash_factory().digest_size)
    if not isinstance(salt, str) or not salt:
        raise InvalidInputError("salt must be a non-empty string")
    if not isinstance(start_number, int) or not isinstance(max_number, int):
        raise InvalidInputError("search bounds must be integers")
    if start_number < 0 or max_number < start_number:
        raise InvalidInputError("search bounds must satisfy 0 <= start_number <= max_number")
    if signature is not None and not isinstance(signature, str):
        raise InvalidInputError("signature must be a string or None")

    started = time.perf_counter()
    found: int | None = None
    for number in range(start_number, max_number + 1):
        digest = hash_factory(f"{salt}{number}".encode()).hexdigest()
        if hmac.compare_digest(digest, normalized):
            found = number
            break

    if found is None:
        raise SearchExhaustedError(
            f"No solution found in inclusive range {start_number}..{max_number}"
        )

    took_ms = max(0, int((time.perf_counter() - started) * 1_000))
    payload = {
        "algorithm": canonical_algorithm,
        "challenge": normalized,
        "number": found,
        "salt": salt,
        "signature": signature or "",
        "took": took_ms,
    }
    compact_json = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    token = base64.b64encode(compact_json.encode("utf-8")).decode("ascii")

    return AltchaResult(
        number=found,
        algorithm=canonical_algorithm,
        challenge=normalized,
        salt=salt,
        signature=signature,
        took_ms=took_ms,
        token=token,
    )
