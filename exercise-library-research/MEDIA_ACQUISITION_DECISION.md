# Media acquisition decision — RepDB vs Gym visual (2026-12-12)

## RepDB free tier: rights and practical limits
Reviewed the current canonical `LICENSE-DATA.md` and README.

- The 708-record free dataset and its 512×512 flat WebP images are licensed for personal and commercial use **inside applications**, with visible attribution: "Exercise data by RepDB (repdb.co)".
- Resizing, cropping and recolouring are expressly allowed for in-app use.
- Do not republish, resell, or repackage the dataset (or a modified/derived dataset) as a dataset, repository, or API. Keep any use limited to app functionality; do not commit the complete dataset or bulk media library into a public source repository.
- Do not use the images as input/reference/conditioning for generative AI or style transfer.
- `premium-samples/` animations are evaluation-only and are not allowed in production.
- The free tier contains still poses, not real animated exercise GIFs.

## RepDB Standard
The current README advertises:
- 708 exercises, 551 looping animations.
- Animated WebP masters, plus GIF and MP4 copies.
- Standard listed at USD 499 one-time; optional female character add-on listed at USD 99.
- Standard says no attribution requirement.
- Paid preview animations in the public repository remain evaluation-only.

**Decision:** do not buy yet. First ask RepDB for written confirmation that the license permits commercial use in our Iranian fitness app, self-hosting on our own storage/CDN, offline caching by app users, and distribution of the media as app assets. Confirm whether female add-on covers all 551 animations, the actual delivery package, and whether any recurring fees or territorial restrictions apply. Payment feasibility from Iran must be confirmed before purchase.

## hasaneyldrm/exercises-dataset
Its `NOTICE.md` confirms:
- GIFs and thumbnails are © Gym visual.
- Redistribution in that repository is under separate written permission.
- 180×180 resolution and visible attribution requirements apply.
- The repository itself does not grant new rights to use those media; users must review Gym visual terms and obtain their own license where required.

**Decision:** metadata may be evaluated separately under its stated MIT license; do not use its GIFs in our app until Gym visual grants explicit permission for our commercial app, local hosting, and offline caching.

## Current recommendation
1. Use RepDB free only as a candidate source for selected static illustrations/metadata during isolated prototyping; if later shipped, include its required attribution and respect its in-app-only restriction.
2. For real animation, compare RepDB Standard sample quality and ask for written self-hosting/offline rights before spending money.
3. In parallel, seek an explicitly redistributable/openly licensed animation set. Do not assume GitHub visibility means media reuse rights.
4. Do not use any paid preview animation in production.
5. No files, code, production app, Supabase data, or student records changed by this audit.

## Pilot visual shortlist
The 10 movement IDs in `PILOT_SHORTLIST.md` remain candidates only. Current RepDB free assets can support a static start/peak comparison; they cannot satisfy the requested moving GIF test. A true motion pilot must wait for a licensed animated asset source.
