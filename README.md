. # CORTEX-LATTICE

**Local-first GGUF → `.lattice` converter and Lattice Engine runtime**

Version **0.1.0-alpha** (experimental).

CORTEX-LATTICE is an independently branded project derived from the unofficial
**PHOTON Rebuilt** lineage (itself based on the published PHOTON paper). It is
**not** affiliated with Fujitsu or Kozuchi. Noncommercial, no-fee. See
`LICENSE`, `NOTICE`, and `CREDITS.md`.

Built to the local-first, truth-status, and anatomical-architecture standards of
[`ljrseals-dev/5-Senses`](https://github.com/ljrseals-dev/5-Senses).

## Quick start

```bash
pip install -e ".[dev]"
lattice --help
lattice verify path/to/bundle.lattice
lattice inspect path/to/bundle.lattice
lattice pack model.gguf -o model.lattice --arch my-arch
lattice import-photon legacy.photon -o migrated.lattice
```

## Design principles

- Local-first, zero telemetry, no background network
- Fail-closed validation (magic, version, bounds, overlap, alignment, SHA-256)
- Weights stored byte-for-byte unchanged (tested)
- Deterministic bundles (tested)
- Provider isolation: backends behind interfaces
- Truth-status labels in docs: OFFICIAL | CONSENSUS | PLAUSIBLE | SPECULATIVE | UNKNOWN

## Architecture (anatomical)

| Subsystem | Responsibility | Status |
|-----------|----------------|--------|
| Cortex | Hierarchy weights / generation | Experimental |
| Skeleton | `.lattice` format + validation | Working |
| Spine | Hashing, limits, safe paths | Working |
| Memory | Bundle cache | Partial |
| Senses | GGUF reader, backends | Partial |
| Lungs | Conversion / calibration | Experimental |
| Voice | CLI + chat | Working / stub |
| Archive | Provenance + legal | Working |
| Soul | Privacy + truth-status rules | Present |

## PHOTON sample asset

Download the upstream PHOTON sample bundle on demand with SHA-256 verification:

```bash
python scripts/download_photon_asset.py
```

The asset is kept outside Git at `.lattice/assets/`. See [PHOTON asset download and provenance](docs/PHOTON-ASSET.md). No network access occurs during install or ordinary CLI startup.

## Development

```bash
make install
make lint
make typecheck
make test
```

## Known issues / UNKNOWN

- Conversion quality: **UNKNOWN**
- Long-context accuracy: **UNKNOWN**
- Legacy `.photon` structured parse: **UNKNOWN** (opaque importer only)
- Native `lattice-core`: not shipped in 0.1.0-alpha

## License

MIT LICENSE — see `LICENSE`.
