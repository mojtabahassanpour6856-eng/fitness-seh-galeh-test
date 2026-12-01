#!/usr/bin/env python3
"""Per-connected-component unsigned distances from chest mesh components to skin.

This is a diagnostic only: it preserves every component and makes no claims
about anatomical validity, signed embedding, contact, or attachment.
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
from audit_chest_skin_distance import read_vertices, nearest_surface_distances, summarize
from project_muscle_meshes import load_mesh

SKIN_ID = "FJ2810"
CHEST_IDS = ("FJ1447", "FJ1447M", "FJ1464", "FJ1464M", "FJ1446", "FJ1446M")


def connected_component_reports(mesh: vtk.vtkPolyData, skin: vtk.vtkPolyData) -> list[dict]:
    """Return one distance summary per topologically connected polygon component."""
    if mesh.GetNumberOfPoints() == 0 or mesh.GetNumberOfPolys() == 0:
        raise ValueError("Input muscle mesh must contain points and polygon cells")
    connectivity = vtk.vtkPolyDataConnectivityFilter()
    connectivity.SetInputData(mesh)
    connectivity.SetExtractionModeToAllRegions()
    connectivity.ColorRegionsOn()
    connectivity.Update()
    colored = connectivity.GetOutput()
    point_region_array = colored.GetPointData().GetArray("RegionId")
    cell_region_array = colored.GetCellData().GetArray("RegionId")
    if point_region_array is None or cell_region_array is None:
        raise RuntimeError("VTK connectivity filter did not produce point and cell RegionId arrays")
    point_regions = vtk_to_numpy(point_region_array).astype(int)
    cell_regions = vtk_to_numpy(cell_region_array).astype(int)
    all_points = vtk_to_numpy(colored.GetPoints().GetData()).astype(np.float64, copy=False)
    reports = []
    for region_id in range(connectivity.GetNumberOfExtractedRegions()):
        point_mask = point_regions == region_id
        component_points = all_points[point_mask]
        if len(component_points) == 0:
            continue
        distances = nearest_surface_distances(component_points, skin)
        reports.append({
            "component_index": region_id,
            "vertex_count": int(len(component_points)),
            "polygon_count": int(np.count_nonzero(cell_regions == region_id)),
            "distance_to_skin": summarize(distances),
        })
    reports.sort(key=lambda item: (-item["vertex_count"], item["component_index"]))
    if sum(item["vertex_count"] for item in reports) != mesh.GetNumberOfPoints():
        raise RuntimeError("Connected-component point accounting mismatch")
    if sum(item["polygon_count"] for item in reports) != mesh.GetNumberOfPolys():
        raise RuntimeError("Connected-component polygon accounting mismatch")
    return reports

def audit(atlas: dict, chunks_dir: Path) -> dict:
    by_id = {str(part.get("id")): part for part in atlas.get("parts", [])}
    required = (SKIN_ID, *CHEST_IDS)
    missing = [mesh_id for mesh_id in required if mesh_id not in by_id]
    if missing:
        raise ValueError("Missing required meshes: " + ", ".join(missing))
    selected = [by_id[mesh_id] for mesh_id in required]
    chunks: dict[int, bytes] = {}
    for chunk_index in sorted({int(part["chunk"]) for part in selected}):
        info = atlas["chunks"][chunk_index]
        filename = Path(info["url"]).name
        data = (chunks_dir / filename).read_bytes()
        if len(data) != int(info["bytes"]):
            raise ValueError(f"{filename}: chunk byte-count mismatch")
        chunks[chunk_index] = data
    skin_part = by_id[SKIN_ID]
    skin = load_mesh(skin_part, chunks[int(skin_part["chunk"])])
    if skin.GetNumberOfPolys() == 0:
        raise ValueError("Skin surface has no polygon triangles")
    meshes = {}
    for mesh_id in CHEST_IDS:
        part = by_id[mesh_id]
        mesh = load_mesh(part, chunks[int(part["chunk"])])
        components = connected_component_reports(mesh, skin)
        meshes[mesh_id] = {
            "source_vertex_count": int(mesh.GetNumberOfPoints()),
            "source_polygon_count": int(mesh.GetNumberOfPolys()),
            "connected_component_count": len(components),
            "components": components,
        }
        if sum(item["vertex_count"] for item in components) != mesh.GetNumberOfPoints():
            raise RuntimeError(f"{mesh_id}: component vertex accounting mismatch")
    return {
        "schema_version": "1.0.0",
        "scope": "connected-component inventory and unsigned vertex-to-skin-triangle distances",
        "skin_mesh_id": SKIN_ID,
        "skin_triangle_count": int(skin.GetNumberOfPolys()),
        "distance_method": "each component vertex to closest point on an actual FJ2810 triangle",
        "units": "unscaled BodyParts3D atlas coordinate units",
        "meshes": meshes,
        "interpretation": {
            "component_definition": "topological connectivity through shared mesh points",
            "component_order": "descending vertex count; ties by VTK region index",
            "not_determined": ["signed protrusion or embedding", "muscle-skin intersection", "anatomical attachment correctness", "whether a small component is erroneous"],
            "preservation": "all components retained; no filtering, merging, deletion, or preview integration",
        },
        "approval_status": "candidate_only",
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
