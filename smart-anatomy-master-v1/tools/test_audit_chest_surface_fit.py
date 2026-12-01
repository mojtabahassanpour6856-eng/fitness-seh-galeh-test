import unittest
import numpy as np
from audit_chest_surface_fit import mask_metrics


class ChestSurfaceFitTests(unittest.TestCase):
    def test_containment_counts(self):
        body = np.array([[1, 1, 0], [1, 0, 0]], dtype=bool)
        muscle = np.array([[1, 0, 1], [1, 0, 0]], dtype=bool)
        result = mask_metrics(body, muscle)
        self.assertEqual(result["muscle_pixels"], 3)
        self.assertEqual(result["inside_body_pixels"], 2)
        self.assertEqual(result["outside_body_pixels"], 1)
        self.assertAlmostEqual(result["outside_fraction"], 1 / 3)

    def test_empty_projection_has_null_fractions(self):
        result = mask_metrics(np.zeros((2, 2)), np.zeros((2, 2)))
        self.assertIsNone(result["outside_fraction"])
        self.assertIsNone(result["inside_fraction"])


if __name__ == "__main__":
    unittest.main()
