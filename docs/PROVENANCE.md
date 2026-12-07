# PROVENANCE.md

## Baseline

Green-field CORTEX-LATTICE 0.1.0-alpha scaffold created 2026-12-07 from the master completion prompt, without a PHOTON Rebuilt source tree.

## Pins

| Component | Pin | Status |
|-----------|-----|--------|
| llama.cpp | `527b67126edabbaec810786ef4ffa98046f6e7b0` | Documented; enforced when native path lands |
| Python | ≥ 3.11 | Enforced in pyproject |
| NumPy | ≥ 1.26 | pyproject |
| Jinja2 | ≥ 3.1 | pyproject |

## Truth-status discipline

All docs use: **OFFICIAL | CONSENSUS | PLAUSIBLE | SPECULATIVE | UNKNOWN**.

## File hashes

Recorded after freeze of this scaffold (run `find . -type f ! -path './.git/*' | sort | xargs sha256sum` in release process).
