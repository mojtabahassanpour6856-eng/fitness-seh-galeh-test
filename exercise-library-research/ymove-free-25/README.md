# YMove — 25 free exercise videos (research import)

This folder stages the full 25-clip free set for evaluation and potential use inside the Fitness Seh Galeh app. All 25 records are retained; duplicates and suitability are intentionally left for coach review.

- Source page: https://ymove.app/free-exercise-videos
- Source files: https://github.com/ymove-app/exercise-api/tree/main/free-videos
- Format: MP4, 720p, portrait
- Attribution shown in-app: **Exercise video by Your Move** linking to https://ymove.app/free-exercise-videos

## License guardrails

YMove's free-video page permits commercial use inside an app, website, social media, adverts and client materials, but prohibits selling or redistributing the clips as a standalone product or video library. Keep these assets tied to the Fitness Seh Galeh app/research workflow; do not publish them as a separate video pack. The official free-video page currently asks for the credit line above.

## Import state

- All 25 MP4 files are now stored directly under `videos/` (49,833,794 bytes total).
- GitHub Actions successfully reconstructed the 3 split source files and verified all 25 MP4 files by checking their MP4 `ftyp` signatures.
- Original lossless base64 source parts remain under `.source-parts/` as recovery copies; they are no longer required for normal playback.
- No duplicate or unsuitable movement has been removed.
- Exact-name overlap flagged for later review: Barbell Back Squat, Dumbbell Lateral Raise, Lat Pulldown, Leg Press.
- All 25 entries remain `reviewStatus=pending` in `manifest.json`.
