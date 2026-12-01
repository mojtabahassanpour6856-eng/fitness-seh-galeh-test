#!/usr/bin/env python3
"""Validate real atlas mesh chunks before 2D SVG projection.

This is an offline quality gate. It never edits the preview or application data.
Requires only NumPy (already part of requirements-projection.txt).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

EXTRA_MALE_FMA = {"FMA32519", "FMA22532"}


def selected_parts(atlas: dict[str, Any], kind: str,
                   concept_ids: set[str] | None = None) -> list[dict[str, Any]]:
    if concept_ids:
        available = {str(p.get("conceptId", "")) for p in atlas["parts"]}
        missing = sorted(concept_ids - available)
        if missing:
            raise ValueError("Requested conceptId(s) absent from manifest: " + ", ".join(missing))
        return [p for p in atlas["parts"] if str(p.get("conceptId", "")) in concept_ids]
    if kind == "male":
        return [
            p for p in atlas["parts"]
            if p.get("system") == "muscular"
            or p.get("conceptId") in EXTRA_MALE_FMA
        ]
    return [p for p in atlas["parts"] if p.get("system") == "donor-muscle"]


def _issue(report: dict[str, Any], message: str) -> None:
    report["errors"].append(message)


def validate_atlas(atlas_path: Path, chunks_dir: Path, kind: str,
                   concept_ids: set[str] | None = None) -> dict[str, Any]:
    report: dict[str, Any] = {
        "kind": kind,
        "manifest": str(atlas_path),
        "chunksDirectory": str(chunks_dir),
        "selectedMeshes": 0,
        "requestedConceptIds": sorted(concept_ids or []),
        "validatedMeshes": 0,
        "chunkFiles": [],
        "warnings": [],
        "errors": [],
        "meshFindings": [],
    }

    try:
        atlas = json.loads(atlas_path.read_text(encoding="utf-8"))
    except Exception as exc:
        _issue(report, f"Cannot read manifest JSON: {exc}")
        return report

    if not isinstance(atlas.get("parts"), list) or not isinstance(atlas.get("chunks"), list):
        _issue(report, "Manifest must contain 'parts' and 'chunks' arrays.")
        return report

    try:
        parts = selected_parts(atlas, kind, concept_ids)
    except ValueError as exc:
        _issue(report, str(exc))
        report["ok"] = False
        report["summary"] = "Concept selection failed."
        return report
    report["selectedMeshes"] = len(parts)
    if not parts:
        _issue(report, f"No meshes selected for kind={kind}.")
        return report

    part_ids: set[str] = set()
    required_chunks: dict[int, list[dict[str, Any]]] = {}
    for part in parts:
        part_id = str(part.get("id", "<missing-id>"))
        if part_id in part_ids:
            _issue(report, f"Duplicate mesh id: {part_id}")
        part_ids.add(part_id)

        required = ("chunk", "positions", "indices", "vertexCount", "indexCount")
        missing = [key for key in required if key not in part]
        if missing:
            _issue(report, f"{part_id}: missing fields {', '.join(missing)}")
            continue
        try:
            chunk_index = int(part["chunk"])
            required_chunks.setdefault(chunk_index, []).append(part)
        except (TypeError, ValueError):
            _issue(report, f"{part_id}: invalid chunk index {part.get('chunk')!r}")

    loaded_chunks: dict[int, bytes] = {}
    for chunk_index, chunk_parts in sorted(required_chunks.items()):
        if chunk_index < 0 or chunk_index >= len(atlas["chunks"]):
            _issue(report, f"Chunk index {chunk_index} is outside manifest chunk table.")
            continue
        info = atlas["chunks"][chunk_index]
        filename = Path(str(info.get("url", ""))).name
        if not filename:
            _issue(report, f"Chunk {chunk_index} has no usable filename.")
            continue
        chunk_path = chunks_dir / filename
        if not chunk_path.is_file():
            _issue(report, f"Missing binary chunk: {chunk_path}")
            continue
        data = chunk_path.read_bytes()
        expected = info.get("bytes")
        if expected is not None and len(data) != int(expected):
            _issue(report, f"{filename}: expected {expected} bytes, got {len(data)}.")
            continue
        loaded_chunks[chunk_index] = data
        report["chunkFiles"].append({"index": chunk_index, "file": filename, "bytes": len(data)})

        for part in chunk_parts:
            part_id = str(part.get("id", "<missing-id>"))
            try:
                vertex_count = int(part["vertexCount"])
                index_count = int(part["indexCount"])
                position_offset = int(part["positions"])
                index_offset = int(part["indices"])
            except (TypeError, ValueError) as exc:
                _issue(report, f"{part_id}: non-integer mesh offsets/counts: {exc}")
                continue

            if vertex_count < 3 or index_count < 3 or index_count % 3:
                _issue(report, f"{part_id}: invalid vertex/index counts ({vertex_count}, {index_count}).")
                continue
            position_end = position_offset + vertex_count * 3 * 4
            index_end = index_offset + index_count * 4
            if min(position_offset, index_offset) < 0 or position_end > len(data) or index_end > len(data):
                _issue(report, f"{part_id}: vertex/index byte range exceeds {filename}.")
                continue

            vertices = np.frombuffer(
                data, dtype="<f4", count=vertex_count * 3, offset=position_offset
            ).reshape((-1, 3))
            indices = np.frombuffer(
                data, dtype="<u4", count=index_count, offset=index_offset
            ).reshape((-1, 3))

            if not np.isfinite(vertices).all():
                _issue(report, f"{part_id}: vertex coordinates contain NaN or infinity.")
                continue
            max_index = int(indices.max(initial=0))
            if max_index >= vertex_count:
                _issue(report, f"{part_id}: index {max_index} exceeds vertex range 0..{vertex_count - 1}.")
                continue

            degenerate = int(np.count_nonzero(
                (indices[:, 0] == indices[:, 1])
                | (indices[:, 1] == indices[:, 2])
                | (indices[:, 0] == indices[:, 2])
            ))
            if degenerate:
                report["warnings"].append(
                    f"{part_id}: {degenerate} degenerate triangle(s) contain repeated vertex indices."
                )

            # Sort each triangle's indices so winding does not hide duplicate faces.
            canonical = np.sort(indices, axis=1)
            unique_faces = np.unique(canonical, axis=0).shape[0]
            duplicate_faces = int(index_count // 3 - unique_faces)
            if duplicate_faces:
                report["warnings"].append(
                    f"{part_id}: {duplicate_faces} duplicate triangle(s) detected (winding ignored)."
                )

            report["validatedMeshes"] += 1
            report["meshFindings"].append({
                "id": part_id,
                "name": part.get("name", ""),
                "vertices": vertex_count,
                "triangles": index_count // 3,
                "degenerateTriangles": degenerate,
                "duplicateTriangles": duplicate_faces,
                "chunk": chunk_index,
            })

    report["ok"] = not report["errors"] and report["validatedMeshes"] == report["selectedMeshes"]
    report["summary"] = (
        f"{report['validatedMeshes']}/{report['selectedMeshes']} meshes validated; "
        f"{len(report['chunkFiles'])} binary chunks; "
        f"{len(report['errors'])} errors; {len(report['warnings'])} warnings."
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=("male", "female"), required=True)
    parser.add_argument("--atlas", type=Path, required=True)
    parser.add_argument("--chunks", type=Path, required=True)
    parser.add_argument("--report", type=Path, help="Optional path for a JSON report.")
    parser.add_argument("--concept-id", action="append", dest="concept_ids", help="Validate only this conceptId; repeat for multiple structures.")
    args = parser.parse_args()

    report = validate_atlas(args.atlas, args.chunks, args.kind, set(args.concept_ids or []))
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0 if report.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
