# CORTEX-LATTICE

**Local-first GGUF → `.lattice` converter and Lattice Engine runtime**

Version **0.1.0-alpha** (experimental).

CORTEX-LATTICE is a green-field implementation created without copying a
PHOTON Rebuilt source tree. It includes an experimental, opaque importer for
legacy `.photon` files; that compatibility feature does not make this project
an official PHOTON implementation or imply affiliation with Fujitsu or Kozuchi.

The original CORTEX-LATTICE code and project documentation are licensed under
the **MIT License**. See `LICENSE`. The MIT license permits commercial and
noncommercial use, modification, redistribution, and sale, subject to its
notice-retention condition. No additional project-level use or fee restriction
is imposed. Third-party dependencies, model weights, and external materials
remain subject to their own licenses.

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

- Local-first; no telemetry or background network is intended.
- Current `lattice pack` wraps the input file as opaque `base_weights`; GGUF header/tensor parsing is not yet implemented.
- Fail-closed validation is intended; complete rule-by-rule verification is **UNKNOWN** pending Gate C.
- Weight byte-identity: **UNKNOWN** pending execution of the existing test and Gate C integration tests.
- Deterministic output: **UNKNOWN** pending execution of the existing test and Gate C integration tests.
- Provider isolation: backends are intended to remain behind interfaces.
- Truth-status labels in docs: OFFICIAL | CONSENSUS | PLAUSIBLE | SPECULATIVE | UNKNOWN.

## Architecture (anatomical)

| Subsystem | Responsibility | Status |
|-----------|----------------|--------|
| Cortex | Hierarchy weights / generation | Experimental |
| Skeleton | `.lattice` format + validation | Partial; audit identified validation gaps |
| Spine | Hashing, limits, safe paths | Partial; test suite not executed in this audit |
| Memory | Bundle cache | Partial |
| Senses | GGUF reader, backends | Partial |
| Lungs | Conversion / calibration | Experimental |
| Voice | CLI + chat | CLI present; chat status UNKNOWN |
| Archive | Provenance + legal | Partial |
| Soul | Privacy + truth-status rules | Present; repo-wide verification UNKNOWN |

## Development

```bash
make install
make lint
make typecheck
make test
```

The Gate B command set has not been executed in this audit environment. See
`docs/AUDIT-2.md` for exact limitations and findings.

## Known issues / UNKNOWN

- Conversion quality: **UNKNOWN**
- Long-context accuracy: **UNKNOWN**
- Legacy `.photon` structured parse: **UNKNOWN** (the current importer stores the entire source file as an opaque `base_weights` section).
- Native `lattice-core`: placeholder target only; successful native build is **UNKNOWN**.
- Full format-rule coverage, fuzz safety, and 90% format/util coverage: **UNKNOWN**.

## License

CORTEX-LATTICE's original code and documentation are licensed under the MIT
License. The complete terms are in `LICENSE`. Third-party components and
model assets retain their own applicable licenses.
