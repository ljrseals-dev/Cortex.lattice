# RENAME.md

Status: executed for green-field scaffold (no prior PHOTON Rebuilt tree was supplied).

## Identity map

| Item | Old | New |
|------|-----|-----|
| Project | PHOTON Rebuilt | CORTEX-LATTICE |
| Runtime | Shino Engine | Lattice Engine |
| CLI | shino-engine | lattice |
| Python package | photon_rebuilt | cortex_lattice |
| Native worker | photon-core | lattice-core |
| Bundle extension | .photon | .lattice |
| Legacy extension | n/a | .photon (import only) |
| Cache dir | .photon/ | .lattice/ |

## Shim

A future release may ship a `shino-engine` console script that prints a one-line deprecation notice and forwards to `lattice`. Not present in 0.1.0-alpha (green-field).

## Cache migration

No automatic migration (no prior `.photon` cache in this tree). Documented for operators: confirm before moving `.photon/bundles` → `.lattice/bundles`.
