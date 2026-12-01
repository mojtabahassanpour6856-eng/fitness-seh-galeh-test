import unittest
import numpy as np
import vtk
from audit_chest_reverse_surface import duplicate_coordinate_audit, reverse_skin_distance


def triangle(points):
    vtk_points = vtk.vtkPoints()
    for point in points:
        vtk_points.InsertNextPoint(*point)
    cell = vtk.vtkTriangle()
    for i in range(3):
        cell.GetPointIds().SetId(i, i)
    cells = vtk.vtkCellArray()
    cells.InsertNextCell(cell)
    mesh = vtk.vtkPolyData()
    mesh.SetPoints(vtk_points)
    mesh.SetPolys(cells)
    return mesh


class ChestReverseSurfaceTests(unittest.TestCase):
    def test_exact_duplicates_are_reported_without_mutation(self):
        points = np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,0]], dtype=float)
        report = duplicate_coordinate_audit(points)
        self.assertEqual(report["exact_coordinate_matches"]["duplicate_group_count"], 1)
        self.assertEqual(report["exact_coordinate_matches"]["extra_duplicate_points"], 1)
        self.assertEqual(len(points), 4)

    def test_tolerance_bins_are_only_candidates(self):
        points = np.array([[0,0,0],[0.0000002,0,0],[1,0,0]], dtype=float)
        report = duplicate_coordinate_audit(points, 1e-6)
        self.assertEqual(report["tolerance_bin_candidates"]["duplicate_group_count"], 1)

    def test_rejects_non_finite_coordinates(self):
        with self.assertRaises(ValueError):
            duplicate_coordinate_audit(np.array([[float("nan"),0,0]]))

    def test_reverse_distance_samples_skin_against_chest_union(self):
        skin = triangle([(-2,-2,1),(2,-2,1),(0,2,1)])
        chest = triangle([(-2,-2,0),(2,-2,0),(0,2,0)])
        report = reverse_skin_distance(skin, [chest], padding=1.1)
        self.assertEqual(report["sample_method"], "all skin vertices plus one centroid per skin polygon")
        self.assertAlmostEqual(report["median"], 1.0)
        self.assertGreater(report["vertex_count"], 3)
        self.assertEqual(report["all_skin_samples"], 4)
        self.assertEqual(report["selected_local_skin_samples"], 4)
        self.assertEqual(report["excluded_nonlocal_skin_samples"], 0)


if __name__ == "__main__":
    unittest.main()
