import unittest
import numpy as np
from audit_boundary_topology import boundary_graph_audit

class BoundaryGraphTests(unittest.TestCase):
    def test_single_triangle_is_one_closed_boundary_loop(self):
        r=boundary_graph_audit(np.array([[0,0,0],[1,0,0],[0,1,0.]]),np.array([[0,1,2]]))
        self.assertEqual(r["boundary_edge_count"],3)
        self.assertEqual(r["closed_loop_component_count"],1)
        self.assertEqual(r["open_chain_component_count"],0)
    def test_two_triangles_sharing_one_edge_form_boundary_loop(self):
        v=np.array([[0,0,0],[1,0,0],[0,1,0],[0,-1,0.]])
        f=np.array([[0,1,2],[1,0,3]])
        r=boundary_graph_audit(v,f)
        self.assertEqual(r["boundary_edge_count"],4)
        self.assertEqual(r["closed_loop_component_count"],1)
    def test_branching_boundary_graph_is_flagged(self):
        v=np.array([[0,0,0],[1,0,0],[0,1,0],[-1,0,0],[0,-1,0.]])
        f=np.array([[0,1,2],[0,3,4]])
        r=boundary_graph_audit(v,f)
        self.assertEqual(r["branched_component_count"],1)
    def test_rejects_out_of_range_indices(self):
        with self.assertRaises(ValueError):
            boundary_graph_audit(np.zeros((3,3)),np.array([[0,1,3]]))

if __name__=="__main__": unittest.main()
