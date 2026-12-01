#!/usr/bin/env python3
"""Preflight validation for atlas muscle meshes before any SVG projection.

This checks source metadata and binary geometry only. It never writes or edits
preview HTML/SVG files. Requires Python 3 and NumPy.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

EXTRA_MALE_CONCEPTS = {"FMA32519", "FMA22532"}


def selected_parts(atlas: dict, kind: str) -> list[dict]:
    if kind == "male":
        return [p for p in atlas["parts"]
                if p.get("system") == "muscular"
                or p.get("conceptId") in EXTRA_MALE_CONCEPTS]
    return [p for p in atlas["parts"] if p.get("system") == "donor-muscle"]


def validate(atlas: dict, chunks_dir: Path, kind: str) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    parts = selected_parts(atlas, kind)
    if not parts:
        raise ValueError(f"No muscle meshes selected for {kind} atlas.")

    ids = [str(p.get("id", "")) for p in parts]
    duplicates = sorted({item for item in ids if ids.count(item) > 1})
    if duplicates:
        errors.append("Duplicate mesh IDs: " + ", ".join(duplicates[:20]))

    frame_parts = [p for p in atlas["parts"]
                   if p.get("system") == "integumentary"]
    if not frame_parts:
        frame_parts = [p for p in atlas["parts"]
                       if p.get("system") in ("skeletal", "muscular", "donor-muscle")]
    if not frame_parts:
        errors.append("No full-body framing geometry metadata found.")

    chunk_indices = sorted({int(p["chunk"]) for p in parts})
    loaded: dict[int, bytes] = {}
    chunk_report = []
    for chunk_index in chunk_indices:
        try:
            info = atlas["chunks"][chunk_index]
            filename = Path(info["url"]).name
            path = chunks_dir / filename
            data = path.read_bytes()
            expected = int(info["bytes"])
            if len(data) != expected:
                errors.append(f"{filename}: expected {expected} bytes, got {len(data)}")
                continue
            loaded[chunk_index] = data
            chunk_report.append({"index": chunk_index, "file": filename,
                                 "bytes": len(data)})
        except Exception as exc:
            errors.append(f"Chunk {chunk_index}: {exc}")

    checked = 0
    total_vertices = 0
    total_triangles = 0
    invisible_or_invalid_bounds = []
    for part in parts:
        label = f'{part.get("id", "?")} / {part.get("name", "?")}'
        try:
            chunk_index = int(part["chunk"])
            data = loaded[chunk_index]
            vertex_count = int(part["vertexCount"])
            index_count = int(part["indexCount"])
            pos_offset = int(part["positions"])
            index_offset = int(part["indices"])

            if vertex_count < 3:
                raise ValueError(f"vertexCount={vertex_count}, expected >= 3")
            if index_count < 3 or index_count % 3:
                raise ValueError(f"indexCount={index_count} is not a positive triangle-list count")
            if min(pos_offset, index_offset) < 0:
                raise ValueError("negative byte offset")
            pos_end = pos_offset + vertex_count * 3 * 4
            index_end = index_offset + index_count * 4
            if pos_end > len(data) or index_end > len(data):
                raise ValueError(
                    f"byte range exceeds chunk (positions end {pos_end}, "
                    f"indices end {index_end}, chunk {len(data)})"
                )

            vertices = np.frombuffer(data, dtype="<f4", count=vertex_count * 3,
                                     offset=pos_offset).reshape((-1, 3))
            indices = np.frombuffer(data, dtype="<u4", count=index_count,
                                    offset=index_offset)
            if not np.isfinite(vertices).all():
                raise ValueError("non-finite vertex coordinates")
            if int(indices.max(initial=0)) >= vertex_count:
                raise ValueError(
                    f"index {int(indices.max())} exceeds local vertex range 0..{vertex_count - 1}"
                )

            bounds = np.asarray(part["bounds"], dtype=np.float64)
            if bounds.shape != (2, 3) or not np.isfinite(bounds).all():
                raise ValueError("invalid bounds metadata; expected finite [[minX,minY,minZ],[maxX,maxY,maxZ]]")
            if np.any(bounds[0] > bounds[1]):
                raise ValueError("bounds minimum exceeds maximum")
            actual_min, actual_max = vertices.min(axis=0), vertices.max(axis=0)
            tolerance = 2e-4
            if np.any(actual_min < bounds[0] - tolerance) or np.any(actual_max > bounds[1] + tolerance):
                invisible_or_invalid_bounds.append(str(part.get("id", "?")))

            triangles = indices.reshape((-1, 3))
            degenerate = int(np.count_nonzero(
                (triangles[:, 0] == triangles[:, 1])
                | (triangles[:, 1] == triangles[:, 2])
                | (triangles[:, 0] == triangles[:, 2])
            ))
            if degenerate:
                errors.append(f"{label}: {degenerate} degenerate index-triangles")
            # Detect repeated faces regardless of winding or cyclic vertex order.
            canonical_faces = np.sort(triangles, axis=1)
            _, face_counts = np.unique(canonical_faces, axis=0, return_counts=True)
            duplicate_faces = int(np.sum(face_counts - 1))
            if duplicate_faces:
                # Duplicate faces are reported for review but are not automatically
                # fatal: source atlases can contain coincident faces. Degenerate
                # triangles, invalid indices and corrupt byte ranges remain fatal.
                warnings.append(f"{label}: {duplicate_faces} duplicate index-triangles")
            checked += 1
            total_vertices += vertex_count
            total_triangles += index_count // 3
        except Exception as exc:
            errors.append(f"{label}: {exc}")

    if invisible_or_invalid_bounds:
        errors.append("Vertex coordinates fall outside manifest bounds for: "
                      + ", ".join(invisible_or_invalid_bounds[:20]))

    return {
        "kind": kind,
        "atlasVersion": atlas.get("version", "unknown"),
        "selectedMuscleMeshes": len(parts),
        "checkedMeshes": checked,
        "totalVertices": total_vertices,
        "totalTriangles": total_triangles,
        "framingMetadataMeshes": len(frame_parts),
        "requiredChunks": chunk_report,
        "warnings": warnings,
        "errors": errors,
        "passed": not errors and checked == len(parts),
        "note": "PASS means binary structure passed fatal integrity checks. Warnings require mesh review; PASS does not certify anatomical correctness or SVG visual quality."
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atlas", required=True, type=Path)
    parser.add_argument("--chunks", required=True, type=Path)
    parser.add_argument("--kind", choices=("male", "female"), required=True)
    parser.add_argument("--report", type=Path, help="Optional JSON report path")
    args = parser.parse_args()

    atlas = json.loads(args.atlas.read_text(encoding="utf-8"))
    report = validate(atlas, args.chunks, args.kind)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
