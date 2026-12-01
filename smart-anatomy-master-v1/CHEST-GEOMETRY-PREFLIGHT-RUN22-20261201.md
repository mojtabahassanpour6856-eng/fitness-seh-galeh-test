# Chest candidate geometry preflight — Actions run 22

Date: 2026-12-01  
Scope: male pectoralis-major subdivision candidates only. This is a measurement report, not anatomical approval.

## Evidence inspected
- GitHub Actions run: #22, ID 46655058958.
- Artifact: 15491833139, SHA-256 `16cb55a3377691957da35a4f1bfa5a96a16ab00d744e0e3356f75cf60c647c1e`.
- Inspected the actual four generated SVG files from the artifact ZIP. The ZIP contains the SVGs and reports, but not the source binary chunks; therefore this pass measures projected path geometry only.
- Male SVG viewBox: `0 0 1024 1536`.

## Six pectoralis-major records

| Part | Right mesh | Left mesh | Front path points (R/L) | Front subpaths (R/L) | Front bounds R (x1,y1–x2,y2) | Front bounds L (x1,y1–x2,y2) |
|---|---|---|---:|---:|---|---|
| Clavicular | FJ1447 | FJ1447M | 15 / 14 | 1 / 1 | 364,333–489,403 | 534,333–660,403 |
| Sternocostal | FJ1464 | FJ1464M | 41 / 42 | 1 / 1 | 370,350–508,474 | 516,350–654,474 |
| Abdominal | FJ1446 | FJ1446M | 18 / 17 | 3 / 3 | 382,398–452,503 | 573,398–642,503 |

## Findings

1. All six expected pectoralis-major source IDs are present in the male-front SVG.
2. None of these six IDs appears in the male-back SVG. That is consistent with these being anterior chest structures; do not duplicate them onto the back view.
3. Simple horizontal reflection of each right-side bounding box about x=512 matches the corresponding left-side bounding box to within 0–1 SVG unit on each bound:
   - Clavicular: absolute bound deltas (1, 0, 0, 0).
   - Sternocostal: (0, 0, 0, 0).
   - Abdominal: (1, 0, 0, 0).
   This is a promising bounding-box symmetry signal only. It does not prove that the contours are anatomically mirrored or that the source laterality is correct.
4. The abdominal-part paths contain three disconnected subpaths per side, while clavicular and sternocostal each contain one. This requires visual inspection; disconnected islands must not automatically be treated as one continuous selectable region.
5. The clavicular and sternocostal bounding boxes overlap in the y-range and touch/overlap in x near the sternum. Bounding-box overlap is not a contour intersection test, so no conclusion about actual overlap or clean subdivision boundaries is made.
6. No source body-silhouette mesh/path was included in this artifact. Silhouette containment and body-surface fit remain unmeasured.
7. No path is approved for coloring, bilateral auto-selection, or exercise-bank linking.

## Gate status

- Source IDs present: PASS (six of six in front).
- Expected anterior/posterior view presence: PASS (front six; back zero).
- Bounding-box bilateral symmetry: provisional PASS (0–1 unit deltas).
- Contour-level anatomical boundary: NOT VERIFIED.
- Exact contour overlap/intersection: NOT VERIFIED.
- Silhouette containment/body-surface fit: NOT VERIFIED.
- Mobile hit-target usability: NOT VERIFIED.
- Anatomical approval: BLOCKED; all six remain `candidate_only`.

## Next required work

1. Retrieve the exact source manifest and binary chunks for the six IDs (the run artifact itself does not contain those binaries).
2. Inspect source mesh topology and projected contour component geometry; compare actual right/left contours after reflection, not only their bounding boxes.
3. Obtain a body-surface silhouette reference in the same coordinate frame before making containment claims.
4. Evaluate subdivision adjacency and contour intersections; explicitly flag the three abdominal subpath islands per side.
5. Keep the four-view preview and all production data untouched until the user explicitly approves a separate integration step.
