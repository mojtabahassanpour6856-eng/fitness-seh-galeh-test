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
    """Return one distance summary per point-connected polygon component.

    Components are built from source polygon connectivity with union-find,
    avoiding VTK extraction filters that may duplicate points in outputs.
    Unreferenced source points are retained as singleton components.
    """
    point_count = mesh.GetNumberOfPoints()
    polygon_count = mesh.GetNumberOfPolys()
    if point_count == 0 or polygon_count == 0:
        raise ValueError("Input muscle mesh must contain points and polygon cells")

    parent = list(range(point_count))
    rank = [0] * point_count

    def find(item: int) -> int:
        while parent[item] != item:
            parent[item] = parent[parent[item]]
            item = parent[item]
        return item

    def union(a: int, b: int) -> None:
        root_a, root_b = find(a), find(b)
        if root_a == root_b:
            return
        if rank[root_a] < rank[root_b]:
            root_a, root_b = root_b, root_a
        parent[root_b] = root_a
        if rank[root_a] == rank[root_b]:
            rank[root_a] += 1

    cell_point_ids = vtk.vtkIdList()
    polygon_roots = []
    for cell_index in range(polygon_count):
        mesh.GetCellPoints(cell_index, cell_point_ids)
        ids = [cell_point_ids.GetId(i) for i in range(cell_point_ids.GetNumberOfIds())]
        if len(ids) < 3:
            raise ValueError(f"Polygon cell {cell_index} has fewer than three vertices")
        first = ids[0]
        for point_id in ids[1:]:
            union(first, point_id)
        polygon_roots.append(first)

    point_groups: dict[int, list[int]] = {}
    for point_id in range(point_count):
        point_groups.setdefault(find(point_id), []).append(point_id)
    polygon_counts: dict[int, int] = {}
    for first_point in polygon_roots:
        root = find(first_point)
        polygon_counts[root] = polygon_counts.get(root, 0) + 1

    all_points = vtk_to_numpy(mesh.GetPoints().GetData()).astype(np.float64, copy=False)
    ordered_roots = sorted(point_groups, key=lambda root: (-len(point_groups[root]), min(point_groups[root])))
    reports = []
    for component_index, root in enumerate(ordered_roots):
        ids = point_groups[root]
        component_points = all_points[ids]
        distances = nearest_surface_distances(component_points, skin)
        reports.append({
            "component_index": component_index,
            "source_point_ids_min": int(min(ids)),
            "source_point_ids_max": int(max(ids)),
            "vertex_count": int(len(ids)),
            "polygon_count": int(polygon_counts.get(root, 0)),
            "distance_to_skin": summarize(distances),
        })

    if sum(item["vertex_count"] for item in reports) != point_count:
        raise RuntimeError("Connected-component point accounting mismatch")
    if sum(item["polygon_count"] for item in reports) != polygon_count:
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
