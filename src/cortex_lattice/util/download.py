"""
Sole network-capable module. Network access only on explicit user command.
Never imported at package import time for side effects.
"""

from __future__ import annotations

# Intentionally minimal. No automatic downloads.
# Callers must invoke download functions explicitly from CLI commands.
import urllib.request
from pathlib import Path


def download_url_to_file(url: str, dest: Path, *, timeout: float = 60.0) -> None:
    """
    Download url to dest. Explicit user action only.
    Does not follow redirects to file:// or other dangerous schemes beyond http(s).
    """
    if not (url.startswith("https://") or url.startswith("http://")):
        raise ValueError("only http(s) URLs are allowed")
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=timeout) as resp:  # noqa: S310 — intentional, user-invoked
        data = resp.read()
    dest.write_bytes(data)
