# Registry artifact audit — Actions run 20
Date: 2026-12-01

## Provenance
- Repository: `mojtabahassanpour6856-eng/fitness-seh-galeh-test`
- Branch: `experiment/anatomy-mesh-preflight-20261201`
- Workflow run: #20, ID `46653250818`
- Commit: `0a0643f5b2c1fe7c0e9628e63b7043428ca51582`
- Event/status: push / completed success
- Job: `acquire-validate-project`, all 14 substantive steps succeeded.
- Artifact: `smart-anatomy-master-v1-preflight`, ID `15490507307`
- Artifact digest: `sha256:93e1ea403ae5d3b7f292fea2bd71f4eec12aeacd2f1da0c497703806307bdb52`

## What this run newly confirms
The run includes the laterality parser and region-hint corrections committed in `4c564212`, `75f5f028`, `96eb877f`, and `0a0643f5`. Unlike the earlier run-13 artifact, this regenerated inventory now reports the female source sides as 38 left and 38 right, and the known hand/thigh/ocular distinctions are reflected in the current inventory.

### Regenerated inventory counts
| Metric | Male BodyParts3D | Female HRA |
|---|---:|---:|
| Source muscle entries | 402 | 76 |
| Region hints | abdomen 2; arm 16; back 22; chest 22; deltoid/shoulder 6; foot 30; gluteal/hip 22; hand 18; lower leg 18; neck/head 28; ocular 16; pelvic floor 16; thigh 30; unclassified 156 | gluteal/hip 24; lower leg 24; thigh 28 |
| Left candidates | 190 | 38 |
| Right candidates | 183 | 38 |
| Unresolved side | 29 | 0 |
| Candidate pairs | 176 | 36 |

These are search hints and candidate pairs only. They are not approved muscle identities or approved geometry.

### Female side-pair discrepancy found
The female inventory has 38 explicit left and 38 explicit right concept IDs, but only 36 normalized display-name pairs. Four entries remain unmatched as two apparent bilateral concepts because the source naming is not symmetric:

- `VHF0003` / `VHF:left-BicepsFemorisLong` — Biceps femoris long (left)
- `VHF0041` / `VHF:right-BicepsFemorisLongHead` — Biceps femoris long head (right)
- `VHF0004` / `VHF:left-BicepsFemorisShort` — Biceps femoris short (left)
- `VHF0042` / `VHF:right-BicepsFemorisShortHead` — Biceps femoris short head (right)

Do not silently force these into pairs based on similar names. Keep them as a manual source-concept review item; the geometry must also be compared before any bilateral linkage.

### SVG structural audit
| View | Paths | Unique source IDs | Missing/duplicate IDs | Out-of-viewBox points | Tiny subpaths <3px² | Structural |
|---|---:|---:|---:|---:|---:|---|
| Male front | 265 | 265 | 0 / 0 | 0 | 7 | PASS |
| Male back | 209 | 209 | 0 / 0 | 0 | 4 | PASS |
| Female front | 72 | 72 | 0 / 0 | 0 | 1 | PASS |
| Female back | 55 | 55 | 0 / 0 | 0 | 0 | PASS |

All files have a 1024×1536 viewBox. Structural PASS does not certify anatomical correctness, silhouette containment, overlap, bilateral correspondence, or mobile readability.

## Registry decision
- Keep all 106 previously identified fitness-group candidates blocked as `candidate_only` until source-ID and geometry review.
- Do not interpret the 402 male source meshes as 402 bodybuilding selection targets.
- Female source coverage remains lower-body only; female chest, shoulder, arms, and back remain a documented source gap.
- Do not infer upper/mid/lower pectoralis or anterior/lateral/posterior deltoid subregions from the current source group labels alone.
- No candidate is approved for coloring or exercise-bank linking in this checkpoint.

## Next technical gate
1. Add explicit regression coverage for the two unmatched female biceps-femoris side-name variants.
2. Build the fitness-target crosswalk from source IDs and concept IDs, keeping candidate, non-target, and unresolved statuses distinct.
3. Inspect real projected paths per candidate in all applicable views; measure silhouette containment, overlap, component count, and left/right geometry mismatch.
4. Find an independently licensed, anatomically reviewable female upper-body source with a licence compatible with future coach/commercial use.
5. Re-fetch the protected preview page and verify its blob SHA remains `0d7d1ceae530ab992d16d26f04e5de6e5d50a5aa`.

No gallery, preview page, production code, live student data, or Supabase data was changed.
