#!/usr/bin/env python3
"""Measure unsigned 3D nearest-triangle distances from six chest meshes to FJ2810 skin.

Distances are exact closest-point queries against the skin triangles (VTK cell
locator), not nearest-vertex approximations. Sign, protrusion, embedding and
anatomical correctness are deliberately not inferred.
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

SKIN_ID = "FJ2810"
CHEST_IDS = ("FJ1447", "FJ1447M", "FJ1464", "FJ1464M", "FJ1446", "FJ1446M")


def read_vertices(part: dict, chunks: dict[int, bytes]) -> np.ndarray:
    data = chunks[int(part["chunk"])]
    n = int(part["vertexCount"])
    return np.frombuffer(data, dtype="<f4", count=n * 3,
                         offset=int(part["positions"])).reshape((-1, 3)).astype(np.float64)


def nearest_surface_distances(points: np.ndarray, skin: vtk.vtkPolyData) -> np.ndarray:
    """Return unsigned Euclidean distances to the closest point on any skin triangle."""
    locator = vtk.vtkCellLocator()
    locator.SetDataSet(skin)
    locator.BuildLocator()
    cell = vtk.vtkGenericCell()
    cell_id, sub_id, dist2 = vtk.mutable(0), vtk.mutable(0), vtk.mutable(0.0)
    closest = [0.0, 0.0, 0.0]
    distances = np.empty(len(points), dtype=np.float64)
    for i, point in enumerate(points):
        locator.FindClosestPoint([float(v) for v in point], closest, cell,
                                 cell_id, sub_id, dist2)
        distances[i] = np.sqrt(max(float(dist2), 0.0))
    return distances


def summarize(distances: np.ndarray) -> dict:
    if not len(distances):
        raise ValueError("Cannot summarize an empty vertex array")
    return {
        "vertex_count": int(len(distances)),
        "minimum": float(np.min(distances)),
        "median": float(np.median(distances)),
        "p95": float(np.percentile(distances, 95)),
        "maximum": float(np.max(distances)),
        "mean": float(np.mean(distances)),
        "unit": "BodyParts3D atlas coordinate unit (unscaled)",
    }


def audit(atlas: dict, chunks_dir: Path) -> dict:
    by_id = {str(p.get("id")): p for p in atlas.get("parts", [])}
    missing = [mid for mid in (SKIN_ID, *CHEST_IDS) if mid not in by_id]
    if missing:
        raise ValueError("Missing required meshes: " + ", ".join(missing))
    selected = [by_id[mid] for mid in (SKIN_ID, *CHEST_IDS)]
    chunk_bytes: dict[int, bytes] = {}
    for ci in sorted({int(p["chunk"]) for p in selected}):
        info = atlas["chunks"][ci]
        filename = Path(info["url"]).name
        data = (chunks_dir / filename).read_bytes()
        if len(data) != int(info["bytes"]):
            raise ValueError(f"{filename}: chunk byte-count mismatch")
        chunk_bytes[ci] = data

    skin_part = by_id[SKIN_ID]
    skin = load_mesh(skin_part, chunk_bytes[int(skin_part["chunk"])])
    if skin.GetNumberOfCells() == 0:
        raise ValueError("Skin surface has no triangles")
    reports = {}
    for mesh_id in CHEST_IDS:
        part = by_id[mesh_id]
        vertices = read_vertices(part, chunk_bytes)
        distances = nearest_surface_distances(vertices, skin)
        reports[mesh_id] = summarize(distances)

    return {
        "schema_version": "1.0.0",
        "scope": "unsigned 3D nearest-triangle distance from all six pectoralis mesh vertices to FJ2810 skin surface",
        "source_atlas_version": atlas.get("version", "unknown"),
        "skin_mesh_id": SKIN_ID,
        "skin_triangle_count": int(skin.GetNumberOfCells()),
        "meshes": reports,
        "interpretation": {
            "distance_method": "VTK cell locator closest point on triangle surface; not nearest skin vertex",
            "sign": "unsigned only",
            "protrusion_or_embedding": "not determined",
            "normal_orientation": "not required for unsigned distance and not certified here",
            "units": "unscaled atlas coordinate units",
        },
        "approval_status": "all_six_candidate_only_no_coloring_no_merging_no_exercise_linking",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atlas", required=True, type=Path)
    parser.add_argument("--chunks", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    result = audit(json.loads(args.atlas.read_text(encoding="utf-8")), args.chunks)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    args.out.write_text(rendered, encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
