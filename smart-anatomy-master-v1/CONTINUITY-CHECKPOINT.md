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