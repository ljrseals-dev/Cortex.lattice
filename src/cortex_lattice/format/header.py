"""Fixed binary preamble + canonical JSON header for .lattice v1."""

from __future__ import annotations

import json
import struct
from dataclasses import dataclass, field
from typing import Any

MAGIC = b"LATTICE\0"  # 8 bytes
FORMAT_VERSION_MAJOR = 1
FORMAT_VERSION_MINOR = 0

# preamble: magic(8) + major(u16) + minor(u16) + header_len(u32) + flags(u32) + reserved(8)
PREAMBLE_FMT = "<8sHHI I 8s"
PREAMBLE_SIZE = struct.calcsize(PREAMBLE_FMT)  # 28


@dataclass
class Header:
    major: int = FORMAT_VERSION_MAJOR
    minor: int = FORMAT_VERSION_MINOR
    flags: int = 0
    manifest: dict[str, Any] = field(default_factory=dict)
    sections: list[dict[str, Any]] = field(default_factory=list)

    def to_canonical_json(self) -> bytes:
        """UTF-8, sorted keys, no whitespace ambiguity, no duplicate keys."""
        obj = {
            "format": {"major": self.major, "minor": self.minor},
            "flags": self.flags,
            "manifest": self.manifest,
            "sections": self.sections,
        }
        # sort_keys + separators gives a deterministic encoding
        text = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return text.encode("utf-8")

    @classmethod
    def from_canonical_json(cls, data: bytes) -> Header:
        obj = json.loads(data.decode("utf-8"))
        if not isinstance(obj, dict):
            raise ValueError("header JSON must be an object")
        fmt = obj.get("format") or {}
        return cls(
            major=int(fmt.get("major", 0)),
            minor=int(fmt.get("minor", 0)),
            flags=int(obj.get("flags", 0)),
            manifest=dict(obj.get("manifest") or {}),
            sections=list(obj.get("sections") or []),
        )


def pack_preamble(header_len: int, flags: int = 0) -> bytes:
    if header_len < 0 or header_len > 0xFFFFFFFF:
        raise OverflowError("header_len out of u32 range")
    return struct.pack(
        PREAMBLE_FMT,
        MAGIC,
        FORMAT_VERSION_MAJOR,
        FORMAT_VERSION_MINOR,
        header_len,
        flags,
        b"\x00" * 8,
    )


def unpack_preamble(data: bytes) -> tuple[int, int, int, int]:
    """Return (major, minor, header_len, flags). Raises on bad magic / short buffer."""
    if len(data) < PREAMBLE_SIZE:
        raise ValueError("truncated preamble")
    magic, major, minor, header_len, flags, _reserved = struct.unpack(
        PREAMBLE_FMT, data[:PREAMBLE_SIZE]
    )
    if magic != MAGIC:
        raise ValueError(f"bad magic: {magic!r}")
    return major, minor, header_len, flags
