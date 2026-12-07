"""Deterministic .lattice v1 writer. Weights stored byte-for-byte."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from cortex_lattice.format.header import PREAMBLE_SIZE, Header, pack_preamble
from cortex_lattice.format.sections import SectionEntry, is_valid_section_name
from cortex_lattice.util.hashing import sha256_bytes
from cortex_lattice.util.limits import DEFAULT_LIMITS, Limits


def _align(offset: int, alignment: int) -> int:
    if alignment <= 0:
        return offset
    rem = offset % alignment
    return offset if rem == 0 else offset + (alignment - rem)


class LatticeWriter:
    """Build a .lattice bundle in memory, then write atomically."""

    def __init__(self, limits: Limits | None = None) -> None:
        self.limits = limits or DEFAULT_LIMITS
        self._sections: dict[str, bytes] = {}
        self._manifest: dict[str, Any] = {}
        self._flags: int = 0

    def set_manifest(self, manifest: dict[str, Any]) -> None:
        # Strip personal data keys if present
        cleaned = {
            k: v
            for k, v in manifest.items()
            if k not in ("username", "hostname", "absolute_path", "machine_id", "home")
        }
        self._manifest = cleaned

    def add_section(self, name: str, data: bytes, *, alignment: int = 64) -> None:
        if not is_valid_section_name(name):
            raise ValueError(f"invalid section name: {name!r}")
        if name in self._sections:
            raise ValueError(f"duplicate section: {name}")
        if len(self._sections) >= self.limits.max_section_count:
            raise ValueError("too many sections")
        if len(data) > self.limits.max_bundle_bytes:
            raise ValueError("section too large")
        self._sections[name] = data

    def build(self) -> bytes:
        """Return the complete deterministic bundle bytes."""
        # Layout: preamble | header_json | padding_to_align | section_data...
        # We first compute section payloads with offsets after a provisional header.

        # Provisional header length: we may need two passes for exact offsets.
        # Pass 1: compute sizes with a placeholder header.
        alignment = 64
        section_items = sorted(self._sections.items())  # deterministic order by name

        # Build section table with temporary offsets; then recompute.
        def place(header_len: int) -> tuple[list[SectionEntry], bytes]:
            cursor = _align(PREAMBLE_SIZE + header_len, alignment)
            entries: list[SectionEntry] = []
            body = bytearray()
            # pad from end of header to first section
            body_start = cursor
            for name, data in section_items:
                # pad body so absolute offset is aligned
                abs_off = body_start + len(body)
                pad = _align(abs_off, alignment) - abs_off
                body.extend(b"\x00" * pad)
                abs_off = body_start + len(body)
                digest = sha256_bytes(data)
                entries.append(
                    SectionEntry(
                        name=name,
                        offset=abs_off,
                        length=len(data),
                        sha256=digest,
                        compression="none",
                        alignment=alignment,
                    )
                )
                body.extend(data)
            return entries, bytes(body)

        # First estimate header
        est_header = Header(
            flags=self._flags,
            manifest=self._manifest,
            sections=[
                SectionEntry(name=n, offset=0, length=len(d), sha256="0" * 64).to_dict()
                for n, d in section_items
            ],
        )
        header_bytes = est_header.to_canonical_json()
        entries, body = place(len(header_bytes))

        # Rebuild header with real offsets
        final_header = Header(
            flags=self._flags,
            manifest=dict(self._manifest),
            sections=[e.to_dict() for e in entries],
        )
        # Add top-level bundle_sha256 over manifest + section hashes
        section_hashes = {e.name: e.sha256 for e in entries}
        final_header.manifest = {
            **final_header.manifest,
            "section_hashes": section_hashes,
        }
        # Deterministic bundle_sha256
        hash_material = json.dumps(
            {"manifest": final_header.manifest, "sections": section_hashes},
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        final_header.manifest["bundle_sha256"] = sha256_bytes(hash_material)

        header_bytes = final_header.to_canonical_json()
        # Re-place in case header length changed
        entries, body = place(len(header_bytes))
        final_header.sections = [e.to_dict() for e in entries]
        # Recompute section_hashes and bundle_sha256 after final placement
        section_hashes = {e.name: e.sha256 for e in entries}
        final_header.manifest["section_hashes"] = section_hashes
        hash_material = json.dumps(
            {"manifest": {k: v for k, v in final_header.manifest.items() if k != "bundle_sha256"},
             "sections": section_hashes},
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        final_header.manifest["bundle_sha256"] = sha256_bytes(hash_material)
        header_bytes = final_header.to_canonical_json()

        # Final place
        entries, body = place(len(header_bytes))
        final_header.sections = [e.to_dict() for e in entries]
        header_bytes = final_header.to_canonical_json()

        preamble = pack_preamble(len(header_bytes), self._flags)
        # Pad between header and body so first section offset matches
        pad_len = entries[0].offset - (PREAMBLE_SIZE + len(header_bytes)) if entries else 0
        if pad_len < 0:
            pad_len = 0
        blob = preamble + header_bytes + (b"\x00" * pad_len) + body
        if len(blob) > self.limits.max_bundle_bytes:
            raise ValueError("bundle exceeds size limit")
        return blob

    def write(self, path: Path | str) -> None:
        path = Path(path)
        data = self.build()
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_bytes(data)
        tmp.replace(path)
