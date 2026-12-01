# Smart Anatomy Master V1 — Actions Run 22 Artifact Audit
Date: 2026-12-01

## Provenance
- Repository: mojtabahassanpour6856-eng/fitness-seh-galeh-test
- Branch: experiment/anatomy-mesh-preflight-20261201
- Workflow run: 22 (ID 46655058958)
- Commit: 22efe13b3b8295ef5317b0741bb0823be3cd2007
- Artifact: smart-anatomy-master-v1-preflight (ID 15491833139)
- Artifact digest: sha256:16cb55a3377691957da35a4f1bfa5a96a16ab00d744e0e3356f75cf60c647c1e
- Workflow conclusion: SUCCESS. All 14 substantive steps succeeded, including offline tests, source acquisition, inventory generation, binary validation, SVG projection, SVG structural audit and artifact upload.

## Run-22 regression
The added regression for the real HRA spelling variant passed as part of the successful offline unit-test step:
- Left: VHF0012 / VHF:left-Semitendinosus / display name "Semitendinosus (left)"
- Right: VHF0050 / VHF:right-Semitendonosus / display name "Semitendinosus (right)"
The normalized display-name match remains a candidate only with status needs_source_id_and_geometry_review. This is not approval of the pair.

## Regenerated source inventories
### Male — BodyParts3D 4.0
- 402 muscular entries selected; 190 left, 183 right, 29 unresolved.
- 176 normalized-name bilateral candidates; zero approved.
- Region hints: abdomen 2, arm 16, back 22, chest 22, deltoid/shoulder 6, foot 30, gluteal/hip 22, hand 18, lower leg 18, neck/head 28, ocular 16, pelvic floor 16, thigh 30, unclassified 156.
- The large unclassified count and presence of ocular, foot, hand and pelvic-floor structures reinforce that this is a broad anatomical inventory, not a curated bodybuilding registry. Region hints are not trusted labels and must not drive the coach-facing picker.

### Female — Human Reference Atlas v1.10
- 76 donor-muscle entries selected; concept-ID parser resolves 38 left and 38 right.
- 36 normalized-name bilateral candidates; zero approved.
- Region hints: gluteal/hip 24, lower leg 24, thigh 28. No chest, shoulder, arm or trunk coverage is present.
- The semitendinosus spelling variant appears as a display-name candidate despite the right concept ID spelling "Semitendonosus"; source-concept and geometry review remain mandatory.
- The two asymmetric biceps-femoris long/short head pairs remain unmatched (VHF0003/VHF0041 and VHF0004/VHF0042). Do not auto-pair them by similarity.

## Binary and SVG structural results
- Male: 402/402 meshes checked, 677,942 vertices, 656,120 triangles, zero fatal errors; 17 duplicate-index-triangle warnings.
- Female: 76/76 meshes checked, 145,847 vertices, 291,390 triangles, zero fatal errors; 1 duplicate-index-triangle warning.
- SVG paths: male front 265, male back 209, female front 72, female back 55.
- All four SVGs: 1024x1536 viewBox, unique source IDs, zero missing/duplicate source IDs, zero points outside viewBox, zero unsupported path commands. Tiny subpaths under 3px²: 7 / 4 / 1 / 0 respectively.
- Male path coordinate bounds: front [259,173]-[765,1448], back [258,173]-[764,1448].
- Female path coordinate bounds: front [345,541]-[682,1393]; back remains confined to lower-body fragments (see source SVG/audit JSON).

## Interpretation / safety gate
SUCCESS confirms tests and pipeline integrity only. It does NOT certify muscle identity, exact anatomical borders, silhouette containment, left/right geometric correspondence, visual quality, or exercise relevance. Every source record and bilateral candidate remains candidate_only. No candidate may be colored as an approved target or linked to an exercise yet.

## Next controlled work
1. Build a full source-ID/concept-ID review queue with explicit target, non-target and unresolved decisions; preserve raw atlas labels and evidence.
2. Separate fitness-relevant concepts from ocular, head/neck, hand, foot, pelvic-floor and other non-target structures. Do not rely on the current heuristic region_hint.
3. Review each candidate mesh and its projected front/back contours for actual anatomical location, silhouette containment, overlap, visibility and bilateral correspondence.
4. Keep female upper-body coverage explicitly missing until an independently licensed, anatomically defensible source is found.
5. Preserve the active four-view preview and verify its page blob SHA after every registry commit.

## Protected preview
`smart-anatomy-master-v1/index.html` must remain blob SHA:
`0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`.

Reference preview:
https://mojtabahassanpour6856-eng.github.io/fitness-seh-galeh-test/smart-anatomy-master-v1/
