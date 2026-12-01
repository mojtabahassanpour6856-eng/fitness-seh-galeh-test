import unittest

from audit_muscle_manifest import build_report, region_hint, side_candidate


class MuscleInventoryTests(unittest.TestCase):
    def test_side_is_only_a_candidate(self):
        self.assertEqual(side_candidate("Left pectoralis major"), "left")
        self.assertEqual(side_candidate("Right pectoralis major"), "right")
        self.assertEqual(side_candidate("Pectoralis major"), "unresolved")
        # A lone L/R is too ambiguous to establish anatomical laterality.
        self.assertEqual(side_candidate("L pectoralis major"), "unresolved")
        self.assertEqual(side_candidate("R pectoralis major"), "unresolved")
        self.assertEqual(side_candidate("Deltoid lateral"), "unresolved")

    def test_region_hint_is_search_only(self):
        self.assertEqual(region_hint("Deltoid anterior"), "deltoid_shoulder")
        self.assertEqual(region_hint("Unknown muscle"), "unclassified")

    def test_pairs_are_never_auto_approved(self):
        atlas = {"version": "test", "parts": [
            {"id": "m1", "conceptId": "c1", "name": "Left pectoralis major",
             "system": "muscular", "chunk": 0, "vertexCount": 3, "indexCount": 3,
             "bounds": [[0, 0, 0], [1, 1, 1]]},
            {"id": "m2", "conceptId": "c2", "name": "Right pectoralis major",
             "system": "muscular", "chunk": 0, "vertexCount": 3, "indexCount": 3,
             "bounds": [[0, 0, 0], [1, 1, 1]]},
        ]}
        report = build_report(atlas, "male")
        self.assertEqual(report["candidate_pair_count"], 1)
        self.assertTrue(all(x["review_status"] == "candidate_only" for x in report["entries"]))
        self.assertEqual(report["candidate_pairs"][0]["status"],
                         "needs_source_id_and_geometry_review")


if __name__ == "__main__":
    unittest.main()
