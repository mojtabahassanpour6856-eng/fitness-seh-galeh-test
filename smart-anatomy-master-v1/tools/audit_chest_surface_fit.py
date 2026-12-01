#!/usr/bin/env python3
"""Generate real male skin silhouette masks and compare six pectoralis meshes in 2D.

This is a projection/containment audit only. It does not infer signed 3D protrusion,
anatomical correctness, or approve any muscle for selection/coloring.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import cv2
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from project_muscle_meshes import WIDTH, HEIGHT, load_mesh

CHEST_IDS = ("FJ1447", "FJ1447M", "FJ1464", "FJ1464M", "FJ1446", "FJ1446M")
SKIN_ID = "FJ2810"


def mask_metrics(body: np.ndarray, muscle: np.ndarray) -> dict:
    body = body.astype(bool)
    muscle = muscle.astype(bool)
    total = int(muscle.sum())
    outside = int(np.logical_and(muscle, ~body).sum())
    inside = total - outside
    return {
        "muscle_pixels": total,
        "inside_body_pixels": inside,
        "outside_body_pixels": outside,
        "outside_fraction": (outside / total) if total else None,
        "inside_fraction": (inside / total) if total else None,
    }


def render_mask(parts: list[dict], chunks: dict[int, bytes],
                center: np.ndarray, span: np.ndarray, side: str) -> np.ndarray:
    renderer = vtk.vtkRenderer()
    renderer.SetBackground(0.0, 0.0, 0.0)
    window = vtk.vtkRenderWindow()
    window.SetOffScreenRendering(1)
    window.SetMultiSamples(0)
    window.SetAlphaBitPlanes(0)
    window.SetSize(WIDTH, HEIGHT)
    window.AddRenderer(renderer)
    for part in parts:
        mesh = load_mesh(part, chunks[int(part["chunk"])])
        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputData(mesh)
        mapper.ScalarVisibilityOff()
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        prop = actor.GetProperty()
        prop.SetColor(1.0, 1.0, 1.0)
        prop.LightingOff()
        prop.SetAmbient(1.0)
        prop.SetDiffuse(0.0)
        prop.SetSpecular(0.0)
        renderer.AddActor(actor)

    distance = max(float(span[2]) * 4.0, float(span[1]) * 3.0, 1.0)
    camera_z = float(center[2]) + (distance if side == "front" else -distance)
    camera = renderer.GetActiveCamera()
    camera.ParallelProjectionOn()
    camera.SetPosition(float(center[0]), float(center[1]), camera_z)
    camera.SetFocalPoint(*(float(v) for v in center))
    camera.SetViewUp(0.0, 1.0, 0.0)
    camera.SetParallelScale(max(float(span[1]) * 0.56,
                                float(span[0]) * 0.84, 0.01))
    camera.SetClippingRange(0.001, distance * 3.0)
    window.Render()
    capture = vtk.vtkWindowToImageFilter()
    capture.SetInput(window)
    capture.SetInputBufferTypeToRGB()
    capture.ReadFrontBufferOff()
    capture.Update()
    rgb = vtk_to_numpy(capture.GetOutput().GetPointData().GetScalars())
    rgb = np.flipud(rgb.reshape((HEIGHT, WIDTH, 3))).copy()
    window.Finalize()
    return np.any(rgb > 0, axis=2)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atlas", required=True, type=Path)
    parser.add_argument("--chunks", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    atlas = json.loads(args.atlas.read_text(encoding="utf-8"))
    parts_by_id = {str(p.get("id")): p for p in atlas.get("parts", [])}
    missing = [mid for mid in (SKIN_ID, *CHEST_IDS) if mid not in parts_by_id]
    if missing:
        raise SystemExit("Required source mesh IDs missing: " + ", ".join(missing))
    frame_parts = [p for p in atlas["parts"] if p.get("system") == "integumentary"]
    if not frame_parts:
        raise SystemExit("No integumentary framing meshes found")
    bounds_min = np.min([p["bounds"][0] for p in frame_parts], axis=0)
    bounds_max = np.max([p["bounds"][1] for p in frame_parts], axis=0)
    center, span = (bounds_min + bounds_max) / 2.0, bounds_max - bounds_min
    selected = [parts_by_id[mid] for mid in (SKIN_ID, *CHEST_IDS)]
    chunks: dict[int, bytes] = {}
    for ci in sorted({int(p["chunk"]) for p in selected}):
        info = atlas["chunks"][ci]
        filename = Path(info["url"]).name
        data = (args.chunks / filename).read_bytes()
        if len(data) != int(info["bytes"]):
            raise SystemExit(f"Chunk size mismatch: {filename}")
        chunks[ci] = data

    args.out.mkdir(parents=True, exist_ok=True)
    report = {
        "schema_version": "1.0.0",
        "scope": "2D projection of six pectoralis-major meshes against real male skin silhouette",
        "source_ids": {"skin": SKIN_ID, "chest": list(CHEST_IDS)},
        "viewBox": [0, 0, WIDTH, HEIGHT],
        "views": {},
        "approval_status": "2d_silhouette_containment_and_projected_overlap_only_not_3d_fit_or_anatomical_approval",
    }
    for side in ("front", "back"):
        body = render_mask([parts_by_id[SKIN_ID]], chunks, center, span, side)
        body_file = args.out / f"male-{side}-skin-silhouette.png"
        cv2.imwrite(str(body_file), body.astype(np.uint8) * 255)
        if side == "back":
            # Pectoralis major is an anterior muscle group. Rendering each isolated
            # mesh from behind without skin depth occlusion creates a false back-view
            # projection; keep the real posterior skin silhouette, but do not score
            # the chest meshes as posteriorly visible.
            report["views"][side] = {
                "skin_silhouette_pixels": int(body.sum()),
                "skin_mask": body_file.name,
                "pectoralis_projection": "not_evaluated_anterior_muscle_group",
                "note": "Back silhouette generated; no isolated chest projection is scored from the posterior camera.",
            }
            continue
        masks = {}
        for mid in CHEST_IDS:
            mask = render_mask([parts_by_id[mid]], chunks, center, span, side)
            masks[mid] = mask
            cv2.imwrite(str(args.out / f"{mid}-{side}-projection.png"),
                        mask.astype(np.uint8) * 255)
        per_mesh = {mid: mask_metrics(body, masks[mid]) for mid in CHEST_IDS}
        overlaps = []
        for i, a in enumerate(CHEST_IDS):
            for b in CHEST_IDS[i + 1:]:
                inter = int(np.logical_and(masks[a], masks[b]).sum())
                union = int(np.logical_or(masks[a], masks[b]).sum())
                smaller = min(int(masks[a].sum()), int(masks[b].sum()))
                overlaps.append({
                    "mesh_a": a, "mesh_b": b, "intersection_pixels": inter,
                    "iou": (inter / union) if union else None,
                    "intersection_over_smaller": (inter / smaller) if smaller else None,
                })
        report["views"][side] = {
            "skin_silhouette_pixels": int(body.sum()),
            "skin_mask": body_file.name,
            "per_mesh_containment": per_mesh,
            "pairwise_projected_overlap": overlaps,
        }
    (args.out / "chest-surface-fit.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
