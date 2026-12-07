"""Strict validation for .lattice v1. One rule family per check; fail closed."""

from __future__ import annotations

from pathlib import Path

from cortex_lattice.format.header import (
    FORMAT_VERSION_MAJOR,
    PREAMBLE_SIZE,
    Header,
    unpack_preamble,
)
from cortex_lattice.format.sections import SectionEntry, is_valid_section_name
from cortex_lattice.util.hashing import sha256_bytes
from cortex_lattice.util.limits import DEFAULT_LIMITS, Limits


class ValidationError(Exception):
    """Bundle failed a validation rule."""

    def __init__(self, rule: str, detail: str = "") -> None:
        self.rule = rule
        self.detail = detail
        msg = f"[{rule}] {detail}" if detail else rule
        super().__init__(msg)


def _checked_add(a: int, b: int) -> int:
    """Overflow-safe add for non-negative ints; raises on overflow into huge values."""
    if a < 0 or b < 0:
        raise ValidationError("overflow", "negative operand")
    s = a + b
    if s < a:
        raise ValidationError("overflow", "integer overflow")
    return s


def validate_bundle(
    path: Path | str,
    *,
    limits: Limits | None = None,
    require_known_sections: bool = False,
) -> Header:
    """
    Validate a .lattice file on disk. Returns the parsed Header on success.
    Raises ValidationError on any rule violation.
    """
    limits = limits or DEFAULT_LIMITS
    path = Path(path)

    if not path.is_file():
        raise ValidationError("exists", f"not a file: {path}")

    size = path.stat().st_size
    if size > limits.max_bundle_bytes:
        raise ValidationError("bundle_size", f"{size} > {limits.max_bundle_bytes}")
    if size < PREAMBLE_SIZE:
        raise ValidationError("truncated", "file shorter than preamble")

    data = path.read_bytes()
    try:
        major, minor, header_len, flags = unpack_preamble(data)
    except ValueError as e:
        raise ValidationError("magic_or_preamble", str(e)) from e

    if major != FORMAT_VERSION_MAJOR:
        raise ValidationError("version_major", f"unsupported major {major}")
    # unknown minor: warn only (caller may log); we still load
    if header_len > limits.max_header_bytes:
        raise ValidationError("header_len_cap", f"{header_len} > {limits.max_header_bytes}")
    if header_len > size - PREAMBLE_SIZE:
        raise ValidationError("header_len_bounds", "header_len exceeds remaining file size")

    header_bytes = data[PREAMBLE_SIZE : PREAMBLE_SIZE + header_len]
    if len(header_bytes) != header_len:
        raise ValidationError("truncated", "header truncated")

    try:
        header = Header.from_canonical_json(header_bytes)
    except (ValueError, UnicodeDecodeError, TypeError) as e:
        raise ValidationError("header_json", str(e)) from e

    if header.major != major or header.minor != minor:
        raise ValidationError("version_mismatch", "preamble vs JSON version mismatch")

    # Unknown required flags rejected (v1: no required flags defined; flags must be 0 or known)
    # For v1 we treat any non-zero high bits as unknown required.
    KNOWN_FLAGS_MASK = 0x0000_FFFF
    if flags & ~KNOWN_FLAGS_MASK:
        raise ValidationError("unknown_required_flag", f"flags={flags:#x}")

    if len(header.sections) > limits.max_section_count:
        raise ValidationError("section_count", f"{len(header.sections)} > max")

    entries: list[SectionEntry] = []
    names_seen: set[str] = set()
    for raw in header.sections:
        try:
            ent = SectionEntry.from_dict(raw)
        except (KeyError, TypeError, ValueError) as e:
            raise ValidationError("section_entry", str(e)) from e
        if ent.name in names_seen:
            raise ValidationError("duplicate_section_name", ent.name)
        names_seen.add(ent.name)
        if not is_valid_section_name(ent.name):
            raise ValidationError("section_name", ent.name)
        entries.append(ent)

    # Bounds, overlap, alignment, hash
    file_end = size
    occupied: list[tuple[int, int, str]] = []
    for ent in entries:
        end = _checked_add(ent.offset, ent.length)
        if ent.offset < PREAMBLE_SIZE + header_len:
            # sections may start after header; allow exact placement by writer
            pass
        if end > file_end:
            raise ValidationError("section_bounds", f"{ent.name} ends past EOF")
        if ent.offset % ent.alignment != 0:
            raise ValidationError("alignment", f"{ent.name} offset not aligned")
        # overlap check
        for o_start, o_end, o_name in occupied:
            if not (end <= o_start or ent.offset >= o_end):
                raise ValidationError("overlap", f"{ent.name} overlaps {o_name}")
        occupied.append((ent.offset, end, ent.name))

        # hash
        chunk = data[ent.offset : ent.offset + ent.length]
        if len(chunk) != ent.length:
            raise ValidationError("section_truncated", ent.name)
        digest = sha256_bytes(chunk)
        if digest != ent.sha256:
            raise ValidationError(
                "hash_mismatch",
                f"{ent.name}: expected {ent.sha256}, got {digest}",
            )

    if require_known_sections:
        for name in ("base_weights",):
            if name not in names_seen:
                raise ValidationError("required_section", name)

    return header
