# Gate B — Repository audit

**Audit branch:** `phase2/gate-b-audit`
**Audit base:** `3bf8d514f91e279ac7a0d7cade4e3d41b1206215`
**Audit status:** Partial — source review completed for the files listed below; executable checks NOT RUN because the audit runtime could not resolve GitHub to clone the repository.
**Licensing update:** The earlier Gate A Option A interpretation was superseded by the repository owner's explicit direction to use MIT for all original CORTEX-LATTICE code and project-authored documentation. The repository provenance record describes this as a green-field scaffold with no PHOTON Rebuilt source tree supplied or copied.

## 1. Commands and execution evidence

Required command sequence:

```sh
make install lint typecheck test
```

**NOT RUN.** Attempted to obtain the branch for execution:

```sh
git clone --branch phase2/gate-b-audit --depth 1 https://github.com/ljrseals-dev/Cortex.lattice.git /tmp/Cortex.lattice
```

Actual output:

```text
Cloning into '/tmp/Cortex.lattice'...
fatal: unable to access 'https://github.com/ljrseals-dev/Cortex.lattice.git/': Could not resolve host: github.com
```

No install, lint, typecheck, pytest, coverage, grep, fuzz, or native build command was executed. No passing result is claimed. The GitHub connector was used to inspect individual files; it cannot execute the repository's Makefile.

## 2. Files inspected

The source review fetched these files from the audit branch: `Makefile`, `README.md`, `LICENSE`, `NOTICE`, `CREDITS.md`, `pyproject.toml`, `.github/workflows/ci.yml`, `src/cortex_lattice/cli.py`, `src/cortex_lattice/format/header.py`, `reader.py`, `validate.py`, `writer.py`, `sections.py`, `legacy_photon.py`, `src/cortex_lattice/util/download.py`, `hashing.py`, `limits.py`, `safepaths.py`, `src/cortex_lattice/backends/base.py`, `tests/unit/test_format.py`, `tests/unit/test_cli.py`, `tests/unit/test_safepaths.py`, and `native/CMakeLists.txt`.

This is a file-level source review, not a complete checkout or repository-wide scan.

## 3. Licensing and provenance reconciliation

- **DONE in this branch:** Root `LICENSE` now contains the standard MIT License, with copyright assigned to Lewis James Seals Jr.
- **DONE in this branch:** `pyproject.toml` declares MIT and uses the OSI-approved MIT classifier.
- **DONE in this branch:** `README.md`, `NOTICE`, `CREDITS.md`, and `docs/LEGAL.md` state that original CORTEX-LATTICE code and project-authored documentation are MIT-licensed.
- **DONE in this branch:** `docs/PROVENANCE.md` records a green-field scaffold created without a PHOTON Rebuilt source tree. The existing legacy importer stores opaque input bytes; it does not port the upstream converter or runtime.
- **DONE in this branch:** `docs/RENAME.md` now distinguishes a new implementation from a source-tree rename.
- **Scope:** MIT applies to original CORTEX-LATTICE code and project-authored documentation. Third-party dependencies, model weights, tokenizers, and external material remain under their own applicable licenses.
- **NOT CLAIMED:** The project does not claim ownership of PHOTON research, Fujitsu/Kozuchi marks, external model assets, or third-party components.
- **Evidence basis:** Repository `docs/PROVENANCE.md` and `docs/RENAME.md` explicitly state that no PHOTON Rebuilt source tree was supplied or copied when the green-field scaffold was created.

## 4. Source-review findings

### F-01 — Section offsets can point into the header

**Status: CONFIRMED by source inspection; not runtime-tested.**

In `format/validate.py`, the check for an offset before `PREAMBLE_SIZE + header_len` contains only `pass`. The validator does not reject a section whose payload overlaps the preamble or header. The overlap list compares sections against other sections but does not reserve the header range.

**Risk:** A crafted bundle may treat header bytes as section payload and bypass the intended section-layout boundary.

### F-02 — Unknown flag bits are accepted in the low 16 bits

**Status: CONFIRMED by source inspection; not runtime-tested.**

`KNOWN_FLAGS_MASK = 0x0000_FFFF` permits every low-order bit, although the adjacent comment says no required flags are defined for v1. There is no enumerated known-flag set.

**Risk:** An undefined flag can be accepted as if it were known.

### F-03 — Duplicate JSON keys are not rejected

**Status: CONFIRMED by source inspection; not runtime-tested.**

`Header.from_canonical_json` uses default `json.loads` behavior without an `object_pairs_hook` duplicate-key check.

**Risk:** Duplicate keys are silently resolved by the JSON parser, leaving ambiguous header interpretation.

### F-04 — Bundle hash is not verified by the validator

**Status: CONFIRMED by source inspection; not runtime-tested.**

The writer places `bundle_sha256` in the manifest, but `validate_bundle` verifies section hashes and does not recompute or compare the manifest's bundle hash.

**Risk:** A manifest bundle hash can be stale or forged without causing validation failure.

### F-05 — Reader loads the complete bundle into memory

**Status: CONFIRMED by source inspection; not runtime-tested.**

`LatticeReader.__init__` calls `validate_bundle` and then calls `read_bytes()` again. Validation itself also reads the complete file. The configured bundle cap is 4 GiB.

**Risk:** Large valid bundles can require multiple full-size allocations and cause memory pressure.

### F-06 — Writer uses a predictable temporary filename

**Status: CONFIRMED by source inspection; not runtime-tested.**

`LatticeWriter.write` writes to `<target>.tmp` and then replaces the target. The temporary file is not created exclusively and cleanup on write failure is not implemented.

