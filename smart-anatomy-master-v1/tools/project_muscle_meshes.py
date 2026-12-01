#!/usr/bin/env python3
"""Project licensed atlas muscle meshes into selectable 2D SVG regions.

This is an offline asset-preparation tool. It does not add a 3D viewer to the app.
Requires: numpy, pyvista, vtk, opencv-python.
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

import cv2
import numpy as np
import pyvista as pv

WIDTH, HEIGHT = 1024, 1536
# Correct known BodyParts3D entries that are misclassified as skeletal in one manifest.
EXTRA_MALE_FMA = {"FMA32519", "FMA22532"}


def load_mesh(part: dict, chunk: bytes) -> pv.PolyData:
    n = int(part["vertexCount"])
    vertices = np.frombuffer(chunk, dtype="<f4", count=n * 3,
                             offset=int(part["positions"])).reshape((-1, 3)).copy()
    count = int(part["indexCount"])
    indices = np.frombuffer(chunk, dtype="<u4", count=count,
                             offset=int(part["indices"])).astype(np.int64)
    faces = np.column_stack((np.full(count // 3, 3, dtype=np.int64),
                             indices.reshape((-1, 3)))).ravel()
    return pv.PolyData(vertices, faces)


def part_color(index: int) -> tuple[int, int, int]:
    value = index + 1
    return value & 255, (value >> 8) & 255, (value >> 16) & 255


def color_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def contour_path(contours, epsilon: float = 1.15) -> str:
    commands = []
    for contour in contours:
        if abs(cv2.contourArea(contour)) < 3.0:
            continue
        approx = cv2.approxPolyDP(contour, epsilon, True).reshape((-1, 2))
        if len(approx) < 3:
            continue
        commands.append("M " + " L ".join(f"{int(x)} {int(y)}" for x, y in approx) + " Z")
    return " ".join(commands)


def project_view(parts: list[dict], chunks: dict[int, bytes], frame_parts: list[dict],
                 side: str, output: Path, source_label: str) -> dict:
    if not parts:
        raise RuntimeError(f"No muscle meshes selected for {source_label}.")
    if not frame_parts:
        raise RuntimeError(f"No full-body framing geometry found for {source_label}.")

    # Frame from the complete integumentary/body-surface bounds, not the selected
    # muscles. This is essential for female donor-muscle data, which covers only
    # the lower limbs and pelvis but must stay aligned to a full-body silhouette.
    bounds_min = np.min([p["bounds"][0] for p in frame_parts], axis=0)
    bounds_max = np.max([p["bounds"][1] for p in frame_parts], axis=0)
    center = (bounds_min + bounds_max) / 2.0
    span = bounds_max - bounds_min
    # parallel_scale is half the visible vertical world-space extent.
    half_height = max(float(span[1]) * 0.56, float(span[0]) * 0.84, 0.01)
    distance = max(float(span[2]) * 4.0, float(span[1]) * 3.0, 1.0)
    camera_z = float(center[2]) + (distance if side == "front" else -distance)

    plotter = pv.Plotter(off_screen=True, window_size=(WIDTH, HEIGHT))
    plotter.set_background("#000000")
    plotter.ren_win.SetMultiSamples(0)
    rendered_parts = []
    for index, part in enumerate(parts):
        mesh = load_mesh(part, chunks[int(part["chunk"])])
        rgb = part_color(index)
        plotter.add_mesh(mesh, color=color_hex(rgb), lighting=False,
                         ambient=1.0, diffuse=0.0, specular=0.0,
                         show_edges=False, smooth_shading=False,
                         reset_camera=False)
        rendered_parts.append((index, part, rgb))
    plotter.camera.parallel_projection = True
    plotter.camera.position = (float(center[0]), float(center[1]), camera_z)
    plotter.camera.focal_point = tuple(float(v) for v in center)
    plotter.camera.up = (0.0, 1.0, 0.0)
    plotter.camera.parallel_scale = half_height
    plotter.camera.clipping_range = (0.001, distance * 3.0)
    image = plotter.screenshot(return_img=True)
    plotter.close()

    if image is None:
        raise RuntimeError("The off-screen renderer returned no image.")
    rgb_image = np.asarray(image)[:, :, :3]
    svg_paths = []
    visible_meshes = 0
    for index, part, rgb in rendered_parts:
        mask = np.all(rgb_image == np.asarray(rgb, dtype=np.uint8), axis=2).astype(np.uint8)
        if not np.any(mask):
            continue
        contours, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        d = contour_path(contours)
        if not d:
            continue
        visible_meshes += 1
        name = html.escape(str(part.get("name", part["id"])), quote=True)
        source_id = html.escape(str(part["id"]), quote=True)
        concept = html.escape(str(part.get("conceptId", "")), quote=True)
        svg_paths.append(
            f'<path class="muscle anatomy-region" data-source-id="{source_id}" '
            f'data-concept-id="{concept}" data-muscle-name="{name}" '
            f'data-view="{side}" d="{d}" fill-rule="evenodd"/>'
        )

    output.parent.mkdir(parents=True, exist_ok=True)
    metadata = html.escape(source_label, quote=True)
    document = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'role="img" aria-label="{metadata} {side}">'
        f'<metadata>Source: {metadata}; projection: orthographic; view: {side}. '
        f'Visible surface only; occluded/deep structures are not represented.</metadata>'
        + "".join(svg_paths) + "</svg>"
    )
    output.write_text(document, encoding="utf-8")
    return {"file": str(output), "inputMeshes": len(parts),
            "visibleMeshes": visible_meshes, "paths": len(svg_paths)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--atlas", required=True, type=Path,
                        help="atlas.json or atlas-female.json")
    parser.add_argument("--chunks", required=True, type=Path,
                        help="Directory containing the manifest's binary chunk files")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--kind", choices=("male", "female"), required=True)
    args = parser.parse_args()

    atlas = json.loads(args.atlas.read_text(encoding="utf-8"))
    frame_parts = [p for p in atlas["parts"] if p.get("system") == "integumentary"]
    if not frame_parts:
        frame_parts = [p for p in atlas["parts"]
                       if p.get("system") in ("skeletal", "muscular", "donor-muscle")]

    if args.kind == "male":
        parts = [p for p in atlas["parts"]
                 if p.get("system") == "muscular"
                 or p.get("conceptId") in EXTRA_MALE_FMA]
        source_label = "BodyParts3D 4.0 adult-male reference"
    else:
        parts = [p for p in atlas["parts"] if p.get("system") == "donor-muscle"]
        source_label = "Visible Human Female donor-muscle reference, registered to HRA"

    chunks: dict[int, bytes] = {}
    needed = sorted({int(p["chunk"]) for p in parts})
    for chunk_index in needed:
        chunk_info = atlas["chunks"][chunk_index]
        filename = Path(chunk_info["url"]).name
        chunk_path = args.chunks / filename
        if not chunk_path.is_file():
            raise FileNotFoundError(f"Missing chunk: {chunk_path}")
        data = chunk_path.read_bytes()
        expected = int(chunk_info["bytes"])
        if len(data) != expected:
            raise ValueError(f"{filename}: expected {expected} bytes, got {len(data)}")
        chunks[chunk_index] = data

    results = []
    for side in ("front", "back"):
        results.append(project_view(parts, chunks, frame_parts, side,
                                    args.out / f"{args.kind}-{side}.svg",
                                    source_label))
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
