# CORTEX-LATTICE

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

## 100-trees orchestration (optional)

CORTEX-LATTICE can explicitly delegate task routing, evaluation, benchmarking,
and review workflows to [100-trees](https://github.com/ljrseals-dev/100-trees).
This remains a separate, optional tool; it is not imported or started during
normal CORTEX-LATTICE operations.

```bash
pip install -e ".[orchestration]"
lattice ctree -- route "review the conversion pipeline"
lattice ctree -- eval --spec oss-moe-30b
lattice ctree -- portfolio
```

See [docs/INTEGRATION-100-TREES.md](docs/INTEGRATION-100-TREES.md) for
installation, delegation boundaries, and safety notes. HTTP-backed ctree
experiments can send prompts/source to the configured endpoint; review/run
modes can execute generated code or test commands. Use controlled endpoints
and isolated environments for untrusted work.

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
