import unittest
import numpy as np
from audit_chest_duplicate_topology import classify

class DuplicateTopologyTests(unittest.TestCase):
    def test_same_component_duplicate_vertices(self):
        points=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,0],[0,-1,0]],float)
        faces=np.array([[0,1,2],[3,0,4]])
        r=classify(points,faces)
        self.assertEqual(r["exact_duplicate_coordinate_group_count"],1)
        self.assertEqual(r["groups_with_all_vertices_in_same_connected_component"],1)
        self.assertEqual(r["groups_spanning_multiple_connected_components"],0)
        self.assertEqual(r["duplicate_groups_detail"][0]["classification"],"same_connected_component")
        self.assertEqual(len(r["duplicate_groups_detail"][0]["vertex_ids"]),2)
    def test_coincident_vertices_in_disconnected_shells(self):
        points=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,0],[-1,0,0],[0,-1,0]],float)
        faces=np.array([[0,1,2],[3,4,5]])
        r=classify(points,faces)
        self.assertEqual(r["groups_spanning_multiple_connected_components"],1)
        self.assertEqual(r["duplicate_groups_detail"][0]["classification"],"multiple_connected_components")
        self.assertEqual(len(r["duplicate_groups_detail"][0]["component_representatives"]),2)
    def test_duplicate_geometric_triangles(self):
        points=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,0],[1,0,0],[0,1,0]],float)
        r=classify(points,np.array([[0,1,2],[3,4,5]]))
        self.assertEqual(r["duplicate_geometric_triangle_group_count"],1)
    def test_invalid_indices_rejected(self):
        with self.assertRaises(ValueError): classify(np.zeros((3,3)),np.array([[0,1,4]]))

if __name__=="__main__": unittest.main()
