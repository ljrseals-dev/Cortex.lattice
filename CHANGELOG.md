# Changelog

## 0.1.0-alpha — 2026-12-07

- Green-field CORTEX-LATTICE scaffold per master completion prompt.
- `.lattice` v1 format: preamble, canonical JSON header, sections, validation.
- CLI: `verify`, `inspect`, `pack`, `extract`, `import-photon`.
- Unit tests for format rules, determinism, weight byte-identity, safe paths, legacy opaque import.
- Docs: LEGAL, RENAME, LATTICE-FORMAT, ARCHITECTURE, SECURITY, PROVENANCE, etc.
- CI: lint, typecheck, pytest, network-ban, dangerous-construct, name-hygiene checks.
- No telemetry. Network only in `util/download.py` on explicit command.
