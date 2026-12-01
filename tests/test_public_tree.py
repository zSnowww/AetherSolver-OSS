# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 zSnow

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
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
FORBIDDEN_CREDENTIAL_NAMES = {
    "credentials.json",
    "id_dsa",
    "id_ecdsa",
    "id_ed25519",
    "id_rsa",
    "service-account.json",
}
FORBIDDEN_EXECUTABLE_SUFFIXES = {
    ".dll",
    ".dylib",
    ".exe",
    ".jks",
    ".key",
    ".o",
    ".p12",
    ".pem",
    ".pfx",
    ".so",
}
PRIVATE_IMPORT = re.compile(r"\b(?:from|import)\s+(?:core|modules|src)(?:\.|\b)")
SECRET_VALUE = re.compile(
    r"(?:ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9]{20,})"
)


def _public_files(root: Path = ROOT) -> list[Path]:
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        check=True,
        capture_output=True,
    )
    return sorted(root / item for item in result.stdout.decode().split("\0") if item)


def _path_violations(files: list[Path], root: Path) -> list[str]:
    violations: list[str] = []
    for path in files:
        relative = path.relative_to(root)
        lowered_parts = {part.lower() for part in relative.parts}
        lowered_name = relative.name.lower()
        if any(term in lowered_parts or term in lowered_name for term in FORBIDDEN_PATH_TERMS):
            violations.append(f"forbidden path: {relative}")
        if lowered_name in FORBIDDEN_CREDENTIAL_NAMES:
            violations.append(f"credential file: {relative}")
        if relative.suffix.lower() in FORBIDDEN_EXECUTABLE_SUFFIXES:
            violations.append(f"forbidden artifact: {relative}")
        if path.is_symlink():
            violations.append(f"symlink: {relative}")
    return violations


def test_public_tree_contains_no_private_or_credential_files() -> None:
    assert _path_violations(_public_files(), ROOT) == []


def test_public_tree_ignores_untracked_virtual_environment(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    untracked = tmp_path / ".venv" / "lib" / "private_payment.so"
    untracked.parent.mkdir(parents=True)
    untracked.write_bytes(b"fixture")

    assert _public_files(tmp_path) == []


def test_public_tree_checks_tracked_files_inside_dist(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    tracked = tmp_path / "dist" / ".env"
    tracked.parent.mkdir(parents=True)
    tracked.write_text("DEMO=true", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "-f", "dist/.env"], check=True)

    files = _public_files(tmp_path)

    assert tracked in files
    assert _path_violations(files, tmp_path) == ["forbidden path: dist/.env"]


@pytest.mark.parametrize(
    "name",
    ["id_rsa", "credentials.json", "client.key", "certificate.p12"],
)
def test_public_tree_rejects_credential_filenames(tmp_path: Path, name: str) -> None:
    candidate = tmp_path / name

    assert _path_violations([candidate], tmp_path)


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
