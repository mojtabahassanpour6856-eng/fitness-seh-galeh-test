import unittest
import vtk
from audit_chest_component_distance import connected_component_reports


def two_component_mesh():
    points = vtk.vtkPoints()
    for point in [
        (0, 0, 1), (1, 0, 1), (0, 1, 1),
        (3, 0, 2), (4, 0, 2), (3, 1, 2),
    ]:
        points.InsertNextPoint(*point)
    cells = vtk.vtkCellArray()
    for ids in ((0, 1, 2), (3, 4, 5)):
        tri = vtk.vtkTriangle()
        for index, point_id in enumerate(ids):
            tri.GetPointIds().SetId(index, point_id)
        cells.InsertNextCell(tri)
    mesh = vtk.vtkPolyData()
    mesh.SetPoints(points)
    mesh.SetPolys(cells)
    return mesh


def skin_triangle():
    points = vtk.vtkPoints()
    for point in ((-10, -10, 0), (10, -10, 0), (0, 10, 0)):
        points.InsertNextPoint(*point)
    tri = vtk.vtkTriangle()
    for index in range(3):
        tri.GetPointIds().SetId(index, index)
    cells = vtk.vtkCellArray()
    cells.InsertNextCell(tri)
    skin = vtk.vtkPolyData()
    skin.SetPoints(points)
    skin.SetPolys(cells)
    return skin


class ChestComponentDistanceTests(unittest.TestCase):
    def test_separates_disconnected_components_and_preserves_all_vertices(self):
        reports = connected_component_reports(two_component_mesh(), skin_triangle())
        self.assertEqual(len(reports), 2)
        self.assertEqual(sum(row["vertex_count"] for row in reports), 6)
        self.assertEqual(sum(row["polygon_count"] for row in reports), 2)
        self.assertEqual([row["vertex_count"] for row in reports], [3, 3])
        self.assertAlmostEqual(reports[0]["distance_to_skin"]["median"], 1.0)
        self.assertAlmostEqual(reports[1]["distance_to_skin"]["median"], 2.0)

    def test_rejects_empty_mesh(self):
        with self.assertRaises(ValueError):
            connected_component_reports(vtk.vtkPolyData(), skin_triangle())


if __name__ == "__main__":
    unittest.main()
