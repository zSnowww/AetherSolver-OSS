# Contributing

Thanks for helping improve AetherSolver OSS.

## Scope

Contributions should improve the local ALTCHA PoW implementation, image OCR,
tests, documentation, portability, or developer experience. Changes that add
WAF bypasses, clearance or session-token harvesting, fingerprint spoofing,
payment processing, proxy rotation, or private-service integrations are outside
this repository's scope and will not be accepted.

## Development

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
ruff check .
```

Add tests for observable behavior and keep public APIs documented. Do not commit
credentials, customer data, production endpoints, captured challenges, or
third-party material without a compatible license and clear provenance.

By submitting a contribution, you agree that it is licensed under this
repository's `AGPL-3.0-only` license.
