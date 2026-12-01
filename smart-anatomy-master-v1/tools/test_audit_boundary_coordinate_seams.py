import unittest
import numpy as np
from audit_boundary_coordinate_seams import audit_boundary_coordinate_seams

class BoundaryCoordinateSeamTests(unittest.TestCase):
    def test_two_triangles_with_same_boundary_edge_coordinates(self):
        # Two disconnected triangles share the same geometric edge, but use separate vertex IDs.
        v=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,0],[1,0,0],[0,-1,0.]],float)
        f=np.array([[0,1,2],[4,3,5]])
        r=audit_boundary_coordinate_seams(v,f)
        self.assertEqual(r["exact_coincident_boundary_edge_group_count"],1)
        self.assertEqual(r["duplicate_groups_spanning_multiple_face_components"],2)
    def test_same_coordinates_inside_one_component_are_not_cross_component(self):
        v=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,0]],float)
        f=np.array([[0,1,2],[0,2,3]])
        r=audit_boundary_coordinate_seams(v,f)
        self.assertEqual(r["duplicate_groups_spanning_multiple_face_components"],0)
    def test_no_duplicate_coordinates(self):
        v=np.array([[0,0,0],[1,0,0],[0,1,0.]],float)
        r=audit_boundary_coordinate_seams(v,np.array([[0,1,2]]))
        self.assertEqual(r["boundary_exact_duplicate_coordinate_group_count"],0)
        self.assertEqual(r["exact_coincident_boundary_edge_group_count"],0)
    def test_rejects_bad_face_index(self):
        with self.assertRaises(ValueError):
            audit_boundary_coordinate_seams(np.zeros((3,3)),np.array([[0,1,3]]))

if __name__=="__main__": unittest.main()
