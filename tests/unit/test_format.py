"""Unit tests for .lattice format — validation rules and determinism."""

from __future__ import annotations

import struct
from pathlib import Path

import pytest

from cortex_lattice.format.header import MAGIC, PREAMBLE_SIZE, pack_preamble
from cortex_lattice.format.reader import LatticeReader
from cortex_lattice.format.validate import ValidationError, validate_bundle
from cortex_lattice.format.writer import LatticeWriter
from cortex_lattice.util.hashing import sha256_bytes


def _write_minimal(tmp: Path, weights: bytes = b"WEIGHTS") -> Path:
    p = tmp / "t.lattice"
    w = LatticeWriter()
    w.set_manifest({"source_model": "test-arch", "converter_version": "test"})
    w.add_section("base_weights", weights)
    w.write(p)
    return p


def test_round_trip_and_hash(tmp_path: Path) -> None:
    weights = b"\x00\x01\x02\x03" * 100
    p = _write_minimal(tmp_path, weights)
    header = validate_bundle(p)
    reader = LatticeReader(p)
    got = reader.read_section("base_weights")
    assert got == weights
    assert sha256_bytes(got) == sha256_bytes(weights)
    assert "bundle_sha256" in header.manifest


def test_deterministic_output(tmp_path: Path) -> None:
    weights = b"DETERMINISTIC"
    a = tmp_path / "a.lattice"
    b = tmp_path / "b.lattice"
    for out in (a, b):
        w = LatticeWriter()
        w.set_manifest({"source_model": "x", "converter_version": "1"})
        w.add_section("base_weights", weights)
        w.write(out)
    assert a.read_bytes() == b.read_bytes()


def test_bad_magic(tmp_path: Path) -> None:
    p = tmp_path / "bad.lattice"
    p.write_bytes(b"NOTLATT\0" + b"\x00" * 20)
    with pytest.raises(ValidationError) as ei:
        validate_bundle(p)
    assert ei.value.rule in ("magic_or_preamble", "truncated")


def test_truncated_header(tmp_path: Path) -> None:
    p = tmp_path / "trunc.lattice"
    # claim large header_len but short file
    pre = pack_preamble(header_len=10_000)
    p.write_bytes(pre + b"{}")
    with pytest.raises(ValidationError) as ei:
        validate_bundle(p)
    assert ei.value.rule in ("header_len_bounds", "truncated", "header_json")


def test_wrong_hash(tmp_path: Path) -> None:
    p = _write_minimal(tmp_path, b"ABC")
    data = bytearray(p.read_bytes())
    # flip a byte inside the payload (near end)
    data[-1] ^= 0xFF
    p.write_bytes(bytes(data))
    with pytest.raises(ValidationError) as ei:
        validate_bundle(p)
    assert ei.value.rule == "hash_mismatch"


def test_weights_byte_identity(tmp_path: Path) -> None:
    """Weights are stored byte-for-byte unchanged."""
    original = bytes(range(256)) * 4
    p = _write_minimal(tmp_path, original)
    reader = LatticeReader(p)
    assert reader.read_section("base_weights") == original


def test_extract_safe(tmp_path: Path) -> None:
    p = _write_minimal(tmp_path, b"SAFE")
    reader = LatticeReader(p)
    out = reader.extract_to(tmp_path / "cache")
    assert (out / "base_weights.bin").read_bytes() == b"SAFE"


def test_unknown_major_rejected(tmp_path: Path) -> None:
    p = _write_minimal(tmp_path)
    data = bytearray(p.read_bytes())
    # major is at offset 8 (u16 le)
    struct.pack_into("<H", data, 8, 99)
    p.write_bytes(bytes(data))
    with pytest.raises(ValidationError) as ei:
        validate_bundle(p)
    assert ei.value.rule == "version_major"


def test_magic_constant() -> None:
    assert MAGIC == b"LATTICE\0"
    assert len(MAGIC) == 8
    assert PREAMBLE_SIZE == 28
