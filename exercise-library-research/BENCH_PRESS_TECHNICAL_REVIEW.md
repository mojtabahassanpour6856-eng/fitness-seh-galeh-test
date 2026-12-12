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
