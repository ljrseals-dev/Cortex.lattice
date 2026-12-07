from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.download_photon_asset import (
    DownloadError,
    find_asset_metadata,
    sha256_file,
)


class PhotonAssetMetadataTests(unittest.TestCase):
    def test_reads_sha256_and_size_from_exact_file_entry(self) -> None:
        digest = "a" * 64
        payload = [{"path": "model.photon", "size": 123, "lfs": {"oid": f"sha256:{digest}"}}]
        with patch("scripts.download_photon_asset._read_json", return_value=payload):
            self.assertEqual(
                find_asset_metadata("owner/model", "b" * 40, "model.photon"),
                (digest, 123),
            )

    def test_rejects_missing_lfs_digest(self) -> None:
        payload = [{"path": "model.photon", "size": 123}]
        with (
            patch("scripts.download_photon_asset._read_json", return_value=payload),
            self.assertRaises(DownloadError),
        ):
            find_asset_metadata("owner/model", "b" * 40, "model.photon")

    def test_requires_exactly_one_matching_filename(self) -> None:
        payload = [{"path": "other.photon", "size": 123, "lfs": {"oid": "a" * 64}}]
        with (
            patch("scripts.download_photon_asset._read_json", return_value=payload),
            self.assertRaises(DownloadError),
        ):
            find_asset_metadata("owner/model", "b" * 40, "model.photon")

    def test_hashes_file_contents(self) -> None:
        content = b"original photon bytes"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.photon"
            path.write_bytes(content)
            self.assertEqual(sha256_file(path), hashlib.sha256(content).hexdigest())


if __name__ == "__main__":
    unittest.main()
