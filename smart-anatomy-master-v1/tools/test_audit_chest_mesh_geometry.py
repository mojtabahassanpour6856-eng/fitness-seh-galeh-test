import json, tempfile, unittest
from pathlib import Path
import numpy as np
from audit_chest_mesh_geometry import analyze_mesh, audit

class ChestGeometryTests(unittest.TestCase):
    def test_connected_components_and_area(self):
        vertices=np.array([[0,0,0],[1,0,0],[0,1,0],[3,0,0],[4,0,0],[3,1,0]],dtype=float)
        faces=np.array([[0,1,2],[3,4,5]],dtype=np.int64)
        part={"id":"TEST","conceptId":"FMA_TEST","name":"synthetic"}
        result=analyze_mesh(part,vertices,faces)
        self.assertEqual(result["connected_components"],2)
        self.assertEqual(result["triangles"],2)
        self.assertAlmostEqual(result["surface_area"],1.0)
        self.assertEqual(len(result["component_details"]),2)
        self.assertAlmostEqual(result["component_details"][0]["surface_area"],0.5)
        self.assertEqual(result["component_details"][0]["bounds"],[[0.0,0.0,0.0],[1.0,1.0,0.0]])
        self.assertEqual(result["component_details"][1]["centroid"],[3.3333333333333335,0.3333333333333333,0.0])

    def test_audit_keeps_all_candidates_blocked(self):
        # The production audit requires six exact atlas IDs; this checks its policy
        # through a minimal manifest containing six tiny binary triangle meshes.
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); blob=bytearray(); parts=[]
            pairs=[("FJ1447","FJ1447M"),("FJ1464","FJ1464M"),("FJ1446","FJ1446M")]
            for idx,mid in enumerate([x for pair in pairs for x in pair]):
                pos=len(blob); verts=np.array([[idx*2,0,0],[idx*2+1,0,0],[idx*2,1,0]],dtype="<f4")
                blob.extend(verts.tobytes()); off=len(blob)
                blob.extend(np.array([0,1,2],dtype="<u4").tobytes())
                parts.append({"id":mid,"conceptId":"C"+mid,"name":mid,"chunk":0,
                    "vertexCount":3,"indexCount":3,"positions":pos,"indices":off,
                    "bounds":[[idx*2,0,0],[idx*2+1,1,0]]})
            (root/"chunk.bin").write_bytes(blob)
            atlas={"version":"test","chunks":[{"url":"chunk.bin","bytes":len(blob)}],
                   "parts":[{"id":"BODY","system":"integumentary","bounds":[[-1,-1,-1],[20,10,1]]}]+parts}
            result=audit(atlas,root)
            self.assertEqual(result["approval_status"],"all_candidate_only_no_coloring_or_exercise_linking")
            self.assertEqual(len(result["meshes"]),6)

if __name__=="__main__": unittest.main()
