# Chest-to-skin 3D nearest-surface distance audit — run 43 — 2026-12-01

## Execution evidence
- GitHub Actions run #43: ID 46664170054, commit 0c4aeb3762d04bdc377f081fd900646bf7786887, conclusion SUCCESS.
- All 20 job steps succeeded, including the new unit tests, real male surface acquisition and validation, six-mesh topology audit, 2D silhouette/overlap audit, new 3D distance audit, female validation, SVG generation/audit and artifact upload.
- Artifact ID 15495932489, name smart-anatomy-master-v1-preflight, size 210,803 bytes, digest sha256:4c3cc2ab326a91f62e47cdae8a84d01e8bcdb2309eb16dacfdf9cfe4b3b08fab.
- New report: reports/chest-skin-distance-3d.json.
- Method: VTK cell locator computes the closest point on the actual FJ2810 skin triangles for every vertex in each of the six chest meshes. This is a triangle-surface query, not nearest-skin-vertex approximation.
- FJ2810 surface used 44,744 triangles. Distances are unsigned and remain in unscaled BodyParts3D atlas coordinate units.

## Per-mesh results

| Subdivision | Mesh ID | Vertices | Minimum | Median | P95 | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| Clavicular right | FJ1447 | 917 | 0.005955 | 0.016148 | 0.034983 | 0.039470 |
| Clavicular left | FJ1447M | 922 | 0.005807 | 0.016019 | 0.034125 | 0.038632 |
| Sternocostal right | FJ1464 | 3,278 | 0.000090 | 0.017012 | 0.037112 | 0.042053 |
| Sternocostal left | FJ1464M | 3,271 | 0.000055 | 0.017060 | 0.036057 | 0.041426 |
| Abdominal right | FJ1446 | 563 | 0.002138 | 0.011837 | 0.040680 | 0.044840 |
| Abdominal left | FJ1446M | 564 | 0.002037 | 0.011228 | 0.039875 | 0.044342 |

## Interpretation
- All six meshes now have measured unsigned distances from every source vertex to the real skin triangle surface.
- Median distances are closely paired left/right within each subdivision. P95 values also show similar gross scale between paired sides (right/left P95 ratios: clavicular 1.0251, sternocostal 1.0293, abdominal 1.0202).
- These values describe proximity only. A small distance does not establish that a muscle lies correctly beneath the skin; a large distance does not alone prove an error.
- No signed protrusion/penetration conclusion is made. Surface normal orientation and consistent winding have not been independently certified.
- This vertex-to-surface metric does not yet test the reverse direction (skin-to-muscle coverage), triangle-to-triangle intersection, local gaps, or anatomical attachments. It also does not determine whether disconnected fragments are valid.
- No threshold was applied and no component was removed, merged, filtered or hidden.

## Decision
All six pectoralis meshes remain candidate_only. No coloring, merging, deletion, exercise linking or preview integration is permitted at this stage.

## Next geometric gate
1. Add bidirectional surface-distance sampling (muscle vertices to skin and sampled skin/skin-neighborhood to muscle) with careful region-of-interest constraints.
2. Determine and validate skin triangle winding/normals before any signed-distance or protrusion claim.
3. Compute actual 3D triangle intersections/contact and per-component nearest-surface statistics for all disconnected fragments; retain every component.
4. Produce diagnostic QA overlays/point-distance heatmaps for visual review.
5. Keep all generated results in reports/artifacts; do not change the protected four-view page.

