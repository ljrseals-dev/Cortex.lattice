"""Minimal GGUF reader stubs. Full tensor merge is experimental."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def read_gguf_metadata(path: Path | str) -> dict[str, Any]:
    """
    Read only the GGUF header magic and a few safe fields.
    Does not load tensors. Status: Working (minimal).
    """
    path = Path(path)
    data = path.read_bytes()[:16]
    if len(data) < 4 or data[:4] != b"GGUF":
        return {"valid_gguf_magic": False}
    return {
        "valid_gguf_magic": True,
        "size_bytes": path.stat().st_size,
        "path_name": path.name,  # basename only — no absolute path stored
    }
