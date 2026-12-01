# Smart Anatomy Experiment Safety Boundary

This experiment is intentionally isolated from the production application.

## Non-negotiable safeguards
- Work only on `experiment/anatomy-mesh-preflight-20261201` in `mojtabahassanpour6856-eng/fitness-seh-galeh-test`.
- Never commit, merge, deploy, or copy experimental output to `fitness-seh-galeh` (production).
- Never edit real trainee, coach, payment, health-report, or Supabase records.
- Mesh acquisition and audits are read-only. Do not weld vertices, merge components, rewrite faces, or alter source atlas/chunk data.
- Generated SVGs and reports are candidates for review only; they are not production anatomy assets.
- Preserve the four-view 2D preview (male front/back and female front/back) as the sole active anatomy review target. Do not substitute the 3D/lab prototypes.
- Any future transfer to the main app requires explicit user approval after preview review.

## CI permissions and execution
The preflight workflow uses `contents: read`, checks its repository and branch at runtime, and has cancellation disabled so a later push cannot silently cancel an active audit. It downloads source assets into the runner workspace and uploads diagnostic artifacts only.

## GitHub repository settings
GitHub branch protection/rulesets are account-level repository settings. The connected GitHub access available to this workflow can inspect public repository state but cannot create or enforce an administrative branch-protection ruleset. An administrator should enable required status checks and block direct pushes to the protected branch in GitHub Settings before production use.
