# YMove — 25 free exercise videos (research import)

This folder stages the full 25-clip free set for evaluation and potential use inside the Fitness Seh Galeh app. All 25 records are retained; duplicates and suitability are intentionally left for coach review.

- Source page: https://ymove.app/free-exercise-videos
- Source files: https://github.com/ymove-app/exercise-api/tree/main/free-videos
- Format: MP4, 720p, portrait
- Attribution shown in-app: **Exercise video by Your Move** linking to https://ymove.app/free-exercise-videos

## License guardrails

YMove's free-video page permits commercial use inside an app, website, social media, adverts and client materials, but prohibits selling or redistributing the clips as a standalone product or video library. Keep these assets tied to the Fitness Seh Galeh app/research workflow; do not publish them as a separate video pack. The official free-video page currently asks for the credit line above.

## Import state

- 22 MP4 files are stored directly under `videos/`.
- 3 larger source files are preserved losslessly as base64 parts under `.source-parts/` because the GitHub connector's single-blob upload limit rejected their full payloads. Run `node assemble-ymove-videos.mjs` from the repository root to reconstruct them into `videos/`.
- No duplicate or unsuitable movement has been removed.
- Exact-name overlap flagged for later review: Barbell Back Squat, Dumbbell Lateral Raise, Lat Pulldown, Leg Press.
- All 25 entries have reviewStatus=pending in `manifest.json`.
