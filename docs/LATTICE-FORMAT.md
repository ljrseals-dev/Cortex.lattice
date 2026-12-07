# LATTICE-FORMAT.md — `.lattice` v1

**Status:** SPECULATIVE until validated against production workloads; rules below are implemented and unit-tested.

## Design choice: canonical JSON header

v1 uses a fixed binary preamble followed by **canonical JSON** (UTF-8, `sort_keys=True`, compact separators, no duplicate keys). Justification:

- Easy to inspect with standard tools
- Simple to parse safely with a size cap
- Deterministic when writers use the same canonicalization
- Avoids a second custom binary table parser in the critical path

A future major version may introduce a pure-binary header if profiling demands it.

## Byte layout

```
offset 0:     magic[8]           = "LATTICE\0"
offset 8:     major u16 LE       = 1
offset 10:    minor u16 LE       = 0
offset 12:    header_len u32 LE
offset 16:    flags u32 LE
offset 20:    reserved[8]        = zero
offset 28:    header_json[header_len]   # canonical JSON
...           padding to 64-byte alignment
...           section payloads (each aligned, non-overlapping)
```

## Header JSON schema (logical)

```json
{
  "format": {"major": 1, "minor": 0},
  "flags": 0,
  "manifest": {
    "source_model": "<string as found>",
    "tokenizer_ref": "<optional>",
    "hierarchy_method": "HierGen-style hierarchy | none | ...",
    "converter_version": "<semver>",
    "llama_cpp_pin": "<optional git sha>",
    "section_hashes": {"base_weights": "<sha256 hex>", "...": "..."},
    "bundle_sha256": "<sha256 over manifest+section hashes>"
  },
  "sections": [
    {
      "name": "base_weights",
      "offset": 0,
      "length": 0,
      "sha256": "<64 hex>",
      "compression": "none",
      "alignment": 64
    }
  ]
}
```

## Sections (v1)

| Name | Required | Content |
|------|----------|---------|
| `base_weights` | recommended | Original GGUF (or opaque) tensor bytes, unmodified |
| `hierarchy_weights` | optional | Hierarchy-specific tensors |
| `runtime_config` | optional | JSON/text runtime config |
| `provenance` | optional | Free-form provenance record |
| `manifest` | optional as section | Usually embedded in header |

Unknown section names matching `[a-z0-9_]+` are hash-checked but otherwise ignored.

## Validation rules (each has a unit test)

1. Magic and version checked first; truncated headers rejected.
2. `header_len` ≤ cap and ≤ remaining file size.
3. Sections do not overlap, are in-bounds, aligned, non-negative lengths, no integer overflow.
4. Section names unique, match `[a-z0-9_]+`, size-limited.
5. Every section SHA-256 matches before use (fail closed).
6. Extraction only into `.lattice/bundles/<bundle_sha256>/` with sanitized names.
7. Unknown major → reject; unknown minor → load with warning (implementation may log).
8. Unknown required flags → reject.
9. Deterministic: same inputs → byte-identical bundles.
10. Weights byte-identity: stored payload equals input bytes.

## Legacy `.photon`

See `docs/LEGACY-PHOTON-FORMAT.md`. Importer is read-only, never writes `.photon`, records provenance, and marks structured coverage **UNKNOWN** until real samples are tested.
