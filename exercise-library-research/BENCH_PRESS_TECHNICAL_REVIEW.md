# Barbell Bench Press SVG — technical review

Date: 2026-12-12  
Scope: isolated research preview only; no production application, Supabase, or trainee data changes.

## Source record

- Exercise ID: `0025`
- Name: Barbell Bench Press
- Target: pectorals
- Secondary muscles: triceps, shoulders
- Animation sequence: `[0, 1, 2, 1]`
- Frame duration: `180 ms`
- Frame files: `assets/0025/frame-00.svg`, `frame-01.svg`, `frame-02.svg`

## File-level measurements

| Frame | Source bytes | SVG path subpaths | Closed contours | Numeric path tokens |
|---|---:|---:|---:|---:|
| 00 | 17,320 | 107 | 107 | 4,876 |
| 01 | 16,218 | 89 | 89 | 4,548 |
| 02 | 16,170 | 92 | 92 | 4,530 |
| **Total** | **49,708** | **288** | **288** | **13,954** |

Each SVG has a 627 × 627 viewBox and one compound path. The frames use different path geometry and slightly different group transforms:
- frame 00: translate(0, 0)
- frame 01: translate(22.5, -1)
- frame 02: translate(6.5, 119)

This is enough to establish that the files are three separately drawn vector frames, not three identical files with a simple transform. It does **not** establish that the bar path, elbow angles, shoulder position, or anatomical form are correct.

## Preview implementation

- Isolated preview: `bench-press-preview.html`
- Playback cycle: 0 → 1 → 2 → 1
- Interval: 180 ms
- Manual frame controls and pause/resume included.
- Preview is not integrated into the app.

## Important review limitation

The current inspection is structural, not a coach-level visual/biomechanical sign-off. The upstream `NOTICE.md` says the artwork is stylized, can omit equipment or show imperfect form, and is not professionally certified. The per-exercise provenance record for ID 0025 says prompt evidence was not retained, no references were recorded, and this is not independent proof of clean-room origin or third-party clearance.

Therefore:
1. Do not use this artwork as approved exercise instruction yet.
2. Do not publish it in the production app or commercial library yet.
3. Do not assume the 180 ms display interval is a prescribed exercise tempo.
4. Do not convert to GIF until the visual sequence is approved and SVG-versus-GIF size/quality is measured in a reproducible local test.

## Next acceptance gate

A human visual review must confirm, frame by frame:
- recognizable bench, lifter, and barbell;
- consistent camera/viewpoint and body proportions;
- barbell travels along a plausible controlled path;
- elbow and shoulder positions remain plausible;
- no unexplained jumps, mirrored limbs, or missing equipment;
- sequence reads as one complete repetition.

If any item fails, reject this animation and search for a better source rather than repairing it blindly.

## Visual review of the rendered source frames

**Review status:** the three source SVG frames were successfully rendered to PNG in an isolated GitHub Actions run and visually inspected. This resolves the earlier limitation where only SVG path statistics were available.

### Observed pose sequence

- Frame 00: arms near extension, bar held above the torso.
- Frame 01: bar lowered toward the chest with elbows flexed.
- Frame 02: bar shown slightly lower/closer to the chest than frame 01.
- Declared sequence `[0, 1, 2, 1]` therefore presents a broad top-to-bottom-to-return progression. It is suitable as a simple three-pose loop, although the repeated middle pose is not a substitute for continuous motion.

### Visual / coaching assessment

- The exercise is immediately recognizable as a barbell bench press.
- The bench, bar, grip, and planted-foot setup are visually represented.
- No obvious gross pose contradiction is visible in these three static frames.
- The bar appears to move predominantly vertically in the illustration. The three frames do not establish a realistic full bar path or enough detail to verify scapular control, shoulder position, elbow tracking, wrist stacking, or exact touch point.
- The high-contrast white-on-transparent artwork is a stylistic choice, not evidence of exercise accuracy.

### Decision

**Conditional prototype pass only.** The asset can remain in the isolated research preview as a basic visual demonstration. It is not approved as a definitive biomechanical teaching reference or for production integration. Before that, a coach should approve the exact touch point, elbow angle, wrist alignment, shoulder/scapular position, and bar path against a trusted reference video or a better-documented animation.

### Reproducibility

The rendering workflow is `.github/workflows/render-bench-press-svg.yml`. The successful run is:
https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/actions/runs/48959687161

The generated artifact is named `bench-press-svg-visual-review`. It contains the three PNG renders and a contact sheet. The workflow is isolated to the research branch; no production app, database, or trainee records were changed.

### Cross-check against coaching references

The visual review was cross-checked against the NASM exercise-library description and the NSCA *Basics of Strength and Conditioning* manual:

- NASM describes a flat, stable bench setup, feet flat on the floor, a grip slightly wider than shoulder width, and controlled lowering.
- The NSCA manual specifically cues wrists aligned with elbows, forearms perpendicular to the floor at the bottom, and a bar path that moves down and slightly forward, then up and slightly back.
- The current three-frame illustration does not show enough intermediate motion or a sufficiently clear side-view bar displacement to verify that diagonal path. It also does not provide a front view for confirming bilateral wrist/forearm alignment.

References:
- NASM: https://www.nasm.org/resource-center/exercise-library/barbell-bench-press
- NSCA manual (bench press technique, PDF page 55): https://www.nsca.com/contentassets/116c55d64e1343d2b264e05aaf158a91/basics_of_strength_and_conditioning_manual.pdf#page=55
- Barbell Medicine technique overview: https://www.barbellmedicine.com/blog/how-to-bench-press/

This cross-check supports keeping the asset as a basic illustration only, not upgrading its approval status.
