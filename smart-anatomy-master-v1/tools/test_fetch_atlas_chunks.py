"""Unit tests for selective atlas chunk acquisition; no network access."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import fetch_atlas_chunks as downloader


class AtlasDownloadPlanTests(unittest.TestCase):
    def setUp(self):
        self.atlas = {
            "parts": [
                {"id": "A", "system": "donor-muscle", "chunk": 2},
                {"id": "B", "system": "donor-muscle", "chunk": 4},
                {"id": "SKIN", "system": "integumentary", "chunk": 0},
            ],
            "chunks": [
                {"url": "/models/female-0.bin", "bytes": 100},
                {"url": "/models/female-1.bin", "bytes": 100},
                {"url": "/models/female-2.bin", "bytes": 200},
                {"url": "/models/female-3.bin", "bytes": 100},
                {"url": "/models/female-4.bin", "bytes": 300},
            ],
        }

    def test_selects_only_chunks_referenced_by_muscle_meshes(self):
        plan = downloader.required_chunks(self.atlas, "female")
        self.assertEqual([x["filename"] for x in plan],
                         ["female-2.bin", "female-4.bin"])
        self.assertEqual(sum(x["bytes"] for x in plan), 500)

    def test_rejects_out_of_range_chunk_index(self):
        self.atlas["parts"][0]["chunk"] = 99
        with self.assertRaises(ValueError):
            downloader.required_chunks(self.atlas, "female")

    def test_rejects_unexpected_chunk_filename(self):
        self.atlas["chunks"][2]["url"] = "/models/body-2.bin"
        with self.assertRaises(ValueError):
            downloader.required_chunks(self.atlas, "female")

    def test_rejects_non_https_or_unapproved_host(self):
        with self.assertRaises(ValueError):
            downloader.fetch("http://raw.githubusercontent.com/example/file.bin")
        with self.assertRaises(ValueError):
            downloader.fetch("https://example.com/file.bin")

    def test_atomic_download_checks_exact_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "female-2.bin"
            with patch.object(downloader, "fetch", return_value=b"1234"):
                with self.assertRaises(ValueError):
                    downloader.atomic_download("https://raw.githubusercontent.com/x/y", target, 5)
            self.assertFalse(target.exists())

    def test_atomic_download_writes_complete_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "female-2.bin"
            with patch.object(downloader, "fetch", return_value=b"12345"):
                downloader.atomic_download("https://raw.githubusercontent.com/x/y", target, 5)
            self.assertEqual(target.read_bytes(), b"12345")


if __name__ == "__main__":
    unittest.main()
