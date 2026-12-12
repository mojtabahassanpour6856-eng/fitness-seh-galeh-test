# Exercise Library Research — 2026-12-12

## Scope and safety
- Research-only branch. No production repository, production app, Supabase database, student records, or existing exercise-bank behavior is changed.
- Do not replace or rewrite SMART Anatomy V2. Preserve its current IDs and 54-movement bank; future work must map external records to existing IDs or add reviewed aliases.
- No media is approved for commercial release until its actual media-rights license is verified.

## Initial source audit

### hasaneyldrm/exercises-dataset
- Advertises 1,324 exercises, JSON metadata, GIFs, and 180x180 thumbnails.
- Important license finding: the repository's MIT license covers code/data structure/instruction text, NOT the GIF/image media.
- `NOTICE.md` states media is © Gym visual, requires attribution and 180x180 distribution, and directs reusers to Gym visual terms / obtain their own license where required.
- Decision: do not copy its GIFs into the app or redistribute them until written commercial reuse permission for our app and hosting/CDN use is confirmed. Metadata can be evaluated separately under its stated MIT terms, retaining notices.

### RepDB/exercise-dataset
- Free tier: 708 exercise records and 1,231 512px WebP illustrations; no animated GIFs in the free tier.
- Its free-tier data license permits commercial in-app use with visible attribution, but prohibits republishing/repackaging the dataset as a dataset/API.
- Paid Standard is advertised as including 551 animated clips, GIF/MP4 copies and a one-time price; review the complete current contract, delivery terms, branding rights and availability/payment feasibility before purchase.
- Decision: strong candidate for metadata and still-image evaluation; not a source of free production GIFs.

### yuhonas/free-exercise-db
- Candidate for supplementary exercise names, instructions and static image references.
- Verify current repository license and each image's provenance/rights before shipping media.

## Pilot plan
1. Select 10 high-frequency exercises already represented in SMART V2.
2. Compare source media against the actual movement, joint path, camera angle, body proportions, and muscle emphasis.
3. Record source URL, source ID, media format, dimensions, frame count, original bytes, optimized bytes, license evidence, attribution requirement, and review status.
4. Optimize copies only after rights clearance; preserve the original source asset and compare visual quality before/after.
5. Test on Android and Iranian mobile/home networks; test offline cache behavior separately.
6. Keep all pilot files and metadata isolated from production until explicitly approved.

## Acceptance criteria
- Clear commercial in-app and self-hosting/CDN rights for every shipped media file.
- Biomechanically acceptable execution and correct equipment/target muscles.
- No broken source dependencies or mandatory third-party API calls.
- Practical mobile file size without visible motion degradation.
- Stable mapping to SMART V2 IDs; no silent overwrites of existing exercise records.
