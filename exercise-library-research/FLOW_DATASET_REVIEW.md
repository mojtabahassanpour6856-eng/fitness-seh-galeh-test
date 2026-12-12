# Flow Exercise Dataset — candidate motion pilot review

Reviewed source: https://github.com/ozansozuozgit/flow-exercise-dataset (main), 2026-12-12.

## Why this source is worth a controlled prototype
- 1,324 exercise records; 1,257 custom SVG animation sequences; 67 records have instructions only.
- Each animated exercise uses three static SVG frames with playback sequence `0 → 1 → 2 → 1` at 180 ms/frame.
- SVGs are transparent and approximately 8–20 KB per frame in the small sample inspected; three frames are roughly 25–50 KB before compression/transport. This is much lighter than many GIFs, but must be measured on a larger sample.
- Data/code are MIT with upstream attribution preserved. Custom SVG artwork is dedicated under CC0-1.0 **only to the extent of rights the publisher holds**.

## Critical provenance and coaching limitations
The repository's own NOTICE.md explicitly says:
- Only 13 original prompts remain for 1,257 animations; 1,244 prompt records are not retained.
- It does not claim independently verified clean-room origin or blanket third-party rights clearance.
- The CC0 dedication does not grant rights the publisher does not hold.
- No professional exercise-form review or certification is claimed.
- Artwork may omit equipment, misrepresent variants, or show imperfect form.
- The upstream-derived target/secondary muscle metadata has not received full professional review; inherited muscleGroup was omitted because it was unreliable.

**Decision:** promising for a visual/technical sandbox prototype only. Not approved for production/commercial release until provenance/rights are clarified and every selected movement passes coach review.

## Exact pilot candidates found in the 1,324-record JSON
| App pilot movement | Flow ID | Flow record name | Target | Equipment | Animation |
|---|---:|---|---|---|---|
| Barbell bench press | `0025` | barbell bench press | pectorals | barbell | 3 SVG frames |
| Lat pulldown | `2330` | cable lat pulldown full range of motion | lats | cable | 3 SVG frames |
| Dumbbell biceps curl | `0294` | dumbbell biceps curl | biceps | dumbbell | 3 SVG frames |
| Cable triceps pushdown | `0241` | cable triceps pushdown (v-bar) | triceps | cable | 3 SVG frames |
| Barbell squat | `0043` | barbell full squat | glutes | barbell | 3 SVG frames |
| Leg extension | `0585` | lever leg extension | quads | leverage machine | 3 SVG frames |
| Lying leg curl | `0586` | lever lying leg curl | hamstrings | leverage machine | 3 SVG frames |

## No safe exact match found in this first query
- Incline dumbbell press
- Cable fly
- Seated cable row

Do not substitute a different movement or equipment variant silently. Search the complete dataset and inspect candidate variants before mapping.

## Selected sample file measurements
Inspected SVG source text lengths (bytes) for three frames:
- ID 0025: 17,320 / 16,218 / 16,170
- ID 0023: 12,604 / 12,524 / 12,781
- ID 0043: 9,692 / 9,250 / 8,734
- ID 0813: 8,611 / 8,289 / 8,593
- ID 0390: 15,823 / 16,900 / 16,468

These are raw source-text lengths, not final gzip/Brotli transfer sizes. The app should load only the selected movement's three frames, not the entire dataset.

## Proposed next test (still isolated)
1. Build a standalone HTML preview outside production using only 0025 (barbell bench press), with 3 SVG frames and the documented 0→1→2→1 sequence.
2. Add pause/reduced-motion fallback and ensure the animation stops when not visible.
3. Review the actual rendered movement with the coach before judging form.
4. Measure raw, gzip/Brotli and mobile transfer sizes; compare on Android.
5. Test offline caching only for explicitly selected/pinned assets.
6. Map to a SMART V2 exercise ID only after reading the exact current SMART V2 bank; never infer IDs from muscle labels.
7. Keep all work in the research branch. No production app, Supabase DB, student data, or existing exercise bank changes.

## External source links
- Repository: https://github.com/ozansozuozgit/flow-exercise-dataset
- Notices: https://github.com/ozansozuozgit/flow-exercise-dataset/blob/main/NOTICE.md
- Artwork license: https://github.com/ozansozuozgit/flow-exercise-dataset/blob/main/ARTWORK-LICENSE
- Data JSON: https://github.com/ozansozuozgit/flow-exercise-dataset/blob/main/data/exercises.json

## Visual pilot review — Exercise 2330: Cable Lat Pulldown

- Source metadata: target lats; secondary muscles biceps, rhomboids, rear deltoids; equipment cable; movement pattern `pull_v`.
- Declared sequence: `[0, 1, 2, 1]`; frame duration: 180 ms.
- Source artwork files: three SVG frames, rendered successfully in GitHub Actions run [48960037907](https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/actions/runs/48960037907).
- Visual observation: seated rear three-quarter view; wide overhand grip; cable station, seat, and thigh restraint are depicted. The sequence clearly communicates overhead start and bar pulled toward upper chest.
- Preliminary form review: no grossly implausible pose is obvious at this resolution. The illustration does not provide enough detail to certify scapular depression/retraction, wrist alignment, elbow path, or trunk angle. Frame 01 and 02 are visually similar at a glance, so the perceived motion range may be limited.
- Decision: **conditional prototype pass only**. Keep in isolated research preview; do not use as a definitive coaching reference or production asset without coach approval and a closer comparison to a trusted technique video.
- Rights: the record declares CC0-1.0, but provenance/NOTICE explicitly state that clean-room origin and third-party clearance are not independently proven. This is not a production rights clearance.
- No production application, Supabase database, or trainee records were changed.

Preview file: `exercise-library-research/lat-pulldown-preview.html`.