**Risk:** Concurrent writes can collide; stale temporary files can remain after failures.

### F-07 — Extraction does not enforce a fresh output directory

**Status: CONFIRMED by source inspection; not runtime-tested.**

`extract_to` uses `mkdir(parents=True, exist_ok=True)` and then `write_bytes` for each output file. Existing files under the bundle-key directory can therefore be overwritten, despite the method docstring saying it creates a fresh directory and never overwrites arbitrary paths.

**Risk:** Repeated extraction can overwrite prior cache contents.

### F-08 — GGUF conversion is not implemented by the current pack command

**Status: CONFIRMED by source inspection; not runtime-tested.**

`cli.py::_cmd_pack` reads the supplied input as raw bytes and stores those bytes in `base_weights`. The fetched `convert/gguf_reader.py` path was not available at the inspected branch path; no GGUF header, metadata, or tensor-table parsing is performed by the fetched CLI implementation.

**Risk:** README quick-start wording can be read as promising actual GGUF parsing. The current behavior is raw-file wrapping, not a verified GGUF-to-tensor conversion.

### F-09 — Legacy importer is opaque, not a structured parser

**Status: CONFIRMED by source inspection.**

`format/legacy_photon.py` stores the entire legacy file as `base_weights`, records parser coverage as `UNKNOWN`, and writes a provenance section. No structured `.photon` field mapping is implemented.

**Risk:** Compatibility with real legacy files is unknown. This is explicitly disclosed in the updated README.

### F-10 — llama.cpp pin enforcement is not evidenced

**Status: CONFIRMED gap in inspected files; repository-wide absence NOT PROVEN.**

`CREDITS.md` says the pin is documented in `docs/PROVENANCE.md` and enforced in `build.py` / CI. Fetching root `build.py` returned 404. The inspected `.github/workflows/ci.yml` contains no llama.cpp commit-pin check.

**Risk:** The required commit `527b67126edabbaec810786ef4ffa98046f6e7b0` is not demonstrated to be enforced.

### F-11 — Native target is a placeholder

**Status: CONFIRMED by source inspection; build NOT RUN.**

`native/CMakeLists.txt` creates a static library from `placeholder.cpp` and comments that real sources land when ported. This is not evidence of a functioning native engine.

**Risk:** Native runtime/build capability must remain marked UNKNOWN or placeholder.

## 5. Network, telemetry, and dangerous-construct review

- **Observed allowlisted network module:** `src/cortex_lattice/util/download.py` imports `urllib.request` and exposes `download_url_to_file`. It checks for `http://` or `https://`; the fetched CLI contains no download command or call to this function.
- **CI rule inspected:** `.github/workflows/ci.yml` has a grep-based network-import check that excludes `util/download.py`, plus a scan for `shell=True`, `eval(`, `exec(`, `pickle`, and `marshal`.
- **CI gaps observed:** The workflow does not contain the required llama.cpp pin check, coverage invocation, telemetry-specific dependency check, or secret scan described in the Phase 2 brief.
- **Dependencies declared in inspected `pyproject.toml`:** runtime `numpy` and `jinja2`; optional `torch`; development tools `pytest`, `pytest-cov`, `ruff`, `mypy`, and `hypothesis`. No telemetry package is declared in that file.
- **NOT RUN:** A full repository grep for `socket`, `urllib`, `requests`, `http`, telemetry, `eval`, `exec`, `pickle`, `marshal`, and `shell=True`. GitHub code-search results were not treated as grep proof.

## 6. Product-name hygiene

The inspected README, NOTICE, CREDITS, and legacy importer contain lineage and attribution references. The CLI exposes the legacy command `import-photon`. The CI product-name check inspects selected source/config extensions and checks Fujitsu/Kozuchi, but does not check PHOTON and does not cover every file type.

**NOT RUN:** Required repository-wide grep proving that Fujitsu, Kozuchi, and PHOTON occur only in permitted attribution, legal, and legacy-importer paths. No clean grep result is claimed.

## 7. Existing tests versus executed tests

The fetched `tests/unit/test_format.py` contains tests for basic round-trip/hash, deterministic output, bad magic, truncated header, wrong section hash, byte identity, extraction, unknown major, and the magic constant. `tests/unit/test_cli.py` contains a CLI verify smoke test. `tests/unit/test_safepaths.py` contains traversal and containment tests.

These tests were inspected, not run. They do not establish passing validation for every rule listed in Gate C. No coverage percentage is available.

## 8. README claim disposition

The README now marks byte identity, determinism, complete fail-closed validation, fuzzing, and coverage as **UNKNOWN** until tests are executed and expanded. The raw-file behavior of `lattice pack` and opaque legacy importer are disclosed.

## 9. Gate B result

**Gate B is PARTIAL / BLOCKED on execution evidence.** Static source review is recorded, and README/license documentation has been corrected. The required `make install lint typecheck test`, repository-wide grep scans, and runtime validation remain NOT RUN.

### Changed in this audit branch

- `LICENSE`
- `README.md`
- `pyproject.toml`
- `NOTICE`
- `CREDITS.md`
- `docs/LEGAL.md`
- `docs/RENAME.md`
- `docs/AUDIT-2.md`

### Ran

- GitHub file fetches and source inspection only.
- Git clone attempt shown above; failed before checkout.

### Not run

- `make install lint typecheck test`
- Repository-wide grep/security scans
- pytest/coverage
- Parser fuzzing
- Native build or sanitizers

### Next gate

Stop here for Gate B review. Gate C is not started.
