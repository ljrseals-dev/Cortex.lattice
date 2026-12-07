"""Path-traversal safe path resolution. Fail closed."""

from __future__ import annotations

import os
from pathlib import Path


class UnsafePathError(ValueError):
    """Raised when a path fails safe-path checks."""


def is_safe_relative_name(name: str) -> bool:
    """Return True if name is a safe relative component (no traversal)."""
    if not name or name in (".", ".."):
        return False
    if "\x00" in name:
        return False
    if os.path.isabs(name):
        return False
    if "\\" in name or "/" in name:
        # multi-component names must be checked after split
        return False
    if name.startswith("~"):
        return False
    # reject drive letters on Windows-style paths
    return not (len(name) >= 2 and name[1] == ":")


def sanitize_relative_path(rel: str, *, max_components: int = 32) -> Path:
    """
    Normalize a relative path and reject traversal / absolute / symlink-like forms.
    Returns a pure relative Path with only safe components.
    """
    if not rel or "\x00" in rel:
        raise UnsafePathError("empty or NUL in path")
    # Normalize separators
    rel = rel.replace("\\", "/")
    if rel.startswith("/") or (len(rel) >= 2 and rel[1] == ":"):
        raise UnsafePathError("absolute path rejected")
    parts = [p for p in rel.split("/") if p and p != "."]
    if len(parts) > max_components:
        raise UnsafePathError("too many path components")
    for p in parts:
        if p == ".." or not is_safe_relative_name(p):
            raise UnsafePathError(f"unsafe component: {p!r}")
    return Path(*parts) if parts else Path(".")


def resolve_under(base: Path, rel: str) -> Path:
    """
    Resolve rel under base and verify the result is inside base.
    Rejects symlinks by resolving and checking containment.
    """
    base = base.resolve()
    safe_rel = sanitize_relative_path(rel)
    candidate = (base / safe_rel).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as e:
        raise UnsafePathError("path escapes target directory") from e
    return candidate
