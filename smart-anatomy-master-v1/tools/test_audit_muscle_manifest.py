import unittest

from audit_muscle_manifest import build_report, region_hint, side_candidate


class MuscleInventoryTests(unittest.TestCase):
    def test_side_tokens_support_atlas_punctuation(self):
        self.assertEqual(side_candidate("Left pectoralis major"), "left")
        self.assertEqual(side_candidate("Right pectoralis major"), "right")
        self.assertEqual(side_candidate("Pectoralis major (left)"), "left")
        self.assertEqual(side_candidate("left-AdductorBrevis"), "left")
        self.assertEqual(side_candidate("Pectoralis major"), "unresolved")
        self.assertEqual(side_candidate("L pectoralis major"), "unresolved")
        self.assertEqual(side_candidate("R pectoralis major"), "unresolved")
        self.assertEqual(side_candidate("Deltoid lateral"), "unresolved")
        self.assertEqual(side_candidate("Left and right pectoralis"), "unresolved")
        # HRA female concept IDs encode laterality explicitly even when the
        # display name contains no left/right token.
        self.assertEqual(side_candidate("Adductor brevis", "VHF:left-AdductorBrevis"), "left")
        self.assertEqual(side_candidate("Adductor brevis", "VHF:right-AdductorBrevis"), "right")
        self.assertEqual(side_candidate("Adductor brevis", "VHF:AdductorBrevis"), "unresolved")
        self.assertEqual(side_candidate("Adductor brevis", "OTHER:left-AdductorBrevis"), "unresolved")

    def test_region_hints_avoid_known_cross_region_errors(self):
        self.assertEqual(region_hint("Left inferior oblique"), "ocular")
        self.assertEqual(region_hint("Right external oblique"), "abdomen")
        self.assertEqual(region_hint("Long head of right biceps femoris"), "thigh")
        self.assertEqual(region_hint("Biceps brachii"), "arm")
        self.assertEqual(region_hint("First lumbrical of right foot"), "foot")
        self.assertEqual(region_hint("Oblique head of right adductor pollicis"), "hand")
        self.assertEqual(region_hint("Transverse head of left adductor pollicis"), "hand")
        self.assertEqual(region_hint("Long head of right biceps femoris"), "thigh")
        self.assertEqual(region_hint("Left semimembranosus"), "thigh")
        self.assertEqual(region_hint("Right semitendinosus"), "thigh")
        self.assertEqual(region_hint("Left gluteus medius"), "gluteal_hip")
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


    def test_female_biceps_femoris_name_variants_remain_unpaired(self):
        # Actual HRA naming is asymmetric across sides: the right concept adds
        # "Head". Similarity must not silently create a bilateral pair.
        atlas = {"version": "HRA-test", "parts": [
            {"id": "VHF0003", "conceptId": "VHF:left-BicepsFemorisLong",
             "name": "Biceps femoris long (left)", "system": "donor-muscle"},
            {"id": "VHF0041", "conceptId": "VHF:right-BicepsFemorisLongHead",
             "name": "Biceps femoris long head (right)", "system": "donor-muscle"},
            {"id": "VHF0004", "conceptId": "VHF:left-BicepsFemorisShort",
             "name": "Biceps femoris short (left)", "system": "donor-muscle"},
            {"id": "VHF0042", "conceptId": "VHF:right-BicepsFemorisShortHead",
             "name": "Biceps femoris short head (right)", "system": "donor-muscle"},
        ]}
        report = build_report(atlas, "female")
        self.assertEqual(report["side_candidate_counts"], {"left": 2, "right": 2})
        self.assertEqual(report["candidate_pair_count"], 0)
        self.assertTrue(all(not row["pair_candidate"] for row in report["entries"]))
        self.assertTrue(all(row["review_status"] == "candidate_only"
                            for row in report["entries"]))


    def test_female_semitendinosus_display_match_with_concept_id_spelling_variant_stays_candidate(self):
        # Actual HRA artifact: the right concept ID spells the structure
        # "Semitendonosus" while the display name matches "Semitendinosus".
        # A display-name pair is only a candidate, never an approved pair.
        atlas = {"version": "HRA-test", "parts": [
            {"id": "VHF0012", "conceptId": "VHF:left-Semitendinosus",
             "name": "Semitendinosus (left)", "system": "donor-muscle"},
            {"id": "VHF0050", "conceptId": "VHF:right-Semitendonosus",
             "name": "Semitendinosus (right)", "system": "donor-muscle"},
        ]}
        report = build_report(atlas, "female")
        self.assertEqual(report["side_candidate_counts"], {"left": 1, "right": 1})
        self.assertEqual(report["candidate_pair_count"], 1)
        self.assertEqual(report["candidate_pairs"][0]["left_mesh_ids"], ["VHF0012"])
        self.assertEqual(report["candidate_pairs"][0]["right_mesh_ids"], ["VHF0050"])
        self.assertEqual(report["candidate_pairs"][0]["status"],
                         "needs_source_id_and_geometry_review")
        self.assertTrue(all(row["review_status"] == "candidate_only"
                            for row in report["entries"]))


if __name__ == "__main__":
    unittest.main()
