"""Synthetic tests for validate_muscle_atlas.py; no external atlas download needed."""
from __future__ import annotations

import json
import struct
import tempfile
import unittest
from pathlib import Path

from validate_muscle_atlas import validate_atlas


class ValidateAtlasTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.chunks = self.root / "chunks"
        self.chunks.mkdir()
        self.atlas_path = self.root / "atlas.json"
        self.vertices = (0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0, 0.0)
        self.indices = (0, 1, 2)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_fixture(self, indices: tuple[int, ...] | None = None, include_chunk: bool = True) -> None:
        selected_indices = indices if indices is not None else self.indices
        payload = struct.pack("<9f", *self.vertices) + struct.pack(
            "<" + "I" * len(selected_indices), *selected_indices
        )
        atlas = {
            "version": "synthetic-test",
            "chunks": [{"url": "/models/body-0.bin", "bytes": len(payload)}],
            "parts": [{
                "id": "TEST-MUSCLE",
                "name": "Test muscle",
                "system": "donor-muscle",
                "chunk": 0,
                "positions": 0,
                "indices": 36,
                "vertexCount": 3,
                "indexCount": len(selected_indices),
            }],
        }
        self.atlas_path.write_text(json.dumps(atlas), encoding="utf-8")
        if include_chunk:
            (self.chunks / "body-0.bin").write_bytes(payload)

    def test_valid_mesh_passes(self) -> None:
        self.write_fixture()
        report = validate_atlas(self.atlas_path, self.chunks, "female")
        self.assertTrue(report["ok"], report["errors"])
        self.assertEqual(report["validatedMeshes"], 1)
        self.assertEqual(report["meshFindings"][0]["triangles"], 1)

    def test_out_of_range_index_fails(self) -> None:
        self.write_fixture((0, 1, 3))
        report = validate_atlas(self.atlas_path, self.chunks, "female")
        self.assertFalse(report["ok"])
        self.assertTrue(any("exceeds vertex range" in item for item in report["errors"]))

    def test_missing_binary_fails(self) -> None:
        self.write_fixture(include_chunk=False)
        report = validate_atlas(self.atlas_path, self.chunks, "female")
        self.assertFalse(report["ok"])
        self.assertTrue(any("Missing binary chunk" in item for item in report["errors"]))

    def test_duplicate_faces_are_reported_as_warning(self) -> None:
        self.write_fixture((0, 1, 2, 2, 1, 0))
        report = validate_atlas(self.atlas_path, self.chunks, "female")
        self.assertTrue(report["ok"], report["errors"])
        self.assertTrue(any("duplicate triangle" in item for item in report["warnings"]))


    def test_explicit_concept_ids_validate_only_requested_meshes(self) -> None:
        atlas = {
            "version": "synthetic-test",
            "chunks": [{"url": "/models/body-0.bin", "bytes": 48}],
            "parts": [
                {"id": "TRAP-R", "conceptId": "FMA33586", "system": "muscular", "chunk": 0, "positions": 0, "indices": 36, "vertexCount": 3, "indexCount": 3},
                {"id": "TRAP-L", "conceptId": "FMA33587", "system": "muscular", "chunk": 0, "positions": 0, "indices": 36, "vertexCount": 3, "indexCount": 3},
                {"id": "OTHER", "conceptId": "FMA00000", "system": "muscular", "chunk": 0, "positions": 0, "indices": 36, "vertexCount": 3, "indexCount": 3},
            ],
        }
        payload = struct.pack("<9f", *self.vertices) + struct.pack("<3I", *self.indices)
        atlas["chunks"][0]["bytes"] = len(payload)
        self.atlas_path.write_text(json.dumps(atlas), encoding="utf-8")
        (self.chunks / "body-0.bin").write_bytes(payload)
        report = validate_atlas(self.atlas_path, self.chunks, "male", {"FMA33586", "FMA33587"})
        self.assertTrue(report["ok"], report["errors"])
        self.assertEqual(report["selectedMeshes"], 2)
        self.assertEqual(report["validatedMeshes"], 2)

    def test_unknown_concept_id_is_rejected(self) -> None:
        self.write_fixture()
        report = validate_atlas(self.atlas_path, self.chunks, "female", {"FMA99999"})
        self.assertFalse(report["ok"])
        self.assertTrue(any("absent from manifest" in item for item in report["errors"]))

    def test_wrong_kind_does_not_silently_validate(self) -> None:
        self.write_fixture()
        report = validate_atlas(self.atlas_path, self.chunks, "male")
        self.assertFalse(report["ok"])
        self.assertTrue(any("No meshes selected" in item for item in report["errors"]))


if __name__ == "__main__":
    unittest.main()
