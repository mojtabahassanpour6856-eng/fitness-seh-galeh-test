import tempfile
import unittest
from pathlib import Path

from audit_projected_svg import inspect_svg


class ProjectedSvgAuditTests(unittest.TestCase):
    def test_valid_svg_has_in_frame_coordinates_and_source_id(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ok.svg"
            path.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<path data-source-id="m1" d="M 10 10 L 20 10 L 20 20 Z"/>'
                '</svg>', encoding="utf-8")
            report = inspect_svg(path)
            self.assertTrue(report["structuralPass"])
            self.assertEqual(report["pathCount"], 1)
            self.assertEqual(report["outOfViewBoxPointCount"], 0)

    def test_out_of_frame_points_fail_structural_check(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "outside.svg"
            path.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<path data-source-id="m1" d="M 10 10 L 120 10 L 20 20 Z"/>'
                '</svg>', encoding="utf-8")
            report = inspect_svg(path)
            self.assertFalse(report["structuralPass"])
            self.assertEqual(report["outOfViewBoxPointCount"], 1)

    def test_missing_source_id_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.svg"
            path.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<path d="M 10 10 L 20 10 L 20 20 Z"/>'
                '</svg>', encoding="utf-8")
            self.assertFalse(inspect_svg(path)["structuralPass"])


if __name__ == "__main__":
    unittest.main()
