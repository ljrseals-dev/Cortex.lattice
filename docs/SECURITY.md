# SECURITY.md

## Principles

- Local-first, zero telemetry, minimal logging (security events only, local, short retention, off by default).
- Fail closed on hash mismatch, path traversal, overflow, oversize.
- No `eval` / `exec` / `pickle` / `marshal` / `shell=True`.
- Network only in `util/download.py`, only on explicit user command.
- Weights stored byte-for-byte; verified by test.

## Resource limits

See `cortex_lattice.util.limits.Limits` and environment overrides in `.env.example`.

## Extraction

Only into `.lattice/bundles/<sanitized_bundle_sha256>/` with component-wise safe path checks.

## CI gates

- Network-ban outside `util/download.py`
- Forbidden constructs grep
- Product-name hygiene (no Fujitsu/Kozuchi in product paths)

## Residual risks (named)

- Legacy `.photon` structured parse: **UNKNOWN**
- Conversion quality / long-context accuracy: **UNKNOWN**
- Native lattice-core not yet implemented: Experimental
