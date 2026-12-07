"""Resource limits. Fail closed on overflow / oversize."""

from __future__ import annotations

import os
from dataclasses import dataclass


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None:
        return default
    try:
        v = int(raw)
        return v if v > 0 else default
    except ValueError:
        return default


@dataclass(frozen=True)
class Limits:
    max_bundle_bytes: int = 4 * 1024 * 1024 * 1024  # 4 GiB
    max_header_bytes: int = 16 * 1024 * 1024  # 16 MiB
    max_tensor_count: int = 100_000
    max_string_len: int = 1_048_576
    max_section_count: int = 64
    alignment: int = 64

    @classmethod
    def from_env(cls) -> Limits:
        return cls(
            max_bundle_bytes=_env_int("LATTICE_MAX_BUNDLE_BYTES", 4 * 1024 * 1024 * 1024),
            max_header_bytes=_env_int("LATTICE_MAX_HEADER_BYTES", 16 * 1024 * 1024),
            max_tensor_count=_env_int("LATTICE_MAX_TENSOR_COUNT", 100_000),
            max_string_len=_env_int("LATTICE_MAX_STRING_LEN", 1_048_576),
            max_section_count=_env_int("LATTICE_MAX_SECTION_COUNT", 64),
        )


DEFAULT_LIMITS = Limits.from_env()
