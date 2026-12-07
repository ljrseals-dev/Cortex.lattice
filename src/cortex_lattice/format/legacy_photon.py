"""
Legacy .photon importer (read-only).

Mark compatibility with arbitrary legacy files as UNKNOWN until tested against
real samples. This module implements a strict, fail-closed parser skeleton
that produces a new .lattice bundle; weights remain byte-identical when
section layout is understood.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from cortex_lattice.format.writer import LatticeWriter
from cortex_lattice.util.hashing import sha256_file


class LegacyPhotonError(Exception):
    """Legacy .photon file failed validation or is unsupported."""


def import_photon_to_lattice(
    photon_path: Path | str,
    lattice_path: Path | str,
    *,
    converter_version: str = "0.1.0-alpha",
) -> dict[str, Any]:
    """
    Read a legacy .photon file and write a new .lattice bundle.

    Current status: UNKNOWN for arbitrary legacy files.
    Strategy: treat the entire file as an opaque base_weights payload when
    we cannot parse a known structure, record provenance, and never write
    back to .photon.
    """
    photon_path = Path(photon_path)
    lattice_path = Path(lattice_path)

    if not photon_path.is_file():
        raise LegacyPhotonError(f"not a file: {photon_path}")

    # Minimal read: we do not yet have PHOTON-FORMAT.md samples.
    # Store whole file as base_weights and document UNKNOWN parser coverage.
    raw = photon_path.read_bytes()
    if len(raw) == 0:
        raise LegacyPhotonError("empty legacy file")

    digest = sha256_file(photon_path)

    writer = LatticeWriter()
    writer.set_manifest(
        {
            "source_format": "photon-legacy",
            "source_sha256": digest,
            "converter_version": converter_version,
            "hierarchy_method": "HierGen-style hierarchy",
            "parser_coverage": "UNKNOWN",
            "note": (
                "Legacy importer stored the full .photon bytes as base_weights. "
                "Structured section mapping is UNKNOWN until verified against real samples."
            ),
        }
    )
    writer.add_section("base_weights", raw)
    writer.add_section(
        "provenance",
        (
            f"source=photon-legacy\nsource_sha256={digest}\n"
            f"converter={converter_version}\ncoverage=UNKNOWN\n"
        ).encode(),
    )
    writer.write(lattice_path)

    return {
        "source_sha256": digest,
        "lattice_path": str(lattice_path),
        "parser_coverage": "UNKNOWN",
    }
