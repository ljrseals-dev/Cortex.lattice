# AUDIT.md

Green-field audit (no prior PHOTON tree).

| Area | Finding | Status |
|------|---------|--------|
| Format | New `.lattice` v1 implemented with tests | Working |
| Legacy | Opaque importer only | UNKNOWN coverage |
| Native | lattice-core not present | To build |
| Telemetry | None | Present (absent by design) |
| Network | Only `util/download.py` | Present |
| Name hygiene | No Fujitsu/Kozuchi/PHOTON in product paths | Present |
