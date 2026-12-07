"""Read and extract .lattice v1 bundles. Fail closed."""

from __future__ import annotations

from pathlib import Path

from cortex_lattice.format.header import Header
from cortex_lattice.format.sections import SectionEntry
from cortex_lattice.format.validate import ValidationError, validate_bundle
from cortex_lattice.util.hashing import sha256_bytes
from cortex_lattice.util.limits import DEFAULT_LIMITS, Limits
from cortex_lattice.util.safepaths import UnsafePathError, resolve_under


class LatticeReader:
    def __init__(self, path: Path | str, *, limits: Limits | None = None) -> None:
        self.path = Path(path)
        self.limits = limits or DEFAULT_LIMITS
        self.header: Header = validate_bundle(self.path, limits=self.limits)
        self._data = self.path.read_bytes()

    def section_names(self) -> list[str]:
        return [str(s["name"]) for s in self.header.sections]

    def read_section(self, name: str) -> bytes:
        for raw in self.header.sections:
            if raw.get("name") == name:
                ent = SectionEntry.from_dict(raw)
                chunk = self._data[ent.offset : ent.offset + ent.length]
                if len(chunk) != ent.length:
                    raise ValidationError("section_truncated", name)
                if sha256_bytes(chunk) != ent.sha256:
                    raise ValidationError("hash_mismatch", name)
                return chunk
        raise KeyError(name)

    def extract_to(
        self,
        target_dir: Path | str,
        *,
        bundle_sha256: str | None = None,
    ) -> Path:
        """
        Extract sections into target_dir / <bundle_sha256> / using sanitized names.
        Creates a fresh directory; never overwrites arbitrary paths.
        """
        target_dir = Path(target_dir)
        target_dir.mkdir(parents=True, exist_ok=True)
        key = bundle_sha256 or str(
            self.header.manifest.get("bundle_sha256") or sha256_bytes(self._data[:64])
        )
        # sanitize key to safe directory name
        safe_key = "".join(c if c.isalnum() or c in "-_" else "_" for c in key)[:128]
        out_root = target_dir / safe_key
        out_root.mkdir(parents=True, exist_ok=True)

        for name in self.section_names():
            try:
                dest = resolve_under(out_root, f"{name}.bin")
            except UnsafePathError as e:
                raise ValidationError("path_traversal", str(e)) from e
            data = self.read_section(name)
            dest.write_bytes(data)
        return out_root
