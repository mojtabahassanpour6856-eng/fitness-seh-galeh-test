# Smart Anatomy Master V1 — Continuity Checkpoint
Last updated: 2026-12-01

## This is the single source of truth for resuming work
If a ChatGPT conversation closes, open a new chat and paste the **Resume prompt** at the bottom of this file. Continue from this exact state; do not restart discovery or switch to another anatomy preview.

## Non-negotiable scope
- Project: Smart Anatomy Master V1 only.
- Reference preview (preserve this URL): https://mojtabahassanpour6856-eng.github.io/fitness-seh-galeh-test/smart-anatomy-master-v1/
- Repository: mojtabahassanpour6856-eng/fitness-seh-galeh-test
- Active branch: experiment/anatomy-mesh-preflight-20261201
- Active page: smart-anatomy-master-v1/index.html
- Protected preview page blob SHA at last verification: 0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa
- Never modify the preview page, production repository, live student data, or Supabase without the user's explicit approval. Test/mirror first.
- Ignore all 3D prototypes, old anatomy previews, and unrelated experiments.
- Target is the fixed simultaneous 2D four-view anatomy gallery: male front/back and female front/back; bodybuilding-grade muscle regions, precise selection, Persian + scientific labels, later exercise-bank and workout-plan integration.
- A claim that an asset is real/validated requires inspecting the actual source binary and resulting SVG, not only unit tests or synthetic meshes.

## Source coverage facts / restrictions
- Male source: BodyParts3D 4.0 manifest; 402 muscular entries in manifest; 10 referenced chunks, approximately 41,198,928 bytes; CC BY 4.0 with DBCLS attribution.
- Female source: Human Reference Atlas female v1.10; only 76 donor-muscle entries (38 bilateral groups), mainly pelvis/thigh/lower leg; 2 referenced chunks, 6,122,012 bytes; CC BY 4.0 attribution and derivative-change notes required.
- Female source does NOT provide upper-body coverage. Do not copy male geometry or invent female torso/arm muscles. Find a separate licensed female source and verify it.
- Projection is orthographic front (+Z) and back (-Z), using integumentary bounds. Hidden/deep structures are not visible surface regions. Raw contours require silhouette, overlap, mirror, and mobile-legibility review before integration.

## Latest actual changes in this branch
- Inventory generator: smart-anatomy-master-v1/tools/audit_muscle_manifest.py
- Inventory tests: smart-anatomy-master-v1/tools/test_audit_muscle_manifest.py
- On 2026-12-01, hardened laterality detection: standalone "L" and "R" are no longer treated as reliable left/right tokens because they are ambiguous; added regression tests for these and "Deltoid lateral".
- Commits:
  - bc9619bc90c331f5f39fc61f632463d2ad45d8e2 — harden laterality candidates
  - cf86a44c9c71edacd0e97ae4c3d768fde9431b53 — add regression tests
- Workflow: .github/workflows/smart-anatomy-preflight.yml; it fetches source manifests/chunks, runs tests and binary validation, projects candidate SVGs, and uploads reports/artifacts. A successful real GitHub Actions run and actual SVG review have NOT yet been verified.
- Projection tool: smart-anatomy-master-v1/tools/project_muscle_meshes.py
- Pipeline notes: smart-anatomy-master-v1/PROJECTION-PIPELINE.md
- Current reference page must remain unchanged at the SHA above.

## Next steps (continue in this order)
1. Verify the latest workflow run for the active branch and inspect its jobs/logs/artifacts. If run listing is unavailable, state that clearly; do not claim a successful run.
2. Run or inspect tests for the revised side-token logic; verify that only explicit left/right/sinister/dexter terms are candidates. Never approve pairs from names alone.
3. Inspect real downloaded binary validation reports and candidate SVGs if artifacts exist. Measure per-view mesh visibility, path bounds, silhouette containment, component counts, overlap, and bilateral geometry mismatch.
4. Fix projection defects in isolated tools only; add automated quality-report output. Keep all generated candidates outside the active preview page until human review.
5. Find and audit an independently licensed female upper-body source; no guessed anatomy.
6. At every checkpoint verify index.html SHA remains unchanged and give the user the same preview link.

## Resume prompt (copy all text below into a new ChatGPT chat)
Continue the user's Smart Anatomy Master V1 project from the continuity checkpoint in the GitHub test repository. Read this checkpoint first: smart-anatomy-master-v1/CONTINUITY-CHECKPOINT.md in branch experiment/anatomy-mesh-preflight-20261201 of mojtabahassanpour6856-eng/fitness-seh-galeh-test. Do not restart or switch projects. Preserve the existing four-view 2D preview at https://mojtabahassanpour6856-eng.github.io/fitness-seh-galeh-test/smart-anatomy-master-v1/ and never change smart-anatomy-master-v1/index.html (expected SHA 0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa) or production/live data without explicit approval. Ignore 3D/old prototypes. First verify GitHub Actions run and artifacts for the current branch; be honest if unavailable. Then continue validating real atlas binaries, SVG geometry, side pairing, silhouette bounds, overlap and female-source coverage. Make real incremental commits on the test branch, and always return the same preview link.

