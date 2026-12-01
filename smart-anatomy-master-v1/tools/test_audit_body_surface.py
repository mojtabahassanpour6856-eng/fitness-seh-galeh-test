import tempfile
import unittest
from pathlib import Path
import numpy as np
from audit_body_surface import audit


class BodySurfaceAuditTests(unittest.TestCase):
    def make_atlas(self, bad_index=False):
        blob=bytearray()
        vertices=np.array([[0,0,0],[1,0,0],[0,1,0]],dtype="<f4")
        pos=len(blob); blob.extend(vertices.tobytes())
        indices=np.array([0,1,99 if bad_index else 2],dtype="<u4")
        off=len(blob); blob.extend(indices.tobytes())
        part={"id":"SKIN_A","system":"integumentary","name":"surface patch",
              "chunk":0,"vertexCount":3,"indexCount":3,"positions":pos,"indices":off,
              "bounds":[[0,0,0],[1,1,0]]}
        return {"version":"synthetic","chunks":[{"url":"body-0.bin","bytes":len(blob)}],
                "parts":[part]},bytes(blob)

    def test_valid_surface_mesh_passes_and_reports_geometry(self):
        atlas,blob=self.make_atlas()
        with tempfile.TemporaryDirectory() as td:
            Path(td,"body-0.bin").write_bytes(blob)
            result=audit(atlas,Path(td))
        self.assertTrue(result["passed"])
        self.assertEqual(result["checked_meshes"],1)
        self.assertEqual(result["total_triangles"],1)
        self.assertAlmostEqual(result["meshes"][0]["surface_area"],0.5)

    def test_out_of_range_triangle_index_fails(self):
        atlas,blob=self.make_atlas(bad_index=True)
        with tempfile.TemporaryDirectory() as td:
            Path(td,"body-0.bin").write_bytes(blob)
            result=audit(atlas,Path(td))
        self.assertFalse(result["passed"])
        self.assertTrue(any("outside local vertex range" in e for e in result["errors"]))

    def test_missing_surface_mesh_fails(self):
        with self.assertRaises(ValueError):
            audit({"parts":[],"chunks":[]},Path("."))


if __name__=="__main__": unittest.main()
