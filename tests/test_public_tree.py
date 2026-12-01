# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 zSnow

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IGNORED_PARTS = {".git", ".pytest_cache", ".ruff_cache", "__pycache__", "build", "dist"}
FORBIDDEN_PATH_TERMS = {
    ".env",
    "arkose",
    "cloudflare",
    "datadome",
    "deploy",
    "hcaptcha",
    "kasada",
    "payments",
    "perimeterx",
    "proxies",
    "recaptcha",
    "supabase",
}
FORBIDDEN_EXECUTABLE_SUFFIXES = {".dll", ".dylib", ".exe", ".o", ".pem", ".so"}
PRIVATE_IMPORT = re.compile(r"\b(?:from|import)\s+(?:core|modules|src)(?:\.|\b)")
SECRET_VALUE = re.compile(
    r"(?:ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9]{20,})"
)


def _public_files() -> list[Path]:
    return sorted(
        path
        for path in ROOT.rglob("*")
        if path.is_file() and not any(part in IGNORED_PARTS for part in path.parts)
    )


def test_public_tree_contains_no_private_or_credential_files() -> None:
    violations: list[str] = []
    for path in _public_files():
        relative = path.relative_to(ROOT)
        lowered_parts = {part.lower() for part in relative.parts}
        lowered_name = relative.name.lower()
        if any(term in lowered_parts or term in lowered_name for term in FORBIDDEN_PATH_TERMS):
            violations.append(f"forbidden path: {relative}")
        if relative.suffix.lower() in FORBIDDEN_EXECUTABLE_SUFFIXES:
            violations.append(f"forbidden artifact: {relative}")

    assert violations == []


def test_python_sources_do_not_import_private_service_packages() -> None:
    violations = []
    for path in _public_files():
        if path.suffix == ".py" and PRIVATE_IMPORT.search(path.read_text(encoding="utf-8")):
            violations.append(str(path.relative_to(ROOT)))

    assert violations == []


def test_text_files_contain_no_common_live_secret_shapes() -> None:
    violations = []
    for path in _public_files():
        if path.suffix.lower() not in {".md", ".py", ".toml", ".txt", ".yml", ".yaml"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if SECRET_VALUE.search(text):
            violations.append(str(path.relative_to(ROOT)))

    assert violations == []
