"""lattice CLI — local-first, no background network."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from cortex_lattice import __version__
from cortex_lattice.format.legacy_photon import LegacyPhotonError, import_photon_to_lattice
from cortex_lattice.format.reader import LatticeReader
from cortex_lattice.format.validate import ValidationError, validate_bundle
from cortex_lattice.format.writer import LatticeWriter
from cortex_lattice.integrations.ctree import CTreeUnavailableError, run_ctree
from cortex_lattice.util.hashing import sha256_file


def _cmd_version(_: argparse.Namespace) -> int:
    print(f"lattice {__version__}")
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    try:
        header = validate_bundle(args.path)
    except ValidationError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print("OK")
    print(f"  major={header.major} minor={header.minor}")
    print(f"  sections={len(header.sections)}")
    bsha = header.manifest.get("bundle_sha256")
    if bsha:
        print(f"  bundle_sha256={bsha}")
    return 0


def _cmd_inspect(args: argparse.Namespace) -> int:
    try:
        reader = LatticeReader(args.path)
    except ValidationError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1
    out = {
        "version": {"major": reader.header.major, "minor": reader.header.minor},
        "flags": reader.header.flags,
        "manifest": reader.header.manifest,
        "sections": reader.header.sections,
    }
    print(json.dumps(out, indent=2, sort_keys=True))
    return 0


def _cmd_pack(args: argparse.Namespace) -> int:
    """Pack a raw weights file into a minimal .lattice (base_weights only)."""
    weights = Path(args.weights)
    if not weights.is_file():
        print(f"not a file: {weights}", file=sys.stderr)
        return 1
    data = weights.read_bytes()
    writer = LatticeWriter()
    writer.set_manifest(
        {
            "source_model": args.arch or "unknown",
            "converter_version": __version__,
            "hierarchy_method": "none",
        }
    )
    writer.add_section("base_weights", data)
    if args.provenance:
        writer.add_section("provenance", Path(args.provenance).read_bytes())
    out = Path(args.output)
    writer.write(out)
    print(f"wrote {out} ({out.stat().st_size} bytes)")
    print(f"  weights_sha256={sha256_file(weights)}")
    return 0


def _cmd_extract(args: argparse.Namespace) -> int:
    try:
        reader = LatticeReader(args.path)
        dest = reader.extract_to(args.outdir)
    except (ValidationError, OSError) as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print(f"extracted to {dest}")
    return 0


def _cmd_import_photon(args: argparse.Namespace) -> int:
    try:
        info = import_photon_to_lattice(args.photon, args.output)
    except LegacyPhotonError as e:
        print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print(json.dumps(info, indent=2, sort_keys=True))
    return 0


def _cmd_ctree(args: argparse.Namespace) -> int:
    forwarded = args.arguments
    if forwarded and forwarded[0] == "--":
        forwarded = forwarded[1:]
    try:
        return run_ctree(forwarded)
    except (CTreeUnavailableError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="lattice",
        description="CORTEX-LATTICE — local-first .lattice bundles (no telemetry)",
    )
    p.add_argument("--version", action="store_true", help="print version")
    sub = p.add_subparsers(dest="command")

    v = sub.add_parser("verify", help="validate a .lattice bundle (fail closed)")
    v.add_argument("path")
    v.set_defaults(func=_cmd_verify)

    insp = sub.add_parser("inspect", help="print header/manifest as JSON")
    insp.add_argument("path")
    insp.set_defaults(func=_cmd_inspect)

    pack = sub.add_parser("pack", help="pack raw weights into a minimal .lattice")
    pack.add_argument("weights", help="path to raw weight bytes (e.g. GGUF)")
    pack.add_argument("-o", "--output", required=True, help="output .lattice path")
    pack.add_argument("--arch", default="", help="architecture string to record")
    pack.add_argument("--provenance", default="", help="optional provenance file")
    pack.set_defaults(func=_cmd_pack)

    ext = sub.add_parser("extract", help="extract sections into cache dir")
    ext.add_argument("path")
    ext.add_argument("-o", "--outdir", default=".lattice/bundles")
    ext.set_defaults(func=_cmd_extract)

    imp = sub.add_parser("import-photon", help="convert legacy .photon → .lattice")
    imp.add_argument("photon", help="path to legacy .photon file")
    imp.add_argument("-o", "--output", required=True, help="output .lattice path")
    imp.set_defaults(func=_cmd_import_photon)

    tree = sub.add_parser("ctree", help="explicitly delegate to the optional 100-trees CLI")
    tree.add_argument("arguments", nargs=argparse.REMAINDER,
                      help="arguments passed unchanged to ctree (use -- before them)")
    tree.set_defaults(func=_cmd_ctree)

    return p


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "version", False) or args.command is None:
        if getattr(args, "version", False) or (argv and "--version" in argv):
            raise SystemExit(_cmd_version(args))
        parser.print_help()
        raise SystemExit(0)
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
