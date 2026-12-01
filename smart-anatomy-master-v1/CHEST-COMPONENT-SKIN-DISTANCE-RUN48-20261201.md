# Connected-component chest-to-skin audit — Run 48

Date: 2026-12-01  
Workflow run: [#48](https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/actions/runs/46665555951)  
Commit: `f251aa32ff40f3fa4c04334cafca159a6741a9d0`  
Artifact: `smart-anatomy-master-v1-preflight` (ID `15496712299`)  
Source skin: `FJ2810`, 44,744 triangles.  
Units: unscaled BodyParts3D atlas coordinate units.

## Workflow verification

The run completed with conclusion **success**. All 20 primary job steps passed, including 31 offline unit tests, real-data connected-component audit, isolated four-view SVG generation, SVG structural audit, and artifact upload.

## Connected-component summary

Connectivity is defined strictly by shared source mesh point IDs between polygons. Every source point and polygon was accounted for; no component was filtered, merged, or deleted.

| Mesh ID | Source vertices | Polygons | Components | Largest component vertices | Largest share of vertices | Components ≤3 vertices |
|---|---:|---:|---:|---:|---:|---:|
| FJ1447 | 917 | 998 | 77 | 631 | 68.81% | 61 |
| FJ1447M | 922 | 998 | 77 | 635 | 68.87% | 61 |
| FJ1464 | 3,278 | 3,480 | 346 | 1,851 | 56.47% | 272 |
| FJ1464M | 3,271 | 3,490 | 341 | 1,861 | 56.89% | 270 |
| FJ1446 | 563 | 726 | 32 | 463 | 82.24% | 26 |
| FJ1446M | 564 | 722 | 33 | 460 | 81.56% | 26 |

The largest component's distance-to-skin statistics:

| Mesh ID | Median | P95 | Minimum | Maximum |
|---|---:|---:|---:|---:|
| FJ1447 | 0.019838 | 0.035530 | 0.006423 | 0.039470 |
| FJ1447M | 0.019440 | 0.034734 | 0.006464 | 0.038632 |
| FJ1464 | 0.014269 | 0.034856 | 0.000090 | 0.042053 |
| FJ1464M | 0.014139 | 0.034052 | 0.000055 | 0.041426 |
| FJ1446 | 0.011951 | 0.040868 | 0.002138 | 0.044840 |
| FJ1446M | 0.011350 | 0.040194 | 0.002037 | 0.044342 |

## Interpretation and limits

- Bilateral pairs have similar largest-component vertex shares and broadly similar distance distributions. This is only a coarse consistency signal; it does not prove anatomical symmetry.
- Fragmentation is substantial, especially in FJ1464/FJ1464M. The many tiny components may reflect source-mesh segmentation, duplicated seam points, or true disconnected islands; this audit alone cannot distinguish these causes.
- Distances are **unsigned** vertex-to-nearest-skin-triangle distances. They do not establish inside/outside position, penetration, intersection, anatomical attachment, or whether any small component is erroneous.
- The report's `candidate_only` status remains in force. No fragments are approved for removal or merging, and no generated SVG is integrated into the protected four-view preview.

## Four-view SVG structural audit

All four candidate SVGs passed the structural checks: no missing or duplicate source IDs, no out-of-viewBox points, and no unsupported path commands.

| Candidate view | Paths | Subpaths | Tiny subpaths <3 px² | Structural pass |
|---|---:|---:|---:|---|
| Male front | 265 | 431 | 7 | Yes |
| Male back | 209 | 335 | 4 | Yes |
| Female front | 72 | 96 | 1 | Yes |
| Female back | 55 | 62 | 0 | Yes |

Structural validity is not a visual or anatomical quality certification. In particular, it does not establish silhouette containment or bilateral correspondence.

## Next diagnostic gate

1. Inspect fragment geometry and point duplication/seam patterns without modifying source meshes.
2. Add reverse skin-to-muscle sampling and local surface-distance diagnostics.
3. Validate skin and muscle normals/winding, then test triangle intersections/contact.
4. Produce isolated diagnostic visualizations for review.

All subsequent work remains isolated to this experiment branch. Preserve all fragments and keep the protected preview unchanged until explicit approval.
