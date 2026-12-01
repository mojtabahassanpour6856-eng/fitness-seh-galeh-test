import unittest
import numpy as np
import vtk
from audit_chest_skin_distance import nearest_surface_distances, summarize


def triangle_surface():
    points = vtk.vtkPoints()
    points.InsertNextPoint(0.0, 0.0, 0.0)
    points.InsertNextPoint(1.0, 0.0, 0.0)
    points.InsertNextPoint(0.0, 1.0, 0.0)
    triangle = vtk.vtkTriangle()
    triangle.GetPointIds().SetId(0, 0)
    triangle.GetPointIds().SetId(1, 1)
    triangle.GetPointIds().SetId(2, 2)
    cells = vtk.vtkCellArray()
    cells.InsertNextCell(triangle)
    surface = vtk.vtkPolyData()
    surface.SetPoints(points)
    surface.SetPolys(cells)
    return surface


class ChestSkinDistanceTests(unittest.TestCase):
    def test_exact_closest_point_on_triangle(self):
        points = np.array([
            [0.25, 0.25, 1.0],  # directly above face
            [0.25, 0.25, 0.0],  # on face
            [2.0, 0.0, 0.0],    # closest point is edge endpoint
        ])
        distances = nearest_surface_distances(points, triangle_surface())
        np.testing.assert_allclose(distances, [1.0, 0.0, 1.0], atol=1e-8)

    def test_summary_reports_required_percentiles(self):
        result = summarize(np.array([0.0, 1.0, 2.0, 3.0]))
        self.assertEqual(result["vertex_count"], 4)
        self.assertEqual(result["minimum"], 0.0)
        self.assertEqual(result["median"], 1.5)
        self.assertAlmostEqual(result["p95"], 2.85)
        self.assertEqual(result["maximum"], 3.0)
        self.assertIn("unscaled", result["unit"])


if __name__ == "__main__":
    unittest.main()
