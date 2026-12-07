# PHOTON sample asset

CORTEX-LATTICE can fetch the public PHOTON Rebuilt sample bundle on demand.
The upstream asset is **not committed to Git**: it is large (upstream documents
approximately 17.6 GB including the first-run extracted copy) and remains
subject to the model publisher's terms.

## Download

From the repository root, using Python 3.11+:

```sh
python scripts/download_photon_asset.py
```

The verified file is written to `.lattice/assets/Inkling2-mini-unlock-PHOTON.photon`.
Override the destination with `--output /path/to/file.photon`.

For an operator-triggered fetch on a persistent, operator-managed GitHub Actions
runner, use **Actions → Fetch PHOTON model asset → Run workflow**. Select the
Hugging Face revision and an absolute destination path on that runner. The
workflow is manual-only and uses a `self-hosted` runner so the large model stays
on your machine; it does not upload the model to GitHub, create a release, or
run on ordinary pushes. The runner must have Python 3 and enough free disk space.

The downloader:
- resolves the selected Hugging Face revision to an immutable commit;
- obtains the exact file's LFS SHA-256 and size from that commit's Hub metadata;
- downloads to a temporary file, checks both size and SHA-256, and atomically installs it;
- refuses to replace an existing file unless it already matches the upstream digest;
- never falls back to a different model or checkpoint.

A failed metadata lookup, missing digest, interrupted transfer, or checksum mismatch
is a hard failure. Re-run the command to retry; incomplete temporary files are removed.

## Source and terms

- Upstream implementation: https://github.com/kiyo2010/Fujitsu-Kozuchi-PHOTON-Rebuilt-Ver
- Model asset: https://huggingface.co/Kiyo1130/Inkling2-mini-unlock-PHOTON
- Asset filename: `Inkling2-mini-unlock-PHOTON.photon`

The upstream README describes this as a public sample PHOTON bundle and says
Hugging Face sign-in is not required. This is an unofficial PHOTON Rebuilt
sample, not an official Fujitsu PHOTON checkpoint. The model's own terms remain
separate from the CORTEX-LATTICE source license.

**No automatic download occurs during import, install, or ordinary CLI startup.**
Run the explicit downloader when preparing a model integration. This keeps the
project's local-first/no-background-network behavior intact.
