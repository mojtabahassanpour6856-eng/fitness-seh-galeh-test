"""Unit tests for validate_muscle_atlas.py using tiny synthetic meshes."""
import tempfile
import unittest
from pathlib import Path

import numpy as np

import validate_muscle_atlas as validator


class AtlasPreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.vertices = np.asarray([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype="<f4")
        self.indices = np.asarray([0, 1, 2], dtype="<u4")
        self.blob = self.vertices.tobytes() + self.indices.tobytes()
        (self.root / "chunk.bin").write_bytes(self.blob)
        self.atlas = {
            "version": "synthetic-fixture",
            "chunks": [{"url": "chunk.bin", "bytes": len(self.blob)}],
            "parts": [
                {
                    "id": "MUSCLE-1",
                    "name": "Fixture muscle",
                    "system": "donor-muscle",
                    "chunk": 0,
                    "positions": 0,
                    "indices": 36,
                    "vertexCount": 3,
                    "indexCount": 3,
                    "bounds": [[0, 0, 0], [1, 1, 0]],
                },
                {"id": "BODY", "name": "Frame", "system": "integumentary"},
            ],
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_valid_mesh_passes(self):
        report = validator.validate(self.atlas, self.root, "female")
        self.assertTrue(report["passed"], report["errors"])
        self.assertEqual(report["checkedMeshes"], 1)
        self.assertEqual(report["totalTriangles"], 1)

    def test_out_of_range_index_fails(self):
        bad = np.asarray([0, 1, 3], dtype="<u4")
        blob = self.vertices.tobytes() + bad.tobytes()
        (self.root / "chunk.bin").write_bytes(blob)
        self.atlas["chunks"][0]["bytes"] = len(blob)
        report = validator.validate(self.atlas, self.root, "female")
        self.assertFalse(report["passed"])
        self.assertTrue(any("exceeds local vertex range" in e for e in report["errors"]))

    def test_duplicate_triangle_indices_are_reported_as_warning(self):
        duplicate_faces = np.asarray([0, 1, 2, 2, 1, 0], dtype="<u4")
        blob = self.vertices.tobytes() + duplicate_faces.tobytes()
        (self.root / "chunk.bin").write_bytes(blob)
        self.atlas["chunks"][0]["bytes"] = len(blob)
        self.atlas["parts"][0]["indexCount"] = 6
        report = validator.validate(self.atlas, self.root, "female")
        self.assertTrue(report["passed"], report["errors"])
        self.assertTrue(any("duplicate index-triangles" in w for w in report["warnings"]))

    def test_missing_chunk_fails_closed(self):
        (self.root / "chunk.bin").unlink()
        report = validator.validate(self.atlas, self.root, "female")
        self.assertFalse(report["passed"])
        self.assertEqual(report["checkedMeshes"], 0)
        self.assertTrue(any("Chunk 0" in e for e in report["errors"]))


if __name__ == "__main__":
    unittest.main()
