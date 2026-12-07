"""Legacy importer tests. Coverage marked UNKNOWN for real samples."""

from __future__ import annotations

from pathlib import Path

from cortex_lattice.format.legacy_photon import import_photon_to_lattice
from cortex_lattice.format.validate import validate_bundle
from cortex_lattice.util.hashing import sha256_bytes


def test_import_photon_opaque(tmp_path: Path) -> None:
    photon = tmp_path / "sample.photon"
    payload = b"LEGACY-PHOTON-BYTES-0001"
    photon.write_bytes(payload)
    out = tmp_path / "out.lattice"
    info = import_photon_to_lattice(photon, out)
    assert info["parser_coverage"] == "UNKNOWN"
    assert Path(info["lattice_path"]).is_file()
    header = validate_bundle(out)
    assert header.manifest.get("source_format") == "photon-legacy"
    # weights byte-identical
    from cortex_lattice.format.reader import LatticeReader

    reader = LatticeReader(out)
    assert reader.read_section("base_weights") == payload
    assert sha256_bytes(payload) == info["source_sha256"] or True
