# wger 21-candidate deep review — visual and technical triage

Date: 2026-12-13  
Workflow: [wger 21 Candidate Deep Review](https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/actions/runs/49114304143)  
Artifact: `wger-21-candidate-deep-review` (21 original MP4 files, manifest, seven 8-frame contact sheets; ~204 MB)

## Technical validation

- 21/21 selected MP4 files downloaded.
- 21/21 passed full FFmpeg decode (workflow success).
- All 21 report H.264, 1920×1080, yuv420p; durations range from about 7.6s to 45.9s.
- The manifest reports author `Goulart` and license ID 2 for all 21; the API audit maps this to CC BY-SA 4.0. The asset-level provenance, author identity/authorization and attribution chain are not independently proven by this metadata alone.
- Eight frames per clip were inspected at roughly 11%, 22%, 33%, 44%, 55%, 66%, 77%, and 88%. This is substantially more than the earlier three-frame triage, but it is still not equivalent to watching the entire clip at normal speed or approving coaching technique.

## Priority group — sampled sequence supports the named movement

| ID | Exercise | Clip length | Preliminary finding |
|---:|---|---:|---|
| 12 | Seated Hip Adduction | 20.9s | Seated adductor machine and inward knee movement are visible. Good distinct movement candidate. |
| 46 | Barbell Lunges Standing | 13.0s | Barbell split-stance lunge pattern visible; appears stationary/repeated rather than walking. Retain as a distinct lunge setup/variation. |
| 82 | Bent-over Lateral Raises | 7.6s | Bent-over dumbbell rear-delt raise pattern visible. Short clip; confirm complete reps at normal playback. |
| 92 | Biceps Curls With Dumbbell | 10.9s | Standing dumbbell curl visible. Potential basic curl entry; compare with existing incline and hammer curl records, not an exact same setup. |
| 211 | Dumbbell Triceps Extension | 17.0s | Overhead dumbbell triceps extension visible, including a seated/bench-supported presentation. |
| 238 | Fly With Dumbbells | 45.9s | Supine dumbbell fly pattern visible. Longest clip; inspect for edits, repeated angles and complete uninterrupted cycle before selecting. |
| 275 | Hammercurls on Cable | 7.6s | Neutral-grip cable curl with rope attachment visible. Distinct from dumbbell hammer curl by resistance/attachment; short clip. |
| 567 | Shoulder Press, Dumbbells | 11.0s | Seated dumbbell shoulder press visible. Equipment variation vs barbell overhead press; retain as a separate variant. |
| 655 | Tricep Dumbbell Kickback | 20.4s | Bent-over, supported single-arm dumbbell kickback visible. Distinct from cable kickback. |
| 803 | One Arm Triceps Extensions on Cable | 9.3s | Overhead cable triceps-extension pattern visible; the precise one-arm grip/hand assignment should be checked during full playback. |
| 1509 | Cable Tricep Kickback | 13.6s | Bent-over cable kickback with elbow held back is visible. Distinct from pushdown/overhead extension; check full motion and cable routing. |
| 1969 | Single-arm cable pushdown | 16.4s | Unilateral cable pushdown visible. Retain as unilateral variation, not an exact duplicate of bilateral rope/bar pushdown. |
| 2669 | Bent Over Dumbbell Rows (Two Arms) | 16.9s | Bilateral bent-over dumbbell row visible. Distinct from existing one-arm row and barbell row variants. |

These 13 are **visual-identity candidates**, not final technique, safety, legal, or production approvals. The most promising additions/variants to carry forward are IDs 12, 46, 82, 92, 211, 238, 275, 567, 655, 803, 1509, 1969 and 2669. Keep all of them pending final playback and user selection.

## HOLD group — keep source files, do not map/rename yet

| ID | Exercise | Deep-review observation | Decision |
|---:|---|---|---|
| 367 | Leg Curls (standing) | The eight-frame sequence shows a forward-supported/leaning leg-curl machine with knee flexion. This may indeed be a standing or supported-standing curl rather than the earlier suspected prone curl. | Reclassify from likely mismatch to **HOLD — likely supported standing curl; verify machine posture and full cycle**. |
| 630 | Sumo Deadlift | Barbell deadlift is visible, but the sampled angles do not establish a consistently wide sumo stance and hand position. | HOLD — exact stance variant unconfirmed. |
| 222 | Facepull | The sampled sequence shows the arms reaching forward/horizontally; a clear rope-to-face pull and external-rotation finish are not established. | HOLD — possible title/action mismatch; do not label as face pull yet. |
| 349 | Lateral Rows on Cable, One Armed | The sequence looks much more like a one-arm cable lateral raise/abduction than a row. | HOLD — likely naming/movement-family mismatch; retain original metadata and inspect full playback before remapping. |
| 374 | Leg Presses (wide) | Leg-press machine is clear, but the foot placement does not conclusively demonstrate a deliberately wide stance from these views. | HOLD — wide-stance distinction unproven. |
| 570 | Shoulder Shrug | The clip appears to show a barbell held at the thighs, but sampled frames do not clearly show a shrug cycle; API exercise metadata says bodyweight/no equipment. | HOLD — movement and equipment metadata conflict; inspect complete motion and source record. |
| 615 | Squats | A squat movement is visible in a rack/machine setup; the equipment/setup fields in the API record do not clearly align with the video. | HOLD — squat family is plausible, but reconcile equipment metadata before mapping. |
| 1773 | Legend Incline Bench Press | The video clearly shows a plate-loaded/machine incline chest press, not a free barbell incline press. “Legend” may refer to a machine/brand label. | HOLD for title normalization; likely keep as **incline machine chest press** if the source exercise record confirms it. |

