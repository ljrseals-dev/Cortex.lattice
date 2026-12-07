# ARCHITECTURE.md

Anatomical style aligned with 5-Senses standards.

| Subsystem | Responsibility | Status |
|-----------|----------------|--------|
| Cortex | Hierarchy weights and generation logic | Experimental |
| Skeleton | `.lattice` container format and validation | Working |
| Spine | Hashing, limits, safe paths, fail-closed checks | Working |
| Memory | Bundle cache and mmap loading | Partial (extract-to-cache Working; mmap TBD) |
| Senses | GGUF reader and backend adapters | Partial (minimal GGUF magic check Working) |
| Lungs | Conversion and calibration pipeline | Experimental |
| Voice | CLI and chat runtime | Working (CLI); chat stub |
| Archive | Provenance and legal records | Working |
| Soul | Truth-status labels, local-first and privacy rules | Present |

## Provider isolation

Domain logic (`format/`, `convert/`, `util/`) never imports llama.cpp, Torch, or CUDA directly. Backends live behind `backends/base.py`. `lattice inspect` and `lattice verify` function without any backend installed.
