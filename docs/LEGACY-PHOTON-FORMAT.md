# LEGACY-PHOTON-FORMAT.md

**Status: UNKNOWN** for arbitrary real-world `.photon` files until tested against samples (e.g. public sample if supplied).

## Importer contract (`lattice import-photon`)

- Read-only. Never writes `.photon`. Never auto-converts on load.
- On success: emits a new `.lattice` with `base_weights` holding the source bytes (byte-identical) and a `provenance` section.
- On failure: report the specific rule and stop. No repair attempts.
- `parser_coverage` field is set to `UNKNOWN` in this release.
