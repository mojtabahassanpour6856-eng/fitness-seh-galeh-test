import unittest
import numpy as np
from audit_chest_surface_orientation import audit_triangles

class SurfaceOrientationTests(unittest.TestCase):
    def setUp(self):
        self.v=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1]],dtype=float)
        self.closed=np.array([[0,2,1],[0,1,3],[0,3,2],[1,2,3]],dtype=int)
    def test_closed_tetrahedron_has_no_boundary_or_winding_conflicts(self):
        r=audit_triangles(self.v,self.closed)
        self.assertTrue(r["closed_by_edge_incidence"])
        self.assertTrue(r["consistent_local_winding"])
        self.assertEqual(r["boundary_edge_count"],0)
        self.assertEqual(r["shared_edge_winding_conflict_count"],0)
        self.assertIsNotNone(r["signed_volume"])
    def test_flipped_face_is_reported_as_winding_conflict(self):
        f=self.closed.copy(); f[0]=f[0][::-1]
        r=audit_triangles(self.v,f)
        self.assertGreater(r["shared_edge_winding_conflict_count"],0)
        self.assertIsNone(r["signed_volume"])
    def test_open_triangle_reports_boundary_edges(self):
        r=audit_triangles(self.v,np.array([[0,1,2]]))
        self.assertEqual(r["boundary_edge_count"],3)
        self.assertFalse(r["closed_by_edge_incidence"])
        self.assertIsNone(r["signed_volume"])
    def test_degenerate_triangle_has_no_valid_normal(self):
        r=audit_triangles(self.v,np.array([[0,1,1]]))
        self.assertEqual(r["degenerate_triangle_count"],1)
        self.assertEqual(r["valid_face_normal_count"],0)
    def test_rejects_out_of_range_indices(self):
        with self.assertRaises(ValueError): audit_triangles(self.v,np.array([[0,1,9]]))

if __name__=="__main__": unittest.main()
