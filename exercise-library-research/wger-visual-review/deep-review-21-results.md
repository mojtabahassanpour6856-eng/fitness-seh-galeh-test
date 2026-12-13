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
