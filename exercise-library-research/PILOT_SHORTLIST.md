# 10-Movement Pilot Shortlist

Source reviewed: `RepDB/exercise-dataset`, `exercises.json` on `main` (schema v3, 708 records; current source snapshot checked 2026-12-12).

**Important:** the free RepDB tier contains still WebP illustrations, not animated GIFs. These are candidate records for checking naming, equipment, muscle metadata and visual style only. No asset is copied into the app by this shortlist. Commercial in-app use requires the visible attribution "Exercise data by RepDB (repdb.co)"; the free license also prohibits republishing/repackaging the dataset as a dataset or API.

| Pilot movement | RepDB ID | Primary muscles | Secondary muscles | Candidate media |
|---|---|---|---|---|
| Barbell Bench Press | `bench-press` | pectoralis_major | anterior_deltoid, triceps_brachii | `images/flat/bench-press-start.webp`, `...-peak.webp` |
| Incline Dumbbell Press | `incline-db-press` | pectoralis_major | anterior_deltoid, triceps_brachii | `images/flat/incline-db-press-start.webp`, `...-peak.webp` |
| Cable Fly | `cable-fly` | pectoralis_major | anterior_deltoid | `images/flat/cable-fly-start.webp`, `...-peak.webp` |
| Lat Pulldown | `lat-pulldown` | latissimus_dorsi | biceps_brachii, posterior_deltoid, rhomboids | `images/flat/lat-pulldown-start.webp`, `...-peak.webp` |
| Seated Cable Row | `seated-cable-row` | latissimus_dorsi, rhomboids | biceps_brachii, erector_spinae, posterior_deltoid | `images/flat/seated-cable-row-start.webp`, `...-peak.webp` |
| Dumbbell Bicep Curl | `bicep-curl` | biceps_brachii | brachialis, forearm_flexors | `images/flat/bicep-curl-start.webp`, `...-peak.webp` |
| Cable Tricep Pushdown | `tricep-pushdown` | triceps_brachii | — | `images/flat/tricep-pushdown-start.webp`, `...-peak.webp` |
| Barbell Back Squat | `squat` | gluteus_maximus, quadriceps | erector_spinae, hamstrings | `images/flat/squat-start.webp`, `...-peak.webp` |
| Leg Extension | `leg-extension` | quadriceps | — | `images/flat/leg-extension-start.webp`, `...-peak.webp` |
| Lying Leg Curl | `leg-curl` | hamstrings | gastrocnemius | `images/flat/leg-curl-start.webp`, `...-peak.webp` |

## Review gates before accepting any movement
- Confirm equipment, execution path, range of motion and camera angle against a trusted coaching reference.
- Compare primary/secondary muscles with SMART Anatomy V2 muscle identifiers; do not map automatically from text labels.
- Check whether the movement already exists in the current 54-movement SMART bank; preserve its ID and use an alias/source mapping rather than duplicating it.
- For GIF/video, obtain a separate source with explicit commercial app + self-hosting rights. RepDB free tier does not supply motion files.
- Record provenance, exact license text/version, attribution, original file hash and optimized file hash.
- Only after approval, make optimized media copies and test on Android, constrained mobile data and offline cache.

## Media-source status
- hasaneyldrm GIFs: **blocked pending rights clearance**. Its README says media is © Gym visual; `NOTICE.md` says the repo does not grant media rights and directs reusers to Gym visual's terms / own license.
- RepDB free: **metadata + static illustration evaluation only**; no GIFs in free tier.
- yuhonas/free-exercise-db: **static photos only**. The repo says Unlicense, but image provenance is not fully established by that statement alone; verify original media rights before commercial shipping.