## New evidence and work — 2026-12-01 (real workflow artifact review)
- GitHub Actions run #4: run ID 46645366743, commit 6d073210c40a2bf476502a916e482df3bd868b55, completed SUCCESS. Job acquire-validate-project succeeded. Artifact smart-anatomy-master-v1-preflight was downloaded and inspected locally (artifact ID 15487412093; SHA-256 digest recorded by GitHub).
- Real source chunks were downloaded in that run: male 10 chunks / 41,198,928 bytes; female 2 chunks / 6,122,012 bytes.
- Real binary validator report: male 402/402 checked meshes, 677,942 vertices, 656,120 triangles, passed=true, errors=0, 17 duplicate-index-triangle warnings. Female 76/76 checked meshes, 145,847 vertices, 291,390 triangles, passed=true, errors=0, 1 duplicate-index-triangle warning. These are binary-integrity passes, not anatomical/visual certification.
- Four real candidate SVGs were generated and inspected from that artifact. Path counts: male front 265, male back 209, female front 72, female back 55. Female front/back visible path counts are lower than 76 because of view occlusion/visibility. Coordinate bounds in all four files remained within the 1024x1536 viewBox.
- Critical review finding: male 402-entry muscular selection is broader than a bodybuilding target catalog; visible candidate names include ocular/head muscles, foot muscles and pelvic-floor/anal sphincter structures. Do not feed all 402 paths into the coach-facing selection UI as if they were target training muscles. Next work must build a source-ID/concept-ID review crosswalk for fitness-relevant muscles and mark non-target structures explicitly; no name-only auto-approval.
- Female limitation confirmed: the source produces only pelvis/lower-limb donor-muscle geometry, not a complete female muscular body. Do not describe the female four-view as complete until a licensed upper-body source is found.
- Added tools:
  - tools/audit_projected_svg.py — checks SVG parseability, viewBox, source IDs, duplicate IDs, out-of-frame coordinates and tiny subpaths (structural checks only).
  - tools/test_audit_projected_svg.py — tests valid geometry, out-of-frame rejection and missing source IDs.
  - Workflow now runs these tests and emits reports/svg-geometry-audit.json after projection.
