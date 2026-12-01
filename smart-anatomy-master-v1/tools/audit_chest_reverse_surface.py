#!/usr/bin/env python3
"""Non-destructive duplicate-coordinate and reverse skin-to-chest proximity audit.

No source vertices/faces are changed. Coordinate matches are reported as
candidates only; they are never welded. Reverse distances sample skin vertices
and triangle centroids against the union of the six pectoralis meshes.
"""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy

HERE = Path(__file__).resolve().parent
import sys
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from project_muscle_meshes import load_mesh
from audit_chest_skin_distance import nearest_surface_distances, summarize

SKIN_ID = "FJ2810"
CHEST_IDS = ("FJ1447", "FJ1447M", "FJ1464", "FJ1464M", "FJ1446", "FJ1446M")


def duplicate_coordinate_audit(vertices: np.ndarray, tolerance: float = 1e-6) -> dict:
    """Count exact and tolerance-quantized coordinate groups without welding."""
    points = np.asarray(vertices, dtype=np.float64)
    if points.ndim != 2 or points.shape[1] != 3 or not np.isfinite(points).all():
        raise ValueError("vertices must be a finite Nx3 array")
    if tolerance < 0:
        raise ValueError("tolerance must be non-negative")

    def groups(keys):
        _, inverse, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
        repeated = counts[counts > 1]
        return {
            "duplicate_group_count": int(len(repeated)),
            "points_in_duplicate_groups": int(repeated.sum()),
            "extra_duplicate_points": int((repeated - 1).sum()),
            "largest_group_size": int(repeated.max()) if len(repeated) else 1,
        }

    exact = groups(points)
    if tolerance == 0:
        near = exact.copy()
    else:
        # Rounded spatial bins are deliberately only candidate groups: points
        # on opposite sides of a bin boundary may be within tolerance.
        keys = np.floor(points / tolerance + 0.5).astype(np.int64)
        near = groups(keys)
    return {
        "vertex_count": int(len(points)),
        "exact_coordinate_matches": exact,
        "tolerance_bin_candidates": near,
        "tolerance": float(tolerance),
        "note": "Tolerance-bin groups are candidates, not an exact radius-neighbour calculation; no points were welded.",
    }


def surface_samples(mesh: vtk.vtkPolyData) -> np.ndarray:
    points = vtk_to_numpy(mesh.GetPoints().GetData()).astype(np.float64, copy=False)
    ids = vtk.vtkIdList()
    centroids = []
    for cell_index in range(mesh.GetNumberOfPolys()):
        mesh.GetCellPoints(cell_index, ids)
        coords = np.asarray([mesh.GetPoint(ids.GetId(i)) for i in range(ids.GetNumberOfIds())], dtype=np.float64)
        centroids.append(coords.mean(axis=0))
    if centroids:
        return np.vstack((points, np.asarray(centroids)))
    return points.copy()


def reverse_skin_distance(skin: vtk.vtkPolyData, chest_meshes: list[vtk.vtkPolyData], padding: float = 0.05) -> dict:
    append = vtk.vtkAppendPolyData()
    for mesh in chest_meshes:
        append.AddInputData(mesh)
    append.Update()
    target = vtk.vtkPolyData()
    target.DeepCopy(append.GetOutput())
    target.BuildCells()
    if target.GetNumberOfPolys() == 0:
        raise ValueError("Combined chest surface has no polygons")
    if padding < 0:
        raise ValueError("padding must be non-negative")
    chest_points = np.vstack([
        vtk_to_numpy(mesh.GetPoints().GetData()).astype(np.float64, copy=False)
        for mesh in chest_meshes
    ])
    bounds_min = chest_points.min(axis=0) - padding
    bounds_max = chest_points.max(axis=0) + padding
    all_samples = surface_samples(skin)
    local_mask = np.all((all_samples >= bounds_min) & (all_samples <= bounds_max), axis=1)
    samples = all_samples[local_mask]
    if not len(samples):
        raise ValueError("No skin samples fall inside the padded chest bounding box")
    distances = nearest_surface_distances(samples, target)
    result = summarize(distances)
    result.update({
        "sample_method": "skin vertices plus skin-triangle centroids clipped to the chest-union AABB with padding",
        "target": "union of six pectoralis-major surfaces",
        "local_aabb_min": bounds_min.tolist(),
        "local_aabb_max": bounds_max.tolist(),
        "aabb_padding": float(padding),
        "all_skin_samples": int(len(all_samples)),
        "selected_local_skin_samples": int(len(samples)),
        "excluded_nonlocal_skin_samples": int(len(all_samples) - len(samples)),
        "warning": "Unsigned local proximity only; AABB cropping is a diagnostic region, not an anatomical chest segmentation or signed inside/outside/intersection test.",
    })
    return result


def audit(atlas: dict, chunks_dir: Path, tolerance: float = 1e-6, padding: float = 0.05) -> dict:
    by_id = {str(p.get("id")): p for p in atlas.get("parts", [])}
    missing = [mid for mid in (SKIN_ID, *CHEST_IDS) if mid not in by_id]
    if missing:
        raise ValueError("Missing required meshes: " + ", ".join(missing))
    selected = [by_id[mid] for mid in (SKIN_ID, *CHEST_IDS)]
    chunk_bytes = {}
    for ci in sorted({int(p["chunk"]) for p in selected}):
        info = atlas["chunks"][ci]
        filename = Path(info["url"]).name
        data = (chunks_dir / filename).read_bytes()
        if len(data) != int(info["bytes"]):
            raise ValueError(f"{filename}: chunk byte-count mismatch")
        chunk_bytes[ci] = data

    loaded = {}
    duplicate_reports = {}
    for mid in (SKIN_ID, *CHEST_IDS):
        part = by_id[mid]
        mesh = load_mesh(part, chunk_bytes[int(part["chunk"])])
        loaded[mid] = mesh
        raw_points = vtk_to_numpy(mesh.GetPoints().GetData()).astype(np.float64, copy=False)
        if mid != SKIN_ID:
            duplicate_reports[mid] = duplicate_coordinate_audit(raw_points, tolerance)

    reverse = reverse_skin_distance(loaded[SKIN_ID], [loaded[mid] for mid in CHEST_IDS], padding)
    return {
        "schema_version": "1.0.0",
        "scope": "non-destructive coordinate-duplicate candidates and reverse skin-to-six-chest proximity",
        "skin_mesh_id": SKIN_ID,
        "chest_mesh_ids": list(CHEST_IDS),
        "duplicate_coordinate_audit": duplicate_reports,
        "reverse_skin_to_chest_distance": reverse,
        "preservation": "all source vertices, faces, and components retained; no welding, filtering, merging, deletion, or preview integration",
        "approval_status": "candidate_only_diagnostics_not_anatomical_or_intersection_approval",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atlas", required=True, type=Path)
    parser.add_argument("--chunks", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--tolerance", type=float, default=1e-6)
    parser.add_argument("--padding", type=float, default=0.05, help="AABB padding in unscaled atlas coordinate units")
    args = parser.parse_args()
    result = audit(json.loads(args.atlas.read_text(encoding="utf-8")), args.chunks, args.tolerance, args.padding)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    args.out.write_text(rendered, encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