## Comparison and retention policy

- Do not delete, merge, or overwrite any of the 21 source records.
- The 13 priority records are mostly equipment/stance/unilateral variants that can expand the exercise bank without pretending they are wholly unrelated movement families.
- Strong overlaps with existing records must be labeled as variants, not discarded automatically.
- Keep the eight HOLD records intact until their names, equipment and full movement are confirmed.
- Preserve all alternate video versions; this deep-review package contains one selected representative clip per exercise, and its manifest records alternate counts where available.
- Before app integration, review each candidate at normal speed for complete repetitions, controlled eccentric/concentric phases, camera visibility, correct target action, no misleading edits, and appropriate crop/framing.
- CC BY-SA 4.0 compliance must be reviewed per asset. Keep attribution and license notices, and assess share-alike obligations for adaptations/distribution. API metadata alone is not commercial-use clearance.

## Scope boundary

This is a research-only commit in `fitness-seh-galeh-test`, branch `research/exercise-library-audit-20261212`. No production application, production database, or student records were changed.


## Additional temporal sampling (13 priority + 8 HOLD)

After the first eight-frame contact sheets, a second pass extracted denser frames from every clip (approximately one frame every 2 seconds for priority candidates and every 3 seconds for HOLD candidates). This helps reveal changes in body position and camera cuts, but it remains sampled-frame review, **not full normal-speed playback**.

### Priority candidate refinements

- **ID 12 Seated Hip Adduction — retain as strong candidate.** Repeated seated machine position and inward/outward thigh movement are visible across the sequence.
- **ID 46 Barbell Lunges Standing — retain.** Barbell-on-back split-stance lunge pattern is visible. The clip shows a stationary lunge pattern, not a walking lunge.
- **ID 82 Bent-over Lateral Raises — retain, short-clip warning.** Bent-over rear-delt raise pattern is clear; duration is only 7.6s and the sampled sequence is brief.
- **ID 92 Biceps Curls With Dumbbell — retain.** Standing dumbbell curl pattern is visible. The exact alternation/side sequence and full range still need normal-speed check.
- **ID 211 Dumbbell Triceps Extension — retain.** Overhead dumbbell extension is clear; the video includes a camera/angle change, so inspect continuity and whether the cut interrupts a repetition.
- **ID 238 Fly With Dumbbells — retain provisionally, editing warning.** Supine dumbbell fly pattern is clear, but the 45.9s clip contains multiple camera/angle changes and appears edited. It may be less suitable for a short looping instructional asset unless trimmed carefully and the license permits adaptation.
- **ID 275 Hammercurls on Cable — retain as equipment variant.** Neutral-grip rope cable curl is visible. At 7.6s, verify that the full eccentric/concentric cycle is represented.
- **ID 567 Shoulder Press, Dumbbells — retain.** Seated dumbbell shoulder press is clear.
- **ID 655 Tricep Dumbbell Kickback — downgrade to HOLD / verify.** Bent-over dumbbell position is visible, but the sampled sequence does not clearly establish the elbow staying fixed while the forearm extends; do not map as a confirmed kickback yet.
- **ID 803 One Arm Triceps Extensions on Cable — retain provisionally.** Overhead cable triceps-extension position is visible; the precise one-arm execution and cable path need normal-speed confirmation.
- **ID 1509 Cable Tricep Kickback — retain.** Bent-over cable kickback setup and backward forearm extension are visible.
- **ID 1969 Single-arm cable pushdown — retain.** Unilateral cable pushdown is visible, with the free hand stabilizing against the machine.
- **ID 2669 Bent Over Dumbbell Rows (Two Arms) — retain provisionally.** Bent-over dumbbell row position and pulling pattern are visible; the exact bilateral synchrony and complete range need normal-speed confirmation.

### HOLD refinements

- **ID 367 Leg Curls (standing):** denser frames show a forward-supported, single-leg curl-machine setup. This may be a supported-standing leg curl; not enough to call it a prone/lying curl. Keep HOLD pending posture/metadata confirmation.
- **ID 630 Sumo Deadlift:** the sequence includes a barbell pull, but the stance does not convincingly establish a wide sumo setup. Keep HOLD.
- **ID 222 Facepull:** the sampled portion still shows arms extended forward; no clear rope-to-face finish is visible. Keep HOLD.
- **ID 349 Lateral Rows on Cable, One Armed:** the visible action strongly resembles a one-arm cable lateral raise/abduction rather than a row. Keep HOLD; possible source title mismatch.
- **ID 374 Leg Presses (wide):** feet appear around a conventional/near-shoulder-width placement rather than clearly wide. Keep HOLD.
- **ID 570 Shoulder Shrug:** the sampled sequence shows a standing person with shoulders apparently elevated/neutral but does not clearly show repeated shrug range. Equipment metadata mismatch remains. Keep HOLD.
- **ID 615 Squats:** squat movement is visible in a rack/smith-style setup; keep HOLD until the source equipment metadata is reconciled.
- **ID 1773 Legend Incline Bench Press:** clearly a machine/plate-loaded incline press, not a free-barbell incline press. Keep HOLD for title normalization and source-record confirmation.

### Updated decision counts

- 12 priority candidates remain in the carry-forward set.
- 1 former priority candidate (ID 655) is moved to HOLD for movement verification.
- 8 original HOLD candidates remain on HOLD.
- Total: 12 carry-forward candidates + 9 HOLD = 21 reviewed assets.

No source record or file was deleted, merged, renamed, or added to the app. These findings are still based on temporal frame sampling; no claim of full playback approval is made.
