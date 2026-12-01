import unittest
import numpy as np
from audit_boundary_near_matches import near_match_audit


class NearMatchTests(unittest.TestCase):
    def test_exact_duplicate_coordinates_are_not_near_match_pairs(self):
        vertices = np.array([
            [0, 0, 0], [1, 0, 0], [0, 1, 0],
            [0, 0, 0], [1, 0, 0], [0, 1, 0],
        ], dtype=float)
        edges = np.array([[0, 1], [1, 2], [2, 0], [3, 4], [4, 5], [5, 3]])
        report = near_match_audit(vertices, edges, tolerances=(1e-6,))
        self.assertEqual(
            report["tolerance_reports"][0]["confirmed_mutual_unique_vertex_pairs"], 0
        )

    def test_nonzero_near_pairs_are_detected_only_at_larger_tolerance(self):
        vertices = np.array([
            [0, 0, 0], [1, 0, 0], [0, 1, 0],
            [0, 0, 0.00005], [1, 0, 0.00005], [0, 1, 0.00005],
        ], dtype=float)
        edges = np.array([[0, 1], [1, 2], [2, 0], [3, 4], [4, 5], [5, 3]])
        report = near_match_audit(vertices, edges, tolerances=(1e-6, 1e-5, 1e-4))
        counts = [item["confirmed_mutual_unique_vertex_pairs"]
                  for item in report["tolerance_reports"]]
        self.assertEqual(counts, [0, 0, 3])

    def test_reversed_edge_orientation_is_matched(self):
        vertices = np.array([
            [0, 0, 0], [1, 0, 0],
            [0, 0, 0.00001], [1, 0, 0.00001],
        ], dtype=float)
        report = near_match_audit(
            vertices, np.array([[0, 1], [3, 2]]), tolerances=(1e-4,)
        )
        self.assertTrue(any(
            item["orientation"] == "reversed"
            for item in report["tolerance_reports"][0]["edge_examples"]
        ))

    def test_ambiguous_equal_neighbours_are_not_confirmed(self):
        vertices = np.array([
            [0, 0, 0], [0.00001, 0, 0], [-0.00001, 0, 0], [1, 0, 0]
        ], dtype=float)
        report = near_match_audit(
            vertices, np.array([[0, 3], [1, 3], [2, 3]]), tolerances=(1e-4,)
        )
        self.assertGreater(
            report["tolerance_reports"][0]["ambiguous_vertex_candidates"], 0
        )


    def test_component_ids_distinguish_close_disconnected_surfaces(self):
        from audit_boundary_near_matches import point_component_ids
        vertices = np.array([
            [0, 0, 0], [1, 0, 0], [0, 1, 0],
            [0, 0, 0.00005], [1, 0, 0.00005], [0, 1, 0.00005],
        ], dtype=float)
        faces = np.array([[0, 1, 2], [3, 4, 5]], dtype=int)
        labels = point_component_ids(len(vertices), faces)
        self.assertEqual(len(set(labels.tolist())), 2)
        edges = np.array([[0, 1], [1, 2], [2, 0], [3, 4], [4, 5], [5, 3]])
        row = near_match_audit(vertices, edges, component_ids=labels, tolerances=(1e-4,))["tolerance_reports"][0]
        self.assertEqual(row["cross_component_pairs"], 3)
        self.assertEqual(row["same_component_pairs"], 0)
        self.assertEqual(row["unknown_component_pairs"], 0)

    def test_ambiguous_candidates_report_component_relations(self):
        from audit_boundary_near_matches import point_component_ids
        vertices = np.array([
            [0, 0, 0], [0.00001, 0, 0], [-0.00001, 0, 0],
            [1, 0, 0], [0, 1, 0],
            [1, 0, 0.1], [0, 1, 0.1],
            [1, 0, 0.2], [0, 1, 0.2],
        ], dtype=float)
        # Each close vertex belongs to its own disconnected triangle.
        faces = np.array([[0, 3, 4], [1, 5, 6], [2, 7, 8]], dtype=int)
        labels = point_component_ids(len(vertices), faces)
        # Keep the connectivity assertion separate from this report-format test;
        # supply explicit distinct labels to isolate candidate relation counting.
        self.assertEqual(len(set(labels.tolist())), 3)
        labels = np.arange(len(vertices), dtype=int)
        edges = np.array([[0, 3], [3, 4], [4, 0], [1, 5], [5, 6], [6, 1], [2, 7], [7, 8], [8, 2]])
        row = near_match_audit(vertices, edges, component_ids=labels, tolerances=(1e-4,))["tolerance_reports"][0]
        self.assertGreater(row["ambiguous_candidate_pair_count"], 0)
        self.assertGreater(row["ambiguous_cross_component_candidates"], 0)
        self.assertTrue(all("candidate_relations" in item for item in row["ambiguous_examples"]))

    def test_component_ids_retain_unreferenced_vertices_as_singletons(self):
        from audit_boundary_near_matches import point_component_ids
        labels = point_component_ids(5, np.array([[0, 1, 2]], dtype=int))
        self.assertEqual(len(set(labels.tolist())), 3)
        self.assertEqual(labels[0], labels[1])
        self.assertEqual(labels[1], labels[2])
        self.assertNotEqual(labels[3], labels[4])
        self.assertNotEqual(labels[0], labels[3])

    def test_invalid_input_is_rejected(self):
        with self.assertRaises(ValueError):
            near_match_audit(np.array([[np.nan, 0, 0]]), np.empty((0, 2), int))
        with self.assertRaises(ValueError):
            near_match_audit(np.zeros((2, 3)), np.array([[0, 2]]))


if __name__ == "__main__":
    unittest.main()
