# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 zSnow

import base64
import json

import pytest

from aethersolver.altcha import solve_pow, verify_pow
from aethersolver.errors import InvalidInputError, SearchExhaustedError


@pytest.mark.parametrize(
    ("algorithm", "salt", "challenge", "number"),
    [
        (
            "SHA-256",
            "salt-256",
            "9504cd732f4922a48fe9434d5489e2ca5547a10ec58233383087212d6e11ac6a",
            7,
        ),
        (
            "SHA-384",
            "salt-384",
            "f47323aebfbad0998a98edb02c37337858ca6a08cf475a36a2e8beeeacc3862c"
            "36517a48ccab50032bd5edfa788dabac",
            3,
        ),
        (
            "SHA-512",
            "salt-512",
            "b6a85234721b936d636e09f7d125e7fc4367b53eb264586e0b92956de3cc4b2c"
            "190e0896e9c08a1ecc1184f328b3fb6f2d35ae35334821e4eba30d072d710cb9",
            11,
        ),
    ],
)
def test_solve_pow_finds_known_solution_and_verifies(
    algorithm: str, salt: str, challenge: str, number: int
) -> None:
    result = solve_pow(
        challenge,
        salt,
        algorithm=algorithm,
        start_number=number,
        max_number=number,
        signature="signed-demo",
    )

    assert result.number == number
    assert result.algorithm == algorithm
    assert result.challenge == challenge
    assert result.signature == "signed-demo"
    assert result.took_ms >= 0
    assert verify_pow(challenge, salt, number, algorithm=algorithm)
    assert not verify_pow(challenge, salt, number + 1, algorithm=algorithm)

    payload = json.loads(base64.b64decode(result.token, validate=True))
    assert payload == {
        "algorithm": algorithm,
        "challenge": challenge,
        "number": number,
        "salt": salt,
        "signature": "signed-demo",
        "took": result.took_ms,
    }


def test_solve_pow_includes_max_number_in_search() -> None:
    result = solve_pow(
        "9504cd732f4922a48fe9434d5489e2ca5547a10ec58233383087212d6e11ac6a",
        "salt-256",
        start_number=0,
        max_number=7,
    )

    assert result.number == 7


@pytest.mark.parametrize(
    ("challenge", "algorithm", "start_number", "max_number"),
    [
        ("not-hex", "SHA-256", 0, 10),
        ("00", "MD5", 0, 10),
        ("00", "SHA-256", -1, 10),
        ("00", "SHA-256", 10, 9),
    ],
)
def test_solve_pow_rejects_invalid_parameters(
    challenge: str, algorithm: str, start_number: int, max_number: int
) -> None:
    with pytest.raises(InvalidInputError):
        solve_pow(
            challenge,
            "salt",
            algorithm=algorithm,
            start_number=start_number,
            max_number=max_number,
        )


def test_solve_pow_reports_exhausted_search() -> None:
    with pytest.raises(SearchExhaustedError):
        solve_pow(
            "9504cd732f4922a48fe9434d5489e2ca5547a10ec58233383087212d6e11ac6a",
            "salt-256",
            max_number=6,
        )


def test_verify_pow_returns_false_for_invalid_inputs() -> None:
    assert not verify_pow("not-hex", "salt", 0)
    assert not verify_pow("00", "salt", -1)
    assert not verify_pow("00", "salt", 0, algorithm="MD5")
