"""Offline unit tests for selective atlas chunk downloads."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fetch_atlas_chunks import download_chunk, required_chunks


class FakeResponse:
    def __init__(self, payload: bytes):
        self.payload = payload
        self.reads = 0

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, size: int = -1) -> bytes:
        if self.reads:
            return b""
        self.reads += 1
        return self.payload


class FetchAtlasChunksTests(unittest.TestCase):
    def test_only_referenced_muscle_chunks_are_selected(self) -> None:
        atlas = {
            "parts": [
                {"system": "donor-muscle", "chunk": 13},
                {"system": "donor-muscle", "chunk": 14},
                {"system": "integumentary", "chunk": 0},
            ],
            "chunks": [
                {"url": "/models/skin.bin", "bytes": 10},
                *[{"url": f"/models/unused-{i}.bin", "bytes": 10} for i in range(1, 13)],
                {"url": "/models/female-13.bin", "bytes": 13},
                {"url": "/models/female-14.bin", "bytes": 14},
            ],
        }
        selected = required_chunks(atlas, "female")
        self.assertEqual([x["filename"] for x in selected], ["female-13.bin", "female-14.bin"])


    def test_explicit_concept_ids_select_only_requested_meshes(self) -> None:
        atlas = {"parts": [{"conceptId": "FMA33586", "chunk": 1}, {"conceptId": "FMA33587", "chunk": 2}, {"conceptId": "FMA33584", "chunk": 3}], "chunks": [{"url": f"/models/chunk-{i}.bin", "bytes": i + 1} for i in range(4)]}
        selected = required_chunks(atlas, "male", {"FMA33586", "FMA33587"})
        self.assertEqual([x["filename"] for x in selected], ["chunk-1.bin", "chunk-2.bin"])

    def test_unknown_concept_id_fails_closed(self) -> None:
        atlas = {"parts": [{"conceptId": "FMA33586", "chunk": 0}], "chunks": [{"url": "/models/chunk-0.bin", "bytes": 1}]}
        with self.assertRaisesRegex(ValueError, "absent from manifest"):
            required_chunks(atlas, "male", {"FMA99999"})

    def test_download_writes_only_exact_size_payload(self) -> None:
        payload = b"mesh-binary"
        with tempfile.TemporaryDirectory() as td:
            with patch("fetch_atlas_chunks.urlopen", return_value=FakeResponse(payload)):
                target = download_chunk(
                    "https://raw.githubusercontent.com/example/repo/main/models/",
                    "body-0.bin", len(payload), Path(td)
                )
            self.assertEqual(target.read_bytes(), payload)

    def test_size_mismatch_is_rejected_without_partial_file(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            with patch("fetch_atlas_chunks.urlopen", return_value=FakeResponse(b"short")):
                with self.assertRaises(ValueError):
                    download_chunk(
                        "https://raw.githubusercontent.com/example/repo/main/models/",
                        "body-0.bin", 99, Path(td)
                    )
            self.assertEqual(list(Path(td).iterdir()), [])

    def test_non_github_host_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):
                download_chunk("https://example.com/models/", "body-0.bin", 4, Path(td))


if __name__ == "__main__":
    unittest.main()
