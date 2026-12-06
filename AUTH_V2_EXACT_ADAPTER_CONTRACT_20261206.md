# Auth V2 exact adapter contract — 2026-12-06

This is a source-derived contract for the next isolated implementation. It does not authorize or perform changes to the app entrypoint, Supabase, or production.

## 1. Confirmed V2 UI behavior and blockers

Inspected the uploaded ZIP directly (31 files; archive integrity passed).

- `App.tsx` passes `mockAuthAdapter` to all four workflow screens.
- `CoachLoginScreen.tsx` and `TraineeLoginScreen.tsx` always render `PrototypeNotice` after adapter success. They have no host-app success callback, so a real login would still stop on a prototype result screen rather than enter the app.
- `TraineeRecoveryScreen.tsx` verifies the entered code locally against hardcoded `PROTOTYPE_DISPLAY_CODE = '4829'`; the code is not supplied by the backend. Its request handler only moves to `pending`, and the pending view exposes a fake preview-only approval button.
- V2 recovery reset payload has no recovery-code field, request ID, or browser claim.
- V2 recovery UI and validation allow a 6-character password. Existing mirror recovery enforces 8–128 characters server-side. V2 must be aligned to 8–128 before it can be connected.
- V2 registration also allows a 6-character password, but the actual membership-request backend contract remains unverified. Do not connect this form yet.
- V2 registration submits age, height, weight, goal, experience, preferred days/time and notes. The existing mirror registration screen submits only full name, phone, weekly sessions, training days/time, and a password field to an Edge Function. The inspected client comment says the membership request is sent without password. The backend function source was not found at the guessed repository path, so its schema and password behavior are NOT verified. Do not create or assume a new table/API.

## 2. Exact existing mirror login handoff

### Coach
- Client: `window.AUTH_SUPABASE`.
- Authenticate with `AUTH_SUPABASE.auth.signInWithPassword({email,password})`.
- Then call the existing `window.finishLogin(data.user)` to preserve profile-role checks and the current coach dashboard initialization.
- The existing coach handler `seh-coach-login-unified-v22` also has single-flight handling and emits `seh:coach-login-complete`. The bridge must serialize login attempts and must not run a second parallel sign-in.
- Successful handoff is confirmed by the existing app's auth UI/profile state, not by a mock notice.

### Trainee
- Normalize Iranian mobile to `+989xxxxxxxxx`.
- Call `window.sehTraineeSignInWithPassword(phone,password)`; it derives the deterministic internal email alias and has a controlled legacy Phone Auth fallback.
- Require returned user and both session tokens.
- Install session with `AUTH_SUPABASE.auth.setSession({access_token,refresh_token})`.
- Verify `AUTH_SUPABASE.auth.getSession()` user ID matches returned user.
- Call `window.finishLogin(data.user)`; this invokes `setupTraineeAuth` for phone identities, including duplicate-match, active-membership, profile-link, and trainee dashboard checks.
- Never replace this with direct phone/password Auth or client-side trainee-table matching.

## 3. Exact existing no-SMS recovery protocol

The existing implementation is in `index.html` under `SEH_PASSWORD_RECOVERY_UI_20261017`, and the pre-auth Edge Function is `supabase/functions/trainee-password-recovery-preauth/index.ts`.

### Browser claim lifecycle
- Storage key: `seh_trainee_recovery_claim_v1`.
- Storage: `sessionStorage` only (not localStorage).
- Generate `request_id = crypto.randomUUID()` and 32 cryptographically random bytes as base64url `claim_token`.
- Persist `{request_id, claim_token, phone}` in the same browser session.
- Reuse only when the stored claim phone matches; otherwise create a new claim.
- Clear claim only after successful reset.

### Request
Invoke `AUTH_SUPABASE.functions.invoke('trainee-password-recovery-preauth',{body:{action:'request',phone,request_id,claim_token}})`.
A generic response is returned so the endpoint does not disclose whether an account exists. The UI must not infer account existence or claim a request definitely exists for a particular trainee.

### Fetch approved code
Invoke `...preauth` with `{action:'code',request_id,claim_token}`.
Only the same browser holding the valid claim can fetch the code, and only after coach approval. The code is not shown to the coach. The UI must provide an explicit "دریافت کد پس از تأیید مربی" action and show only the server-returned code; never display a fixed code.

### Reset
Invoke `...preauth` with `{action:'reset',request_id,claim_token,code,new_password}`.
The server enforces a four-digit code, 8–128 character password, attempt limits, claim expiry, one-time reset lease, and fail-closed handling of uncertain Auth outcomes. On confirmed success, clear the claim and code/password fields. Do not auto-retry ambiguous reset results.

### Coach review
Invoke the separate JWT-protected `trainee-password-recovery` function:
- `{action:'list'}` for requests belonging to the authenticated coach's trainees.
- `{action:'review',request_id,decision:'approve'|'reject'}` for review.
The coach response must never include the recovery code.

## 4. Required V2 UI refactor before any bridge can be wired

1. Replace `PrototypeAuthResult` as the real-login success contract with an explicit callback/result type that lets the host app close/unmount the auth UI after successful session handoff.
2. Add `onLoginSuccess` to both coach and trainee login screens; remove the success path that renders `PrototypeNotice` for real adapter mode. Keep prototype behavior only in an explicitly isolated demo build, not in connected app.
3. Extend recovery adapter methods to:
   - request and preserve the browser claim;
   - fetch approved code on user action;
   - reset with the entered code and browser claim.
4. Refactor recovery screen so pending is not a fake approval transition. Remove hardcoded `4829`, the preview approval button, and local-only code validation. The UI should ask backend to fetch code; backend remains the sole authority.
5. Align recovery password validation and copy with 8–128 characters.
6. Registration stays disabled/unconnected until the real Edge Function source, database write target, approval flow, and treatment of password are verified. Never write the submitted password into a membership request row.

## 5. Host mounting / deployment boundary

The mirror is a legacy single-page HTML/JS app, while V2 is a standalone React/Vite app. The current V2 `App.tsx` is not mounted into the mirror, and its `window` is not guaranteed to contain the mirror globals if built/deployed as an independent page.

Therefore:
- First produce a standalone V2 build under an isolated subdirectory with the correct GitHub Pages base path and local assets.
- Then design a single host mount point in the mirror page, with a controlled mount/unmount lifecycle and a typed bridge to the already-loaded mirror globals.
- Do not use an iframe or separate-page assumption for the bridge without proving same-document access to the host globals.
- Do not alter legacy auth markup/scripts, service worker, app entrypoint, or deployment routing until the isolated bundle is built and its bridge contract is tested.
- Do not expose a preview URL until the real adapter is implemented and test cases pass.

## 6. Validation gates
- TypeScript check and production build.
- Static scan: no mock adapter import in connected entry, no hardcoded recovery code, no preview approval control, no service-role key, no secret values.
- Coach login success and wrong-role denial using synthetic TEST accounts.
- Trainee login using both current alias and supported legacy Phone Auth test identities; verify session identity and active approval gate.
- Recovery: request → pending → coach approval → same browser fetch code → reset success; verify different browser cannot fetch code; verify expired/invalid/reused code and rate-limit cases fail safely.
- Registration remains excluded from integration tests until its backend contract is proven.
- Confirm no production repo, production database, real trainee records, or TEST main branch changes.

## Status
Exact source-level contract is now mapped. No app code or database has been modified by this step. The next safe coding step is the UI callback/recovery adapter refactor in the isolated V2 source tree, followed by host bridge and build—not a direct replacement of the current login page.
