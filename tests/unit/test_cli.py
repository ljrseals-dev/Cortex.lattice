"""CLI smoke tests."""

from __future__ import annotations

from pathlib import Path

from cortex_lattice.cli import main
from cortex_lattice.format.writer import LatticeWriter


def test_cli_verify_ok(tmp_path: Path, capsys: object) -> None:
    p = tmp_path / "t.lattice"
    w = LatticeWriter()
    w.set_manifest({"source_model": "x"})
    w.add_section("base_weights", b"1234")
    w.write(p)
    try:
        main(["verify", str(p)])
    except SystemExit as e:
        assert e.code == 0
