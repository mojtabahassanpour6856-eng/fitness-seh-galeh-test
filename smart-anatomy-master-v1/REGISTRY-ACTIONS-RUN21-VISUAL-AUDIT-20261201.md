# Smart Anatomy Master V1 — Run 21 Artifact and Visual Review
Date: 2026-12-01

## Provenance
- Repository: mojtabahassanpour6856-eng/fitness-seh-galeh-test
- Branch: experiment/anatomy-mesh-preflight-20261201
- Workflow run: 46654057032 (run #21)
- Commit: 40f7ecebb717a0f1ff517f17e2522426fda68ab4
- Artifact: 15491786826 (smart-anatomy-master-v1-preflight)
- Artifact SHA-256: 859b31bcbcda0d6a7c8d73b141a834bd165c3b63dc0ba7d129c46cffa435949a
- Workflow job acquire-validate-project: completed / success; all 14 substantive steps succeeded.

## Real source and binary validation
- Male BodyParts3D 4.0: 402/402 selected meshes checked; 677,942 vertices; 656,120 triangles; 0 fatal errors; 17 duplicate-index-triangle warnings.
- Female Human Reference Atlas v1.10: 76/76 selected donor-muscle meshes checked; 145,847 vertices; 291,390 triangles; 0 fatal errors; 1 duplicate-index-triangle warning.
- Source downloads complete by byte count: male 10 chunks / 41,198,928 bytes; female 2 chunks / 6,122,012 bytes. Byte completeness is not cryptographic source verification by itself; binary validation passed fatal checks.

## Regenerated candidate inventory
- Male: 402 entries; side candidates 190 left / 183 right / 29 unresolved. Region hints: unclassified 156, foot 30, thigh 30, neck/head 28, gluteal/hip 22, chest 22, back 22, lower leg 18, hand 18, ocular 16, pelvic floor 16, arm 16, deltoid/shoulder 6, abdomen 2.
- Female: 76 entries; side candidates 38 left / 38 right. Region hints: thigh 28, lower leg 24, gluteal/hip 24.
- Female normalized name pairing still yields 36 candidate pairs. Four biceps-femoris concepts remain intentionally unmatched:
  - VHF0003 / VHF:left-BicepsFemorisLong
  - VHF0041 / VHF:right-BicepsFemorisLongHead
  - VHF0004 / VHF:left-BicepsFemorisShort
  - VHF0042 / VHF:right-BicepsFemorisShortHead
- No pair or muscle is approved for coloring or exercise linking. Candidate pairing is not geometric or anatomical approval.

## Four SVG structural audit
All four SVG candidates pass structural checks, with 1024x1536 viewBox, unique source IDs, zero missing/duplicate source IDs, zero out-of-viewBox points, and no unsupported path commands:
- Male front: 265 paths, 431 subpaths, 7 tiny subpaths under 3 px²; coordinate bounds [259,173]-[765,1448].
- Male back: 209 paths, 335 subpaths, 4 tiny subpaths; bounds [258,173]-[764,1448].
- Female front: 72 paths, 96 subpaths, 1 tiny subpath; bounds [345,541]-[682,1393].
- Female back: 55 paths, 62 subpaths, 0 tiny subpaths; bounds [341,541]-[678,1393].
Structural pass does not certify anatomical correctness, silhouette containment, bilateral correspondence, or visual quality.

## Visual review findings from actual artifact SVGs
The four candidate SVGs were rendered for visual inspection with a neutral temporary review style; no generated review images or SVGs were copied into the preview.
- Male front/back: full-body surface projection is visible and broadly body-shaped. These are dense atlas surface partitions, not yet curated bodybuilding muscle regions. Head/eye, hand/foot and other non-target structures remain in the source inventory. The current projection alone does not prove correct fitness-muscle boundaries or surface silhouette containment.
- Female front/back: only separated lower-limb/pelvic muscle fragments are present, floating within the full-height viewBox. There is no female torso, chest, shoulder, arm, or complete body silhouette. This visually confirms the known female upper-body coverage gap; do not present this as a complete female muscular anatomy.
- Female upper-body geometry must come from an independently licensed, anatomically reviewable source. Do not copy male geometry, mirror male meshes, or invent missing regions.

## Decision and next gate
1. Keep all 402 male and 76 female source entries as candidates pending explicit source-ID/concept-ID review and geometry review.
2. Build a controlled target/non-target crosswalk, starting with major bodybuilding groups, and preserve explicit exclusion reasons for ocular, hand, foot, pelvic-floor and other non-target structures.
3. For each target candidate, inspect actual source mesh identity, surface visibility per view, component count, contour overlap, silhouette containment, and bilateral geometry mismatch before any approval.
4. Keep the four-view preview page, production app, live student data, and Supabase untouched.
5. Find and audit an independently licensed female upper-body source before attempting a complete female four-view presentation.

## Protected preview
- File: smart-anatomy-master-v1/index.html
- Expected and rechecked blob SHA: 0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa
- Preview URL: https://mojtabahassanpour6856-eng.github.io/fitness-seh-galeh-test/smart-anatomy-master-v1/
