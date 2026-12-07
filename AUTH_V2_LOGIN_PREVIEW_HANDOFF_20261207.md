# Auth V2 Login Preview Handoff — 2026-12-07

## Scope
Continue ONLY the approved Auth V2 login preview and the requested larger brand icon.
Do not rebuild the login UI. Do not change production repository, Supabase database, or real trainee data.

## Repositories
- Test mirror: https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test
- Production (DO NOT MODIFY): https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh
- Active branch: integration/auth-v2-ui-isolated-20261206
- Approved visual baseline: ea7f9cd8989a3db46db2e2b4709efac8a9b654f1
- Previous preview baseline: https://mojtabahassanpour6856-eng.github.io/fitness-seh-galeh-test/?v=ea7f9cd

## Requested visual change
Only enlarge the main brand icon at the top of the Auth V2 login page.
Do not change coach/trainee role images, cards, layout, login/recovery/registration behavior, or PWA home-screen icon.
File: auth-v2/src/components/ui/BrandLogo.tsx
Merged implementation commit: 0b55a6bdb18fe06552a00ed972015daf20d068b9
Large breakpoint: 96px frame (w-24 h-24) and image scale 1.3.
Earlier 80px attempt was not visually large enough.

## Build and deployment history
- Auth V2 isolated checks #43: success on 0b55a6b.
- Embedded Auth V2 bundle #37: success on 0b55a6b.
- Deploy #70: failed at Pages deployment because the artifact metadata had a duplicate-artifact issue after retry. Do not retry that old run.
- Manual workflow dispatch was enabled on the default branch by commit a47ef5badcabc3d8d250846a698c79aa3f2637d0.
- User successfully started fresh deploy run #72, run ID 47904268018, on commit 5777691dc586bf88548e6ef4085c6bcf63ab3fae.
- In run #72: deployment and published-file checks succeeded. Browser smoke test failed because HTML and service worker referenced a stale CSS filename.

## Exact CSS mismatch and repair now committed to test branch
The embedded JS bundle at auth-v2/dist/assets/auth-v2.js references:
- auth-v2/dist/assets/index-B3sXEV_e.css

But index.html and sw.js had stale references to:
- auth-v2/dist/assets/index-DbXDGyTK.css
- HTML preload also appended ?v=39

The actual CSS file present in the branch tree is index-B3sXEV_e.css.
Repairs committed sequentially on active test branch:
- index.html commit: 03fadfd3c4df3ae7a6d1916c4695f3303749b11d
- sw.js commit: 3e4b249964a2d553e3b20f1fc9016b28f63cf904
Changes:
- index.html preload points to index-B3sXEV_e.css?v=41
- sw.js precache points to index-B3sXEV_e.css
- service worker cache bumped from seh-shell-v40 to seh-shell-v41

No workflow run was detected for the latest push commit, likely because the GitHub App token does not trigger push workflows.

## Immediate next action
Ask user to run a NEW manual workflow dispatch (not Re-run) at:
https://github.com/mojtabahassanpour6856-eng/fitness-seh-galeh-test/actions/workflows/deploy-auth-v2-test.yml
Select branch:
integration/auth-v2-ui-isolated-20261206

Then inspect latest run in GitHub:
- deploy job must succeed
- Verify published Auth V2 files must succeed
- browser smoke test must succeed, including stylesheet load and 375px layout checks
Do not give the preview as final until smoke test passes.

## Expected preview after successful deployment
https://mojtabahassanpour6856-eng.github.io/fitness-seh-galeh-test/?v=3e4b249

## Safety and acceptance
- Test mirror only.
- No production edits.
- No database or real account login during automated smoke test.
- The smoke test is browser-only and should not sign into real accounts.
- After all automated checks pass, ask user to visually inspect only the main brand icon size at the top of login. The approved coach/trainee images and cards must remain as in baseline.