- A later workflow run (#10, ID 46649207414) was observed pending at last poll; previous runs #5-#9 included cancellation due to rapid successive pushes. Do not call them successful.
- Current page index.html remains protected; expected blob SHA 0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa.

## Immediate next actions
1. Poll latest Actions run after commit 4536b3d and inspect its job logs/artifact. Confirm the new SVG audit step passes.
2. Review SVG geometry visually and build an explicit fitness muscle crosswalk based on source concept IDs; exclude or separately classify non-training anatomy.
3. Research and verify a separately licensed female upper-body atlas before claiming complete female coverage.
4. Keep preview index.html untouched until the user approves an integration step.


## Female upper-body source research — 2026-12-01
- The University of Denver Visible Human Female/Male geometry repository (Andreassen et al.) is a research-grade CC BY 4.0 source, but the published geometry specifically covers pelvis-to-ankle lower extremities; the authors invite contributions for torso/upper limbs rather than providing them here. It cannot close the female upper-body gap. Source: https://digitalcommons.du.edu/visiblehuman/ and DOI https://doi.org/10.56902/COB.vh.2022.1.
- HuBMAP female atlas v1.5/v1.10 projects reviewed describe partial female muscle coverage; the female reference body must not be assumed to include complete upper-body skeletal muscles.
- A torso/neck/arms model listed by the NLM Dataset Catalog (Zenodo DOI 10.5281/zenodo.20206525) is CC BY-NC-SA 4.0. Because future coach/commercial use is a plausible project goal, this non-commercial licence is not an approved source.
- A Sketchfab female muscle model and the CheRa female muscle drawing model are CC BY 4.0 leads, but their public descriptions do not establish professional anatomical validation. Treat them as illustrative candidates only, not an accepted scientific atlas, until mesh metadata, topology, anatomical review, and source attribution are verified.
- Current decision: no new female upper-body geometry imported. Keep the gap explicit; never fabricate it from male meshes.
- Latest Actions run #13: ID 46649700114, commit 4536b3d9, was in progress at last poll. Offline unit tests (including new SVG audit tests) completed successfully; male source download was in progress. Inspect final job and artifact before reporting a complete run.


## Real Artifact audit follow-up — 2026-12-01
- Run #13 (ID 46649700114; commit 4536b3d98638ae3909a060caef1e0d7191501d32) has now been verified complete: all 14 job steps succeeded.
- Artifact ID 15489991957 was downloaded and inspected. Binary validation: male 402/402, 677,942 vertices, 656,120 triangles, 0 fatal errors, 17 duplicate-index warnings; female 76/76, 145,847 vertices, 291,390 triangles, 0 fatal errors, 1 duplicate-index warning.
- SVG audit: male front/back 265/209 paths; female front/back 72/55. All 4 SVGs have 1024x1536 viewBox, unique source IDs, no missing/duplicate IDs, and no points outside viewBox. Tiny subpaths: 7/4/1/0 respectively. Structural PASS is not anatomical/visual approval.
- Actual inventory artifact exposes concrete classification failures: male ocular obliques mapped to abdomen; biceps femoris mapped to arm; foot lumbricals unclassified; some adductor oblique heads mapped to abdomen. Female biceps femoris records mapped to arm and all 76 female side candidates unresolved because concept IDs encode laterality differently.
- Male inventory: 402 entries; 294 unclassified; side candidates 190 left, 183 right, 29 unresolved; 176 candidate pairs, none approved. Female: 76 entries; region hints 4 arm, 14 gluteal/hip, 12 lower-leg, 10 thigh, 36 unclassified; 76 side unresolved; zero pairs.
- Detailed report committed: `smart-anatomy-master-v1/REGISTRY-ARTIFACT-AUDIT-20261201.md`, commit 12c9f732d7546ab374edf54466daa8ba23a7c21d.
- The protected preview page was re-fetched after the audit and remains SHA 0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa.
- Next: build explicit source-ID/concept-ID crosswalk and regression tests from these real problematic records; parse female laterality from the concept ID format; keep all pairs pending geometric validation. Do not edit the gallery or present candidate paths as approved anatomy.


## Registry follow-up — HRA female laterality parser — 2026-12-01
- Implemented an isolated correction in `tools/audit_muscle_manifest.py`: `side_candidate` now accepts an explicit concept ID and recognizes only the anchored HRA female forms `VHF:left-...` and `VHF:right-...`. Ambiguous IDs and single-letter L/R remain unresolved; name-based male detection remains candidate-only.
- Added regression assertions in `tools/test_audit_muscle_manifest.py` for female left/right IDs, missing side token, and a non-HRA prefix.
- Commits: `4c564212db51a1561f45c1462cb2046a5bab92d4` (parser), then `75f5f02830862240d1875da6ffe0f4a60ad92c08` (tests).
- The available commit-workflow lookup returned no runs for the test commit (that endpoint is PR-trigger-filtered); therefore the new tests are committed but NOT yet reported as executed in GitHub Actions. Verify a branch push-triggered workflow/run through the Actions UI or a supported run-list endpoint before claiming PASS.
- The protected page was re-fetched at this checkpoint: blob SHA `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`. It must remain `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`.
- Next: verify the triggered workflow and inspect the new female inventory output for left/right candidate counts. Then use real source IDs/concept IDs to build a reviewed fitness-target crosswalk; do not approve geometry or pairs from names alone.


## Registry classification hardening — 2026-12-01
- Inspected the actual run-13 artifact ZIP (ID 15489991957), including both CSV inventories. Built a candidate-count summary at `registry/fitness-target-crosswalk-v1.json`: 106 conservative fitness-group candidates (72 male, 34 female). These are explicitly NOT approved muscles; all remain blocked for coloring/exercise linking pending anatomical and geometric review.
- Female candidate laterality was independently parsed from actual HRA concept IDs in the artifact: accepted explicit prefixes are `VHF:left-` and `VHF:right-`. The run-13 inventory's stored side_candidate values predate the parser correction, so the summary records the independent re-parse rather than presenting the old unresolved column as current.
- Further hardened `tools/audit_muscle_manifest.py`: added a dedicated `hand` hint before the broad foot/lumbrical rule so adductor pollicis and hand interossei/lumbricals are not accidentally categorized as foot or abdomen. Added regression tests for adductor pollicis, biceps femoris, semimembranosus and semitendinosus.
- Commits: `716b5d774e9d4533a35e546525bc5291192ce021` (crosswalk summary), `96eb877f4225fdfa12ef305d5da51da109f79f77` (hand-region rule), `0a0643f5b2c1fe7c0e9628e63b7043428ca51582` (regression tests).
- Actions execution for these latest commits is NOT verified. The available workflow-run lookup endpoint is PR-trigger-filtered and returned no runs for direct branch commits. Do not report the new tests as passed until a push-triggered run is observed.
- Protected preview SHA rechecked: `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`; expected `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`.
- Next: verify a push-triggered Actions run and inspect regenerated male/female inventory reports; then create the detailed per-mesh crosswalk from the regenerated artifacts, including explicit target/non-target decisions and geometric-review status. Keep every candidate blocked until visual/geometric validation.

## Registry and SVG audit — Actions run 20 — 2026-12-01
- The push-triggered workflow is now discoverable through the Actions runs API. Run #20, ID 46653250818, commit 0a0643f5b2c1fe7c0e9628e63b7043428ca51582, completed SUCCESS. All 14 substantive job steps succeeded, including offline tests, source downloads, inventory generation, binary validation, four-view SVG projection, SVG structural audit, and artifact upload.
- Artifact ID 15490507307, digest sha256:93e1ea403ae5d3b7f292fea2bd71f4eec12aeacd2f1da0c497703806307bdb52, was downloaded and inspected locally.
- Regenerated inventory confirms male 402 entries with side candidates 190 left / 183 right / 29 unresolved and 176 candidate pairs. Female 76 entries now parse 38 left / 38 right from HRA concept IDs and produce 36 name-normalized candidate pairs.
- Female pairing review found two apparent biceps-femoris bilateral concepts not paired by normalized display name: VHF0003 VHF:left-BicepsFemorisLong vs VHF0041 VHF:right-BicepsFemorisLongHead; VHF0004 VHF:left-BicepsFemorisShort vs VHF0042 VHF:right-BicepsFemorisShortHead. Keep these unpaired pending source-concept and geometric review; do not auto-pair by similar names.
- Run-20 SVG structural audit: male front/back 265/209 paths; female front/back 72/55; all unique source IDs, no missing/duplicate IDs, no points outside 1024×1536 viewBox. Tiny subpaths 7/4/1/0. This remains structural validation only, not anatomical approval.
- Detailed audit committed at smart-anatomy-master-v1/REGISTRY-ACTIONS-RUN20-AUDIT-20261201.md, commit a973b9647d8744f21b790c3cbb9644b003202fc5.
- All candidates remain candidate_only; none approved for coloring or exercise linking. Female upper-body coverage remains missing. Do not edit the gallery page.
- Protected page smart-anatomy-master-v1/index.html must remain blob SHA 0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa; verify again after every registry commit.
- Next: add regression tests for the two unmatched female biceps-femoris naming variants, then construct the source-ID/concept-ID review queue and inspect real geometry. No name-only approvals.


## Run 21 artifact and visual review — 2026-12-01
- Run #21 (ID 46654057032; commit 40f7ecebb717a0f1ff517f17e2522426fda68ab4) verified completed SUCCESS; all 14 substantive job steps succeeded.
- Artifact ID 15491786826 was downloaded and inspected; SHA-256 digest: 859b31bcbcda0d6a7c8d73b141a834bd165c3b63dc0ba7d129c46cffa435949a.
- Binary validation: male 402/402 meshes, 677,942 vertices, 656,120 triangles, zero fatal errors, 17 duplicate-index warnings; female 76/76 meshes, 145,847 vertices, 291,390 triangles, zero fatal errors, 1 duplicate-index warning.
- Regenerated inventory: male 402 entries (190 left / 183 right / 29 unresolved); female 76 entries (38 left / 38 right). Female has 36 normalized name-pair candidates; the four biceps-femoris concepts VHF0003/VHF0041 and VHF0004/VHF0042 remain unmatched by design pending source-concept and geometric review.
- Four SVG structural audit results: male front/back 265/209 paths; female front/back 72/55; all four have 1024x1536 viewBox, unique source IDs, zero missing/duplicate IDs, zero out-of-viewBox points, and no unsupported path commands. Tiny subpaths: 7/4/1/0. Structural pass is not anatomical approval.
- Actual SVGs were rendered and visually inspected. Male projections show a full-body surface partition but remain uncurated atlas regions, including non-target anatomy. Female projections visibly contain only separated lower-limb/pelvic fragments floating in the full-height viewBox; there is no torso, chest, shoulder, arm, or complete female silhouette. The upper-body source gap is confirmed visually.
- Detailed report committed: smart-anatomy-master-v1/REGISTRY-ACTIONS-RUN21-VISUAL-AUDIT-20261201.md, commit 4cbb03889075f436ae2de9191a284c027fec8ded.
- The active preview index.html was not changed; its expected blob SHA remains 0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa.
- Next: build an explicit source-ID/concept-ID fitness target/non-target crosswalk and geometric-review queue from actual manifest records; exclude non-target structures explicitly; then investigate a separately licensed female upper-body source. No muscle or pair is approved for coloring or exercise linking yet.


## Run 22 — HRA concept-ID spelling regression — 2026-12-01
- Reviewing the actual run-21 female CSV exposed a second source-label inconsistency: VHF0050 has concept ID `VHF:right-Semitendonosus`, while its display name is `Semitendinosus (right)`; the left concept is `VHF:left-Semitendinosus`. The current name-normalized algorithm proposes this as a pair, but it remains only a candidate pending confirmation against the source atlas documentation and mesh geometry.
- Added a targeted regression to `tools/test_audit_muscle_manifest.py` asserting that this exact left/right pair remains `candidate_only` with status `needs_source_id_and_geometry_review`. Commit: 22efe13b3b8295ef5317b0741bb0823be3cd2007.
- GitHub Actions run #22 (ID 46655058958) was observed in progress for this commit; do not report the new test as passed until the run completes and the offline unit-test step is successful.
- Run #22 URL: https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/actions/runs/46655058958
- The protected preview index.html remains unchanged at blob SHA 0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa.


## Actions run 22 — artifact verified — 2026-12-01
- Run #22 (ID 46655058958; commit 22efe13b3b8295ef5317b0741bb0823be3cd2007) completed SUCCESS. All 14 substantive steps succeeded, including the offline unit-test step containing the new HRA Semitendinosus/Semitendonosus regression.
- Artifact ID 15491833139, digest sha256:16cb55a3377691957da35a4f1bfa5a96a16ab00d744e0e3356f75cf60c647c1e, was downloaded and inspected.
- Male regenerated inventory: 402 entries; 190 left / 183 right / 29 unresolved; 176 name-normalized pair candidates. Region hints include 16 ocular, 30 foot, 18 hand, 16 pelvic-floor and 156 unclassified records. These are broad atlas entries, not a curated fitness registry.
- Female regenerated inventory: 76 entries; 38 left / 38 right; 36 name-normalized pair candidates. All 36 remain candidates only. The semitendinosus display-name match despite the right concept ID spelling "Semitendonosus" is still pending source-concept and geometry review. Two biceps-femoris long/short head pairs remain unmatched.
- Binary validation: male 402/402, 677,942 vertices, 656,120 triangles, zero fatal errors and 17 duplicate-index warnings; female 76/76, 145,847 vertices, 291,390 triangles, zero fatal errors and 1 duplicate-index warning.
- SVG audit: male front/back 265/209 paths; female front/back 72/55; all four structurally pass with unique source IDs, no missing/duplicate IDs, no out-of-viewBox points and no unsupported path commands. Tiny subpaths: 7/4/1/0. This does not certify anatomical correctness, silhouette containment, visual quality or bilateral geometry.
- Detailed report: smart-anatomy-master-v1/REGISTRY-ACTIONS-RUN22-ARTIFACT-AUDIT-20261201.md, commit 9edb749cc79d11c6f707dc2c8179c13487083c83.
- Every muscle and pair remains candidate_only; none approved for coloring or exercise linking. Female upper-body coverage remains absent.
- The active preview page was re-fetched after the report commit and remains blob SHA 0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa.
- Next: build a complete source-ID/concept-ID review queue with explicit fitness-target / non-target / unresolved decisions, then inspect candidate geometry against actual body silhouette, front/back visibility and bilateral correspondence. Do not rely on region_hint heuristics; do not modify the preview.


## Chest registry review queue — 2026-12-01
- Re-verified push-triggered Actions run #22 (ID 46655058958): conclusion SUCCESS; all 14 substantive job steps succeeded, including offline tests, both atlas downloads, inventory generation, binary validation, four-view SVG generation, SVG audit and artifact upload.
- Downloaded and inspected actual artifact 15491833139 (sha256:16cb55a3377691957da35a4f1bfa5a96a16ab00d744e0e3356f75cf60c647c1e), including the male/female CSV inventories and four SVG outputs.
- Added `registry/chest-review-queue-v1.json` (commit 247dc74567b8ded393979faaa9628b355bfd72d5) from exact run-22 source records: 22 chest/thoracic entries, comprising 6 pectoralis-major subdivision candidates, 4 supporting candidates (pectoralis minor and serratus anterior), and 12 unresolved records.
- Queue preserves exact mesh IDs, concept IDs, source labels and provisional triage. All 22 entries remain `candidate_only`; zero approved. No side pair is accepted based on names or bounds alone.
- Important source-data issue: the left/right intercostal mesh records reuse the same FMA concept ID within each pair (FMA9756, FMA9758, FMA9757); their side semantics must be resolved from source manifest/documentation and geometry before pairing.
- Female chest/torso/shoulder/arm coverage remains absent in HRA female v1.10. No male geometry copied.
- This is a data-only review queue; no SVG, preview HTML, production code, live student data or Supabase was modified.
- Next: use actual source binaries and the four candidate SVGs to inspect the six pectoralis-major meshes first (surface placement, front/back visibility, silhouette containment, component count, overlap and bilateral geometric correspondence). Then proceed to deltoid heads. Keep all candidates blocked from coloring/exercise linking until review evidence supports approval.


## Chest geometry preflight — run-22 SVG evidence — 2026-12-01
- Downloaded and inspected artifact 15491833139 (run #22; SHA-256 16cb55a3377691957da35a4f1bfa5a96a16ab00d744e0e3356f75cf60c647c1e). The artifact ZIP includes the four SVGs and reports, but not the original binary chunks.
- Measured the six pectoralis-major source IDs in the actual male SVGs: all six appear in male-front; none appears in male-back.
- Right/left reflected bounding boxes about x=512 match within 0–1 SVG unit for all three subdivisions (clavicular, sternocostal, abdominal). This is only a bounding-box symmetry signal, not contour-level or anatomical validation.
- Abdominal pectoralis paths contain three disconnected subpaths per side; clavicular and sternocostal each contain one. This requires review before treating each as one selectable region.
- The clavicular/sternocostal bounds overlap in vertical range and approach/overlap around the midline; bounding boxes cannot establish actual contour intersection or a clean anatomical boundary.
- The run artifact lacks a body-silhouette reference, so silhouette containment, exact overlap, source topology and body-surface fit remain unverified. No candidate is approved for coloring or exercise linking.
- Detailed report: `smart-anatomy-master-v1/CHEST-GEOMETRY-PREFLIGHT-RUN22-20261201.md`, commit e86b5b8efb594a24bf51ab51725f144fad3407b7.
- Protected preview `smart-anatomy-master-v1/index.html` was not edited; last verified blob SHA remains 0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa.
- Next: retrieve exact source manifest/binaries for the six IDs; measure contour-level bilateral correspondence, mesh components, overlap and fit against a body-surface reference. Keep all six blocked pending anatomical review.


## Source-binary chest topology audit added — 2026-12-01
- Added `tools/audit_chest_mesh_geometry.py` to inspect the six exact pectoralis-major meshes directly from the downloaded male atlas binary chunks (not from SVG bounds alone).
- The audit computes triangle-connected components, vertices/triangles per component, surface area, 3D bounds and centroid; it compares right/left reflected bounds about the integumentary body midline and reports surface-area and vertex-count ratios.
- Added offline tests in `tools/test_audit_chest_mesh_geometry.py` for disconnected triangle components, area calculation and the policy that all six meshes remain blocked.
- Updated `.github/workflows/smart-anatomy-preflight.yml` to run the new test and source-binary audit after source download/binary validation, emitting `reports/chest-source-mesh-geometry.json` into the existing artifact.
- Commits: tool `cb418f26036130274243788b988dd2080152d805`; tests `8e25dd4451e4352b88dc69586e13083e8ed91f0d`; workflow `573f4251a99c3dac9bf00ba272fcc5671dab8ae7`.
- Important: these commits were written to the isolated experiment branch. The current GitHub connector's commit-workflow lookup returned no runs for the workflow commit because that endpoint only returns PR-triggered runs. A push-triggered run and its artifact have NOT yet been verified; do not report the new audit/tests as executed or passed.
- Protected preview `smart-anatomy-master-v1/index.html` was re-fetched after the changes and remains blob SHA `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`.
- Next: verify the push-triggered Actions run through the repository Actions UI or another run-list endpoint; inspect the new JSON report from its artifact. If the run failed, inspect logs and fix the audit before interpreting metrics. Afterward perform contour-level comparison and body-silhouette fit; keep all six candidate-only.


## Source-binary chest mesh audit — Actions run 25 — 2026-12-01
- Run #25 (ID 46657294453; commit 573f4251a99c3dac9bf00ba272fcc5671dab8ae7) completed **SUCCESS**. All substantive steps succeeded, including offline tests, source downloads, binary validation, six-mesh pectoralis audit, four-view SVG generation, SVG structural audit and artifact upload.
- Artifact ID 15492812251 (`smart-anatomy-master-v1-preflight`, 106,425 bytes) was downloaded and inspected.
- Real BodyParts3D 4.0 mesh metrics:
  - Clavicular: FJ1447 right 917 vertices / 998 triangles / 77 components; FJ1447M left 922 / 998 / 77.
  - Sternocostal: FJ1464 right 3,278 / 3,480 / 346; FJ1464M left 3,271 / 3,490 / 341.
  - Abdominal: FJ1446 right 563 / 726 / 32; FJ1446M left 564 / 722 / 33.
- Largest connected component triangle shares: clavicular 86.6% each side; sternocostal 78.2% right / 78.4% left; abdominal 94.8% right / 94.5% left. The high component counts and many small fragments require spatial/component review; do not silently discard or merge them.
- Reflected bounding-box maximum delta is 0.001294 atlas units for each pair. Right/left surface-area ratios: clavicular 0.999703, sternocostal 1.000069, abdominal 1.000217. These are gross symmetry signals only, not contour correspondence or anatomical approval.
- Four generated SVGs structurally pass: male front/back 265/209 paths; female front/back 72/55; unique source IDs, no missing/duplicate IDs, no out-of-viewBox points. Tiny subpaths 7/4/1/0. Structural pass does not certify anatomical correctness.
- Female source coverage remains incomplete: HRA female v1.10 supplies only pelvic/lower-limb muscle geometry; no torso/chest/shoulder/arm geometry. Never copy male geometry.
- Detailed audit: `smart-anatomy-master-v1/CHEST-SOURCE-MESH-AUDIT-RUN25-20261201.md`, commit 7bc53fc3f81c1b57ec3262d7a660a849e95acd0e.
- All six pectoralis candidates remain blocked; no coloring or exercise linking. Next gate: export full component spatial statistics, project the six source meshes against a genuine body-surface silhouette, measure contour overlap and bilateral surface correspondence, and review fragments.
- The protected preview page was not modified; expected SHA remains 0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa. Re-fetch after this checkpoint update to confirm.


## Full spatial statistics for chest mesh fragments — pending run verification — 2026-12-01
- Extended `tools/audit_chest_mesh_geometry.py` to emit a complete `component_details` array for every connected component of each of the six pectoralis meshes. Each component now includes vertex count, triangle count, surface area, 3D bounds and centroid; the legacy top-20 `component_sizes` summary remains for compatibility.
- Extended `tools/test_audit_chest_mesh_geometry.py` to verify component count, per-component area, bounds and centroid on disconnected synthetic triangles.
- Commits: audit tool `9fa307ab18a732b4c54d56140b450e9a7de53f6d`; regression tests `2fa6f41470c8a56dfa272a916fcfff901950775c`.
- This is an isolated report-generation change only. It does not change the preview, atlas source, selection behavior or candidate approval status.
- A push-triggered Actions run for commit `2fa6f41470c8a56dfa272a916fcfff901950775c` must be verified before claiming these new tests or metrics passed. After success, download the new artifact and inspect all component spatial distributions, especially the 341–346 sternocostal components.
- Keep all six pectoralis candidates blocked from coloring and exercise linking.
- Protected preview SHA last verified after the preceding checkpoint: `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`; verify again after this commit.


## Component spatial review — Actions run 27 — 2026-12-01
- Run #27 (ID 46658867675; commit 2fa6f41470c8a56dfa272a916fcfff901950775c) completed SUCCESS. All 15 substantive job steps succeeded, including offline tests, real source downloads, six-mesh chest audit, four-view SVG generation, SVG structural audit and artifact upload.
- Artifact ID 15493122468 was downloaded and inspected directly. The new `component_details` arrays are present for all six pectoralis meshes.
- Area concentration: clavicular dominant component 97.07% per side; sternocostal 93.43% right / 93.42% left; abdominal 99.06% / 99.07%. The two largest components account for approximately 98.84%, 99.20%, and 99.48% respectively. Many remaining components are tiny, but none were deleted or merged.
- Dominant component centroids and bilateral gross bounds/area ratios are recorded in `CHEST-COMPONENT-SPATIAL-REVIEW-RUN27-20261201.md`. These centroids are vertex averages, not anatomical attachment points.
- All six meshes remain candidate_only. No coloring, exercise linking, component filtering, or preview integration is approved. Next gate: silhouette containment/overlap, surface/contour correspondence, and human visual review.
- The four-view candidate SVGs remain artifact-only QA assets.
- Protected `smart-anatomy-master-v1/index.html` SHA re-fetched after run 27: `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`; expected `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`.
- Reference preview remains https://mojtabahassanpour6856-eng.github.io/fitness-seh-galeh-test/smart-anatomy-master-v1/ .


## Body-surface acquisition groundwork — 2026-12-01
- Following run 27, extended `tools/fetch_atlas_chunks.py` with an opt-in `--include-integumentary` mode for the male atlas only. It adds manifest parts whose system is exactly `integumentary`, calculates only the referenced body chunk set, checks exact byte counts, and writes a separate `surface-download-report.json` so the existing muscle download report is not overwritten.
- Added regression coverage in `tools/test_fetch_atlas_chunks.py` for selective male surface-chunk planning and rejection of the female surface mode.
- Updated `.github/workflows/smart-anatomy-preflight.yml` to acquire the actual male integumentary chunks after the existing male muscle chunks and include the separate acquisition report in the artifact. No body-surface binary is yet claimed downloaded or validated until the new run's artifact/report is inspected.
- Commits: `072387174f5834f4e370fc125b2cc9a4236d5ffd` (acquisition option), `f46c279e1330a0f32330c53675bdcfb736768543` (workflow), `6e02d568dfa816114cf238680a8bf93e4c8c47ba` (chunk-plan propagation), `733ce51082610d5c0ea8b8a5b68e9218c7fd6693` (tests), `c6b557c95e5ff3a0e1c85fc9b24486728fcaa13b` (male-only guard).
- The GitHub connector's commit-run lookup returned no runs for the latest direct push (the endpoint is PR-trigger-filtered); this is NOT evidence that Actions passed or failed. The new tests and actual surface download remain unverified pending a push-triggered Actions run and artifact inspection.
- The active preview page was re-fetched after these commits: `smart-anatomy-master-v1/index.html` blob SHA remains `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`.
- Next gate: verify the push-triggered workflow; inspect the surface acquisition report to learn exact mesh count/chunk volume; validate surface binary offsets/topology; then implement a shared-camera silhouette rasterizer and quantitative chest-mask containment/overlap report. Do not approve any of the six chest meshes or modify the gallery.


## Run 32 — real surface acquisition verified; binary audit added — 2026-12-01
- Push-triggered Actions run #32 (ID 46661281182, commit c6b557c95e5ff3a0e1c85fc9b24486728fcaa13b) completed SUCCESS. All substantive steps passed, including offline tests, selected muscle downloads, actual integumentary acquisition, male/female binary validation, chest audit, four-view SVG generation, SVG structural audit and artifact upload.
- Artifact ID 15494877401 inspected. The surface report identifies exactly 5 male integumentary meshes. It uses 10 chunks totaling 41,198,928 bytes; all 10 were reused from the muscle acquisition with size-only checks (not independent cryptographic verification). The acquisition report says complete=true, but this alone is not geometric validation.
- Important limitation: the existing male validator validates the 402 selected muscle meshes, not the five integumentary surface meshes. Therefore surface geometry integrity was NOT yet certified by run 32.
- Added `tools/audit_body_surface.py`, a dedicated validator for all integumentary parts. It checks chunk byte sizes, binary offset ranges, finite coordinates, local triangle indices, manifest bounds, degenerate triangles, duplicate-face warnings, and reports per-mesh bounds/centroids/area. Added synthetic tests in `tools/test_audit_body_surface.py`.
- Updated workflow to run those tests and the new surface audit, writing `reports/male-body-surface-validation.json`. Run #33 was cancelled by concurrency due to the immediately following commit; run #34 is queued as of this checkpoint.
- Run #32 artifact confirms existing chest and SVG reports remain artifact-only QA; all six chest candidates remain blocked. No preview/gallery edits or color/exercise linking.
- Next: wait for run #34 to complete; inspect its test step and surface-validation JSON. Only after surface integrity passes, implement front/back surface silhouette projection using the exact same camera framing as the muscle projector, then compare projected chest masks. Avoid interpreting simple 2D silhouette containment as proof of 3D surface embedding.
- The protected preview page must remain unchanged; re-fetch its blob SHA after the run.


## Real body silhouette and chest projection fit — Actions runs 35–40 — 2026-12-01

- Run #35 (ID 46661902394; commit 598f8b20c2994401e67c85f3dfaf752d7e2f92a5) completed SUCCESS. All job steps passed, including the new real integumentary mesh audit. Artifact ID 15496055308 was inspected.
- Surface binary integrity: 5/5 meshes, 49,849 vertices, 60,362 triangles, zero fatal errors. The Skin mesh FJ2810 has one duplicate-index-triangle warning. This is structural integrity only, not anatomical or silhouette approval.
- Added isolated tool `tools/audit_chest_surface_fit.py` and tests `tools/test_audit_chest_surface_fit.py`. It renders the actual FJ2810 skin silhouette and each of the six pectoralis meshes with the same orthographic camera framing, writes PNG masks, and measures 2D silhouette containment and pairwise projected overlap. Workflow includes the new test and report step.
- Run #38 (ID 46662406885; commit b90e1beefd43159e8d789c116726ec6907440e92) completed SUCCESS and generated first masks. Review found a methodological issue: isolated pectoralis meshes were also rendered from the posterior camera, which falsely made anterior chest meshes appear as back-view projections.
- Run #39 (ID 46662849518; commit 486483b317cb592924032240332f0423d9e5470a) failed only in the new overlap metric due to a Python array conversion typo. The failure log was inspected; the error was corrected in the next commit. No source or preview changes resulted from that failed run.
- Updated the tool so the posterior view produces the real back skin silhouette only and explicitly does not score pectoralis meshes from behind. Corrected the overlap pixel-count expression.
- Run #40 (ID 46663089548; commit aade49bafa318339e79cc0e9b7fedc18f25be343) completed SUCCESS. All 20 job steps succeeded, including offline tests, actual surface validation, six-mesh geometry audit, front/back skin-mask generation, front-only pectoralis projection/overlap, female validation, SVG generation/audit and artifact upload.
- Run-40 artifact ID 15495971630; digest sha256:495ff585b7173e7276614704388359df68eeb30c4d69fd2c093d9529f5db4be5. Inspected the actual JSON and PNG outputs.
- Real male skin silhouette: 338,525 foreground pixels in both front and back 1024x1536 masks. All six chest projections are fully inside the front skin silhouette at this raster resolution: outside pixels = 0 for each mesh. This is a 2D silhouette containment result only.
- Front projected overlaps (right/left are near-mirrored):
  - Sternocostal vs abdominal: 640 px right / 635 px left; intersection-over-smaller 26.29% / 26.14%; IoU 4.71% / 4.68%.
  - Clavicular vs sternocostal: 557 px right / 559 px left; intersection-over-smaller 21.71% / 21.77%; IoU 4.04% / 4.05%.
  - Clavicular vs abdominal: 162 px right / 163 px left; intersection-over-smaller 6.66% / 6.71%; IoU 3.35% / 3.37%.
- The overlap is a 2D projection intersection; it does not prove that the 3D surfaces physically intersect, nor does zero silhouette spill prove the muscle meshes are embedded correctly beneath the skin. Signed protrusion, nearest-surface 3D distance, depth ordering, contour correspondence and visual/anatomical review remain open.
- No mesh components were removed, merged, colored or approved. All six pectoralis meshes remain candidate_only and blocked from exercise linking. The generated PNG/SVG files are isolated QA artifacts, not gallery assets.
- Re-fetched protected page `smart-anatomy-master-v1/index.html`: blob SHA remains `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`.
- Next gate: implement an independent 3D nearest-surface distance audit from all six pectoralis vertices to the actual FJ2810 skin surface, with unsigned distance percentiles and an explicit no-signed-protrusion claim unless normal orientation is independently verified. Then review front mask overlays and component-level geometry. Keep the four-view preview untouched.


## 3D chest-to-skin nearest-surface audit — Actions run 43 — 2026-12-01
- Added `tools/audit_chest_skin_distance.py`: for every vertex in each of the six pectoralis meshes, it uses a VTK cell locator to find the exact closest point on the real FJ2810 skin triangle surface (not nearest skin vertex).
- Added `tools/test_audit_chest_skin_distance.py` with synthetic triangle tests for face, edge and off-surface closest-point distances plus percentile summaries.
- Updated `.github/workflows/smart-anatomy-preflight.yml` to run the new tests and emit `reports/chest-skin-distance-3d.json`.
- Commits: audit tool `b2530502920ca27de50c6e101bf5546e2e306bf2`; tests `567172c87873680dd9f1eedc32c5d77a208028cf`; workflow `0c4aeb3762d04bdc377f081fd900646bf7786887`.
- Run #43 (ID `46664170054`, commit `0c4aeb3762d04bdc377f081fd900646bf7786887`) completed SUCCESS; all 20 job steps succeeded, including the new tests and 3D audit.
- Artifact ID `15495932489`, digest `sha256:4c3cc2ab326a91f62e47cdae8a84d01e8bcdb2309eb16dacfdf9cfe4b3b08fab`; inspected actual JSON report.
- FJ2810 skin query surface: 44,744 triangles. Distances are unsigned and in unscaled BodyParts3D atlas coordinate units.
- Six mesh summaries (minimum / median / P95 / maximum):
  - FJ1447 clavicular right: 0.005955 / 0.016148 / 0.034983 / 0.039470 (917 vertices).
  - FJ1447M clavicular left: 0.005807 / 0.016019 / 0.034125 / 0.038632 (922).
  - FJ1464 sternocostal right: 0.000090 / 0.017012 / 0.037112 / 0.042053 (3,278).
  - FJ1464M sternocostal left: 0.000055 / 0.017060 / 0.036057 / 0.041426 (3,271).
  - FJ1446 abdominal right: 0.002138 / 0.011837 / 0.040680 / 0.044840 (563).
  - FJ1446M abdominal left: 0.002037 / 0.011228 / 0.039875 / 0.044342 (564).
- Right/left P95 ratios are close: clavicular 1.0251, sternocostal 1.0293, abdominal 1.0202. This is a gross proximity symmetry signal only.
- No signed protrusion/penetration conclusion; normals/winding are not certified. This audit does not establish muscle embedding, reverse skin-to-muscle coverage, triangle intersections, attachment correctness or fragment validity.
- All six meshes remain candidate_only. No components removed/merged, no coloring, exercise linking or preview integration.
- Detailed report: `smart-anatomy-master-v1/CHEST-SKIN-DISTANCE-3D-RUN43-20261201.md`, commit `2e21ff57b86542d12a9b17b0ca015b2aece4f2b5`.
- Next gate: bidirectional/local surface-distance sampling, independently verify skin winding/normals, 3D triangle contact/intersection, per-component metrics for every fragment, and diagnostic QA heatmaps. Preserve all fragments.
- Re-fetch protected `smart-anatomy-master-v1/index.html` after this checkpoint update; required blob SHA remains `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`.


## Connected-component chest-to-skin audit — 2026-12-01
- Added `tools/audit_chest_component_distance.py` to enumerate topologically connected components in each of the six pectoralis meshes and report per-component unsigned vertex-to-FJ2810-triangle distance statistics. All components are retained; no filtering, merging, deletion, coloring, or preview integration.
- Added `tools/test_audit_chest_component_distance.py` with synthetic disconnected-component and empty-mesh tests; wired both test module and audit step into `.github/workflows/smart-anatomy-preflight.yml`.
- First run #46 (ID 46665113846; commit 0e49bc4e) failed during unit tests. Log diagnosis: VTK's per-region extraction output duplicated all six vertices for each of two regions (accounting 12 instead of 6). No atlas download or geometry audit ran in that failed execution.
- Corrected the implementation in commit `e31dcc657d0ff8dc6bfd07b2a768a765e527d429`: now uses the connectivity filter's point and cell RegionId arrays directly, and enforces exact accounting of all source points and polygons across components.
- Verification run #47 (ID 46665377601; commit e31dcc657d0ff8dc6bfd07b2a768a765e527d429) was observed in progress at checkpoint update; dependency installation was still running and unit tests/audit step had not yet executed. Do not claim pass until this run completes and logs/artifact are inspected.
- Protected preview `smart-anatomy-master-v1/index.html` must remain SHA `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`; re-verify before any later integration.
- Next: inspect run #47 outcome. If tests pass, inspect component report artifact and per-component distributions for all six meshes. Then proceed to normals/intersection QA only as separate diagnostic gates.


## Component-audit test correction update — 2026-12-01
- Run #47 (ID 46665377601) completed FAILURE. The first point/cell RegionId implementation failed because the installed VTK filter did not expose both expected arrays on the synthetic polydata. This was a test-stage failure; no real source acquisition or component report was produced.
- Replaced the VTK extraction/label approach with a source-topology union-find implementation in commit `f251aa32ff40f3fa4c04334cafca159a6741a9d0`. It builds components from polygon shared-point connectivity, retains unreferenced points as singleton components, computes per-component distances using original source coordinates, and asserts exact point and polygon accounting.
- Run #48 (ID 46665555951; same commit) is now in progress. At last poll, system-library installation was running; unit tests and the component audit had not yet run. Do not claim the correction is validated until run #48 completes and logs/artifacts are inspected.
- Protected preview SHA was rechecked after these commits and remains `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`.


## Run #48 partial verification — 2026-12-01
- Run #48 (ID 46665555951; commit f251aa32ff40f3fa4c04334cafca159a6741a9d0) has passed all 31 offline unit tests, including both connected-component tests.
- The new real-data step `Audit connected components of all six chest meshes against skin` completed SUCCESS using the actual downloaded male atlas and FJ2810 skin. This is the first successful execution of the per-component audit on the real six chest source meshes.
- At the latest poll the overall run remained IN_PROGRESS because isolated four-view SVG generation was still running; artifact upload and final run conclusion were pending. Do not report the whole run as completed until it finishes.
- The component report is expected at `reports/chest-component-skin-distance-3d.json` in the run artifact. Inspect its actual values after upload before drawing conclusions.
- Protected preview SHA rechecked: `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa` (unchanged).


## Run #48 completed and component artifact inspected — 2026-12-01
- Run #48 (ID `46665555951`, commit `f251aa32ff40f3fa4c04334cafca159a6741a9d0`) completed **SUCCESS**. All 20 primary job steps passed: 31 offline unit tests, real six-mesh component audit, isolated four-view SVG generation, SVG structural audit, and artifact upload.
- Artifact ID `15496712299` was downloaded and inspected. Full summary: `smart-anatomy-master-v1/CHEST-COMPONENT-SKIN-DISTANCE-RUN48-20261201.md`.
- Connected-component counts: FJ1447 77; FJ1447M 77; FJ1464 346; FJ1464M 341; FJ1446 32; FJ1446M 33. Largest-component vertex shares respectively 68.81%, 68.87%, 56.47%, 56.89%, 82.24%, 81.56%. All source vertices and polygons are accounted for.
- Many very small components exist (≤3 vertices: 61, 61, 272, 270, 26, 26 respectively). They are retained. Their cause is not yet known; do not assume they are errors or remove them.
- Largest-component distance medians/P95s (unscaled atlas units): FJ1447 0.019838/0.035530; FJ1447M 0.019440/0.034734; FJ1464 0.014269/0.034856; FJ1464M 0.014139/0.034052; FJ1446 0.011951/0.040868; FJ1446M 0.011350/0.040194.
- All four generated SVG candidates passed structural checks: Male front 265 paths, male back 209, female front 72, female back 55; zero missing/duplicate source IDs, zero out-of-viewBox points, and no unsupported path commands. This is not a visual/anatomical quality certification.
- Distance metrics remain unsigned vertex-to-skin-triangle distances; no inside/outside, penetration, intersection, attachment, or fragment-validity conclusion is supported. All results remain candidate_only; no mesh filtering/merging/deletion or preview integration.
- Protected `smart-anatomy-master-v1/index.html` SHA rechecked after Run #48: `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa` (unchanged).
- Next gate: diagnose source point duplication/seams and fragment geometry, then reverse skin-to-muscle sampling, normals/winding, and triangle contact/intersection. Keep all source components and candidate SVGs isolated pending review.
