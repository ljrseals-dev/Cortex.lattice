"""Section table entries for .lattice v1."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Final

KNOWN_SECTIONS: Final[frozenset[str]] = frozenset(
    {
        "manifest",
        "base_weights",
        "hierarchy_weights",
        "runtime_config",
        "provenance",
    }
)

_NAME_RE = re.compile(r"^[a-z0-9_]+$")


def _coerce_int(value: object, field: str) -> int:
    """Convert supported JSON integer representations without unsafe typing."""
    if isinstance(value, bool) or not isinstance(value, (int, str, bytes, bytearray)):
        raise ValueError(f"{field} must be an integer")
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"{field} must be an integer") from exc


def known_section_names() -> frozenset[str]:
    return KNOWN_SECTIONS


def is_valid_section_name(name: str) -> bool:
    if not name or len(name) > 64:
        return False
    return bool(_NAME_RE.match(name))


@dataclass(frozen=True)
class SectionEntry:
    name: str
    offset: int
    length: int
    sha256: str
    compression: str = "none"  # v1: only none
    alignment: int = 64

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "offset": self.offset,
            "length": self.length,
            "sha256": self.sha256,
            "compression": self.compression,
            "alignment": self.alignment,
        }

    @classmethod
    def from_dict(cls, d: dict[str, object]) -> SectionEntry:
        name = str(d["name"])
        if not is_valid_section_name(name):
            raise ValueError(f"invalid section name: {name!r}")
        offset = _coerce_int(d["offset"], "offset")
        length = _coerce_int(d["length"], "length")
        sha256 = str(d["sha256"])
        compression = str(d.get("compression", "none"))
        alignment = _coerce_int(d.get("alignment", 64), "alignment")
        if offset < 0 or length < 0:
            raise ValueError("negative offset/length")
        if compression != "none":
            raise ValueError("v1 supports compression=none only")
        if alignment <= 0 or (alignment & (alignment - 1)) != 0:
            raise ValueError("alignment must be a positive power of two")
        if len(sha256) != 64 or any(c not in "0123456789abcdef" for c in sha256.lower()):
            raise ValueError("sha256 must be 64 hex chars")
        return cls(
            name=name,
            offset=offset,
            length=length,
            sha256=sha256.lower(),
            compression=compression,
            alignment=alignment,
        )
