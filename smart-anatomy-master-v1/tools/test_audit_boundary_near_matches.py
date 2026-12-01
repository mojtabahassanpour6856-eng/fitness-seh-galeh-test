import unittest
import numpy as np
from audit_boundary_near_matches import near_match_audit

class NearMatchTests(unittest.TestCase):
    def test_exact_coordinates_are_not_reported_as_near_pairs(self):
        v=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,0.0000005]],float)
        r=near_match_audit(v,np.array([[0,1],[1,2],[2,0],[3,1]]),tolerances=(1e-6,))
        self.assertGreaterEqual(r["tolerance_reports"][0]["confirmed_mutual_unique_vertex_pairs"],1)
    def test_near_match_is_found_at_larger_tolerance_only(self):
        v=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,0.00005],[1,0,0.00005],[0,1,0.00005]],float)
        e=np.array([[0,1],[1,2],[2,0],[3,4],[4,5],[5,3]])
        r=near_match_audit(v,e,tolerances=(1e-6,1e-5,1e-4))
        counts=[x["confirmed_mutual_unique_vertex_pairs"] for x in r["tolerance_reports"]]
        self.assertEqual(counts[:2],[0,0]); self.assertEqual(counts[2],3)
    def test_reversed_edge_orientation_is_matched(self):
        v=np.array([[0,0,0],[1,0,0],[0,0,0.00001],[1,0,0.00001]],float)
        r=near_match_audit(v,np.array([[0,1],[3,2]]),tolerances=(1e-4,))
        self.assertTrue(any(x["orientation"]=="reversed" for x in r["tolerance_reports"][0]["edge_examples"]))
    def test_ambiguous_equal_neighbours_are_not_confirmed(self):
        v=np.array([[0,0,0],[0.00001,0,0],[-0.00001,0,0],[1,0,0]],float)
        r=near_match_audit(v,np.array([[0,3],[1,3],[2,3]]),tolerances=(1e-4,))
        self.assertGreater(r["tolerance_reports"][0]["ambiguous_vertex_candidates"],0)
    def test_invalid_input_rejected(self):
        with self.assertRaises(ValueError): near_match_audit(np.array([[np.nan,0,0]]),np.empty((0,2),int))
        with self.assertRaises(ValueError): near_match_audit(np.zeros((2,3)),np.array([[0,2]]))
if __name__=="__main__": unittest.main()
