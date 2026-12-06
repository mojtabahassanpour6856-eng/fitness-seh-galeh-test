# Auth V2 durable handoff checkpoint

Updated: 2026-12-06
Repository: mojtabahassanpour6856-eng/fitness-seh-galeh-test
Working branch: integration/auth-v2-ui-isolated-20261206

## Source package received in ChatGPT conversation
- Original uploaded filename: fitness-seh-galeh-auth-v2.zip
- SHA-256: 5d47305e9e32dce62273a8b55ec5d090016d24f9880e6fe05721b8a7252d17fb
- Size: 1,382,573 bytes
- ZIP integrity: verified; 31 entries; no corrupt member.
- This checkpoint records provenance only; it does not claim the ZIP itself has been archived in this repository.

## Project facts confirmed from the ZIP
- Standalone React 19 + TypeScript + Vite prototype; not wired to Supabase or the live app.
- Main UI: src/App.tsx; screens in src/components/auth/.
- Auth interface: src/types/auth.ts (AuthServiceAdapter).
- Current adapter: src/services/mockAuthAdapter.ts (must be replaced by a real adapter).
- UI includes trainee login (Iranian mobile + password), coach login (email + password), full trainee membership request form, and trainee recovery flow.
- Recovery prototype includes the visible test code 4829 and a UI-only pending-to-approved shortcut. Both must be removed/disabled in the connected release.
- README and TECHNICAL_HANDOFF document the prototype and intended adapter boundary.
- Vite project currently has no PWA manifest or service worker.

## Existing mirror integration facts
- Mirror uses a legacy HTML/JavaScript application, not React.
- Existing branch contains auth-preview/connected-auth.js, which manipulates the legacy DOM. It is NOT the React V2 source and must not be mistaken for a completed React integration.
- Existing real auth behaviors must be reused through a carefully designed bridge/adapter, not reimplemented or replaced blindly.
- Preserve trainee mobile/password login and internal trainee identity mapping; preserve coach email/password login and Supabase session behavior; preserve existing registration request behavior.
- Production repository, Production Supabase, real trainee data, and credentials are strictly out of scope.

## Recovery security gate
The test mirror has a documented no-SMS pre-auth recovery implementation and release checklist. Before connecting V2 recovery UI, inspect the actual current mirror code, migrations, and Edge Functions. Do not copy the prototype's 4829 code, do not expose recovery codes to coaches, and do not invent a new recovery protocol from the UI handoff. Recovery must follow the existing TEST-only secure implementation and its browser-claim/coach-approval controls. No SMS provider.

## Required next actions
1. Inspect every source file in the attached ZIP (not only README snippets).
2. Inspect the exact current branch auth functions and recovery implementation.
3. Map each AuthServiceAdapter method to existing tested mirror behavior.
4. Implement the React UI in an isolated path with a real adapter; do not replace the legacy app entry point yet.
5. Add required local assets and dependency/build workflow; ensure base path works under GitHub Pages subdirectory.
6. Run typecheck/build and security/static checks.
7. Deploy preview only after integration checks; manually test on Android with synthetic TEST accounts.
8. Do not merge to test main or touch Production without separate explicit approval.

## Owner communication / continuity
The owner has limited ability to re-upload large ZIP files and conversations may close. Prefer using this GitHub branch and this checkpoint as the durable handoff. If the exact ZIP is not available in a future conversation, inspect the source files from the branch if they have been committed; do not ask for another upload unless essential source/assets are genuinely missing. Never claim the ZIP is stored in the Library: a Library upload was attempted on 2026-12-06 but failed because the user's Library storage limit was reached.
