# Chest source-mesh audit — Actions run 25 — 2026-12-01

## Execution evidence
- Workflow run #25: https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/actions/runs/46657294453
- Run ID: `46657294453`; commit: `573f4251a99c3dac9bf00ba272fcc5671dab8ae7`; conclusion: **SUCCESS**.
- All substantive job steps succeeded: offline unit tests, male/female source downloads, inventory generation, male/female binary validation, six-mesh pectoralis audit, four-view SVG projection, SVG structural audit and artifact upload.
- Artifact: `smart-anatomy-master-v1-preflight`, ID `15492812251`, 106,425 bytes. The downloaded artifact was inspected locally.

## Six real pectoralis-major meshes
Source atlas: BodyParts3D 4.0. All measurements below came from source binary chunks, not synthetic meshes.

| Subdivision | Mesh ID | Vertices | Triangles | Connected components | Largest component triangles | Surface area |
|---|---:|---:|---:|---:|---:|---:|
| Clavicular right | FJ1447 | 917 | 998 | 77 | 864 (86.6%) | 0.013926 |
| Clavicular left | FJ1447M | 922 | 998 | 77 | 864 (86.6%) | 0.013930 |
| Sternocostal right | FJ1464 | 3,278 | 3,480 | 346 | 2,721 (78.2%) | 0.056925 |
| Sternocostal left | FJ1464M | 3,271 | 3,490 | 341 | 2,736 (78.4%) | 0.056921 |
| Abdominal right | FJ1446 | 563 | 726 | 32 | 688 (94.8%) | 0.012275 |
| Abdominal left | FJ1446M | 564 | 722 | 33 | 682 (94.5%) | 0.012272 |

### Bilateral signals
- Reflected bounding-box maximum delta is 0.001294 atlas units for each of the three pairs; Y and Z bounds match exactly in the recorded comparison.
- Right/left surface-area ratios: clavicular 0.999703; sternocostal 1.000069; abdominal 1.000217.
- Right/left vertex-count ratios: clavicular 0.994577; sternocostal 1.002140; abdominal 0.998226.
- These are encouraging gross symmetry signals only. They do NOT establish vertex-to-vertex correspondence, equal contours, correct muscle boundaries or correct placement on the body surface.

### Important topology warning
- The connected-component counts are unexpectedly high (77 clavicular, 341–346 sternocostal, 32–33 abdominal).
- The largest component contains 86.6%, 78.2–78.4%, and 94.5–94.8% of triangles respectively. The remainder is fragmented into many small disconnected pieces.
- This must be investigated before treating a mesh as one clean selectable muscle region. Some fragments may be legitimate atlas segmentation artifacts or disconnected patches; do not silently discard them or merge them without inspecting spatial distribution and source semantics.
- The current audit stores only the 20 largest component summaries. A follow-up should emit every component's bounds/centroid/area/triangle count and projected location, then classify fragments with explicit review evidence.

## Four-view SVG structural result
All four generated candidate SVGs passed structural checks:
- Male front: 265 paths; 265 unique source IDs; 0 missing/duplicate IDs; 0 points outside the 1024×1536 viewBox; 7 tiny subpaths.
- Male back: 209 paths; 209 unique source IDs; 0 missing/duplicate IDs; 0 out-of-viewBox points; 4 tiny subpaths.
- Female front: 72 paths; 72 unique source IDs; 0 missing/duplicate IDs; 0 out-of-viewBox points; 1 tiny subpath.
- Female back: 55 paths; 55 unique source IDs; 0 missing/duplicate IDs; 0 out-of-viewBox points; 0 tiny subpaths.
- Structural pass is not anatomical approval, silhouette containment, visual quality or hit-target certification.

## Female source coverage
The artifact reconfirms that the current Human Reference Atlas female v1.10 selection has only 76 donor-muscle entries and produces lower-body/pelvic fragments. It does not provide the torso/chest/shoulders/arms needed for a complete female muscular four-view. Do not copy male geometry or invent female anatomy.

## Decision
- All six pectoralis subdivisions remain `candidate_only` / `measured_not_anatomically_approved`.
- No muscle coloring, selection activation or exercise-bank linking is authorized by these measurements.
- The protected four-view preview page was not changed. Its expected blob SHA remains `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`.

## Next technical gate
1. Extend the binary audit to export complete per-component statistics (including bounds, centroid, surface area and triangle count) for the six meshes.
2. Generate a projection overlay for these six IDs against a genuine body-surface silhouette/reference from the same source, preserving front/back visibility and exact source IDs.
3. Compute contour/region overlap and bilateral surface correspondence; bounding boxes alone are insufficient.
4. Review the small disconnected fragments and sternocostal component fragmentation before approving any selectable region.
5. Keep all candidates blocked until the above checks and anatomical review pass.
