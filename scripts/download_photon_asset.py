#!/usr/bin/env python3
"""Download the upstream PHOTON sample bundle with SHA-256 verification.

The model asset is never stored in Git. The Hugging Face branch is resolved to
an immutable commit before metadata lookup and download.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

REPOSITORY = "Kiyo1130/Inkling2-mini-unlock-PHOTON"
FILENAME = "Inkling2-mini-unlock-PHOTON.photon"
API_ROOT = "https://huggingface.co/api/models"
FILE_ROOT = "https://huggingface.co"
CHUNK_SIZE = 8 * 1024 * 1024


class DownloadError(RuntimeError):
    """Raised when the upstream asset cannot be safely verified."""


def _read_json(url: str) -> Any:
    request = urllib.request.Request(url, headers={"User-Agent": "CORTEX-LATTICE/0.1"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def resolve_revision(repository: str, revision: str) -> str:
    """Resolve a branch/tag to its immutable Hugging Face commit SHA."""
    url = f"{API_ROOT}/{repository}/revision/{revision}"
    info = _read_json(url)
    sha = info.get("sha") if isinstance(info, dict) else None
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise DownloadError("Hugging Face did not return a valid immutable revision SHA")
    return sha


def find_asset_metadata(repository: str, commit: str, filename: str) -> tuple[str, int]:
    """Return the published LFS SHA-256 and byte size for the exact asset."""
    url = f"{API_ROOT}/{repository}/tree/{commit}?recursive=true&expand=true"
    entries = _read_json(url)
    if not isinstance(entries, list):
        raise DownloadError("Unexpected Hugging Face file metadata response")

    matches = [entry for entry in entries if isinstance(entry, dict) and entry.get("path") == filename]
    if len(matches) != 1:
        raise DownloadError(f"Expected exactly one upstream asset named {filename!r}")

    entry = matches[0]
    lfs = entry.get("lfs")
    oid = lfs.get("oid") if isinstance(lfs, dict) else None
    if isinstance(oid, str) and oid.startswith("sha256:"):
        oid = oid.removeprefix("sha256:")
    size = entry.get("size")
    if not isinstance(oid, str) or not re.fullmatch(r"[0-9a-f]{64}", oid):
        raise DownloadError("Upstream asset has no usable SHA-256 LFS object identifier")
    if not isinstance(size, int) or size <= 0:
        raise DownloadError("Upstream asset has no valid byte size")
    return oid, size


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_asset(
    repository: str = REPOSITORY,
    revision: str = "main",
    filename: str = FILENAME,
    output: Path | None = None,
) -> Path:
    """Download to a temporary file, verify metadata, then atomically install."""
    destination = output or Path(".lattice/assets") / filename
    destination = destination.expanduser()
    commit = resolve_revision(repository, revision)
    expected_sha, expected_size = find_asset_metadata(repository, commit, filename)

    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        if destination.is_file() and destination.stat().st_size == expected_size:
            if sha256_file(destination) == expected_sha:
                return destination
        raise DownloadError(f"Refusing to overwrite an existing unverified file: {destination}")

    url = f"{FILE_ROOT}/{repository}/resolve/{commit}/{filename}?download=true"
    request = urllib.request.Request(url, headers={"User-Agent": "CORTEX-LATTICE/0.1"})
    temp_name: str | None = None
    digest = hashlib.sha256()
    total = 0
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            with tempfile.NamedTemporaryFile(
                mode="wb", prefix=f".{filename}.", suffix=".part",
                dir=destination.parent, delete=False
            ) as temporary:
                temp_name = temporary.name
                while True:
                    chunk = response.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    temporary.write(chunk)
                    digest.update(chunk)
                    total += len(chunk)
                temporary.flush()
                os.fsync(temporary.fileno())

        if total != expected_size:
            raise DownloadError(
                f"Downloaded size mismatch: expected {expected_size} bytes, received {total}"
            )
        actual_sha = digest.hexdigest()
        if actual_sha != expected_sha:
            raise DownloadError(
                f"SHA-256 mismatch: expected {expected_sha}, received {actual_sha}"
            )
        os.replace(temp_name, destination)
        temp_name = None
        return destination
    except (OSError, urllib.error.URLError) as exc:
        raise DownloadError(f"Download failed: {exc}") from exc
    finally:
        if temp_name is not None:
            try:
                os.unlink(temp_name)
            except FileNotFoundError:
                pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=REPOSITORY, help="Hugging Face model repository")
    parser.add_argument("--revision", default="main", help="upstream branch, tag, or commit")
    parser.add_argument("--filename", default=FILENAME, help="exact upstream asset filename")
    parser.add_argument(
        "--output", type=Path,
        default=Path(".lattice/assets") / FILENAME,
        help="destination (default: .lattice/assets/<asset>)",
    )
    args = parser.parse_args(argv)
    try:
        path = download_asset(args.repo, args.revision, args.filename, args.output)
    except (DownloadError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"Verified PHOTON asset: {path}")
    print(f"SHA-256: {sha256_file(path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
