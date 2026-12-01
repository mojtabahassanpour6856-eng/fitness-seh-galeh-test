# Run 73 — boundary seam artifact analysis

Date: 2026-12-01  
Branch: `experiment/anatomy-mesh-preflight-20261201`  
Run: [46671334889](https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/actions/runs/46671334889)  
Commit under test: `fc26c787abdb51744fa02692fc2bb857e24dbfdb`

## Execution verification

- GitHub Actions conclusion: **success**.
- All 25 workflow steps completed successfully, including offline unit tests, mesh acquisition, boundary graph classification, exact-coordinate seam audit, female validation, four-view SVG generation, SVG structural audit, and artifact upload.
- Artifact: `smart-anatomy-master-v1-preflight`, ID `15501293646`, SHA-256 `446a645ecd350a01ce6ec86b1621328f67a8808b96589df0160e3398d79571fe`.
- Artifact downloaded and inspected; it contains the exact-coordinate seam report, boundary topology report, duplicate-topology report, 3D component-to-skin distance report, and four candidate SVGs.

## Exact boundary-coordinate seam findings

| Mesh | Boundary edges | Exact duplicate boundary-coordinate groups | Groups spanning multiple face components | Coincident boundary-edge groups |
|---|---:|---:|---:|---:|
| Skin FJ2810 | 992 | 314 | 193 | 496 |
| Right clavicular FJ1447 | 740 | 238 | 137 | 370 |
| Left clavicular FJ1447M | 754 | 240 | 137 | 377 |
| Right sternocostal FJ1464 | 2,558 | 767 | 539 | 1,279 |
| Left sternocostal FJ1464M | 2,546 | 770 | 541 | 1,273 |
| Right abdominal FJ1446 | 374 | 119 | 62 | 187 |
| Left abdominal FJ1446M | 378 | 120 | 66 | 189 |

The coincident-edge counts are exactly half the boundary-edge counts for every listed mesh: the current report groups exact geometric duplicates into pairs. This is strong evidence that the source meshes contain many duplicated-coordinate boundary edge instances, but it does **not** establish that every pair is an intended seam or should be welded.

## Cross-checks and interpretation

- The six chest meshes have 0 duplicate geometric triangle groups and 0 index-degenerate triangles in the duplicate-topology report.
- Exact duplicate-coordinate groups span multiple connected face components in substantial numbers (62–541 per mesh). This supports investigating coincident independent shells separately from same-component split vertices.
- Boundary graph classification found closed loops and branched components, but no open-chain components in these seven meshes. A branched boundary graph is not automatically an invalid surface.
- The component-to-skin report still finds many small connected components (fewer than 10 polygons). These counts should not be equated with boundary graph component counts: they measure different graph constructions.
- The four generated SVGs passed structural validation. This is only an SVG-structure pass, not proof of anatomical correctness or final visual quality.

## Next diagnostic — near-coordinate matching

Implement a separate, read-only near-match audit; do not modify the exact-match report or source geometry. It should:

1. Examine boundary vertices and boundary edges only.
2. Report nearest coordinate pairs in explicitly stated atlas-unit tolerances (initially 1e-6, 1e-5, and 1e-4), without silently rounding coordinates.
3. Match edge endpoints in either orientation and reject ambiguous many-to-many matches from being labelled as confirmed pairs.
4. Distinguish same-face-component candidates from cross-component candidates.
5. Include counts, bounded examples, and tolerance sensitivity; avoid claiming a near match is an anatomical seam.
6. Add synthetic tests for exact match, near match, reversed edge orientation, unrelated close vertices, ambiguous matches, and invalid input.

## Preservation / approval boundary

Diagnostic only. Do not weld vertices, merge components, alter source coordinates or faces, modify the four-view reference gallery, or transfer generated geometry into the main application. Any later 2D boundary extraction must be separately reviewed against the actual skin silhouette and the intended four-view anatomy.
