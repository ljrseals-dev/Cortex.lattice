# RENAME.md

Status: green-field CORTEX-LATTICE scaffold; no prior PHOTON Rebuilt source tree
was supplied or copied.

## Identity map

| Item | Historical reference | Current project |
|------|---------------------|-----------------|
| Project | PHOTON Rebuilt (reference only) | CORTEX-LATTICE |
| Runtime | Shino Engine (design reference) | Lattice Engine |
| CLI | shino-engine (design reference) | lattice |
| Python package | photon_rebuilt (historical name) | cortex_lattice |
| Native worker | photon-core (historical name) | lattice-core |
| Bundle extension | .photon (legacy format) | .lattice |
| Legacy extension | n/a | .photon (import only) |
| Cache dir | .photon/ (legacy convention) | .lattice/ |

This is a new implementation and rename/branding exercise, not a source-tree
rename or a claim that PHOTON Rebuilt code was copied.

## Shim

A future release may ship a `shino-engine` console script that prints a one-line
deprecation notice and forwards to `lattice`. Not present in 0.1.0-alpha.

## Cache migration

No automatic migration (no prior `.photon` cache in this tree). Documented for
operators: confirm before moving `.photon/bundles` → `.lattice/bundles`.
