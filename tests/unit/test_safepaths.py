"""Safe path tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from cortex_lattice.util.safepaths import UnsafePathError, resolve_under, sanitize_relative_path


def test_reject_traversal() -> None:
    with pytest.raises(UnsafePathError):
        sanitize_relative_path("../etc/passwd")
    with pytest.raises(UnsafePathError):
        sanitize_relative_path("/etc/passwd")
    with pytest.raises(UnsafePathError):
        sanitize_relative_path("foo/../../bar")


def test_reject_nul() -> None:
    with pytest.raises(UnsafePathError):
        sanitize_relative_path("foo\x00bar")


def test_resolve_under(tmp_path: Path) -> None:
    target = resolve_under(tmp_path, "a/b.bin")
    assert target.is_relative_to(tmp_path.resolve())


def test_resolve_escape(tmp_path: Path) -> None:
    with pytest.raises(UnsafePathError):
        resolve_under(tmp_path, "../outside")
