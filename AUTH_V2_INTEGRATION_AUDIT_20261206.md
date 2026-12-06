# Auth V2 integration audit — 2026-12-06

Scope: source-level inspection only. No app code, database, migrations, secrets, or trainee data changed.

## Source package facts verified
- Uploaded ZIP: `fitness-seh-galeh-auth-v2.zip`
- SHA-256: `5d47305e9e32dce62273a8b55ec5d090016d24f9880e6fe05721b8a7252d17fb`
- 31 ZIP entries; integrity test passed.
- React 19 / TypeScript / Vite standalone prototype.
- `src/App.tsx` injects `mockAuthAdapter` into all five auth screens.
- `src/services/mockAuthAdapter.ts` simulates all auth and registration calls; it writes membership requests to localStorage.
- `src/components/auth/TraineeRecoveryScreen.tsx` contains hardcoded `PROTOTYPE_DISPLAY_CODE = '4829'` and a manual preview-only pending→approved action.
- `src/types/auth.ts` currently has no method to retrieve an approved code and `RecoveryResetPayload` has no recovery-code field.
- ZIP's own handoff confirms no Supabase SDK, backend integration, PWA manifest, or service worker in the prototype.

## Existing TEST mirror behavior verified on this branch

### Coach login
- Existing browser client: `window.AUTH_SUPABASE`.
- Coach sign-in is email/password using Supabase Auth.
- Profile is read from `profiles` by authenticated user ID and must have role `coach`.
- Current final coach handler is `seh-coach-login-unified-v22`; it publishes `window.loginApp`, enforces single-flight, checks role, reveals the coach dashboard, stores `window.authProfile`, and dispatches `seh:coach-login-complete`.
- This is not equivalent to calling Supabase sign-in and then showing a generic success toast. The existing dashboard/session handoff must remain authoritative.

### Trainee login
- Existing flow is not a plain `signInWithPassword({ phone })` call.
- The established function `window.sehTraineeSignInWithPassword(phone,password)` is called first.
- Its returned Supabase session is explicitly installed with `AUTH_SUPABASE.auth.setSession({access_token,refresh_token})`, then verified via `getSession()`.
- The flow calls `window.finishLogin(data.user)`; that routes phone-authenticated users to `setupTraineeAuth(user)`.
- `setupTraineeAuth` matches the authenticated phone to a trainee row, handles legacy phone formats, rejects duplicate matches, enforces `approval_status === 'active'`, handles `must_change_password`, links `auth_user_id` when appropriate, and initializes the trainee dashboard.
- Preserve this full chain. Do not substitute a direct client-side phone/password call or a new identity mapping.

### Registration
- The current mirror registration is a pre-existing phone/name/schedule membership request flow (`registerTraineePhone`), not the same contract as the V2 seven-part form.
- V2 requires age, height, weight, goal, experience, preferred days/time, notes, password and confirmation.
- The inspected mirror form does not prove that these additional fields have an approved destination or that a trainee-created password is supported during request submission.
- Therefore V2 registration cannot safely be wired by simply forwarding all fields or inserting a new table. Keep the existing registration backend behavior until its exact implementation/schema/approval workflow is mapped. Do not store passwords in request rows.

### No-SMS recovery
- Existing trainee UI creates a 256-bit random browser claim and UUID request ID, stores them in `sessionStorage`, then invokes Edge Function `trainee-password-recovery-preauth`.
- Supported pre-auth actions are `request`, `code`, and `reset`.
- The `request` action is generic (does not reveal account existence), applies IP/phone rate limits, matches one active trainee record, and stores only keyed claim hashes.
- The `code` action returns the approved code only when the same browser claim is presented and the code is approved, valid, and within the expiry window.
- The `reset` action verifies the code server-side and runs the single-use password-reset lease flow. Ambiguous Auth outcomes fail closed and require reconciliation; they must not be automatically retried.
- Coach list/review is a separate JWT-protected `trainee-password-recovery` function. Coach can approve/reject but must not receive the code.
- The existing UI says no SMS; do not add SMS or email delivery.
- The existing UI stores claim material in sessionStorage. Any V2 adapter must preserve this browser-bound behavior; do not move claim secrets to localStorage, URL, logs, or server-readable coach UI.

## Adapter contract mismatch — required before integration
The prototype's current `AuthServiceAdapter` is insufficient for the real mirror:
1. `requestTraineeRecovery` only returns pending/approved; it has no explicit same-browser approved-code retrieval operation.
2. `RecoveryResetPayload` has no recovery code, request ID, or browser claim context.
3. `PrototypeAuthResult` hardcodes `isPrototype: true`; connected success needs a real result/callback that lets the host app hand off to its existing authenticated session.
4. Registration payload differs from the established mirror registration contract.
5. V2 components currently show prototype result notices instead of invoking host-app authenticated navigation.

Do not weaken the existing security flow to fit the prototype types. Extend the adapter contract deliberately and add an explicit host integration boundary.

## Safe implementation sequence
1. Keep all work under an isolated `auth-v2/` path; do not change `index.html`, the existing login scripts, service worker, or deployed entry point yet.
2. Add the V2 UI and assets as isolated source; remove mock adapter and hardcoded preview-only recovery controls from the connected build.
3. Implement host bridge methods that delegate to the exact existing mirror functions:
   - coach: call the existing `window.loginApp` and observe `seh:coach-login-complete` / verified auth state;
   - trainee: call `window.sehTraineeSignInWithPassword`, install and verify its session, then call `window.finishLogin`;
   - recovery: use the existing pre-auth function actions and the same browser-held claim lifecycle;
   - registration: do not wire until the old registration function, its backend writes, and field compatibility are fully audited.
4. The V2 screen must mount in an isolated host container only after the bridge contract and host navigation lifecycle are tested. Do not run duplicate auth handlers in parallel.
5. Add the GitHub Pages subdirectory base path and local fonts/images. Do not add a second service worker or change the current app shell cache as part of this isolated stage.
6. Run typecheck, production build, static secret/mock-code scans, and browser integration tests with synthetic TEST accounts.
7. Only then publish a dedicated preview. No Production repo, Production Supabase, real trainee data, or TEST main changes without separate approval.

## Current decision
Source review confirms that direct substitution of `mockAuthAdapter` with a guessed Supabase adapter would break established behavior and could weaken recovery security. No integration code has been changed in this audit. The next coding unit is an isolated host bridge + adapter contract for coach login, trainee login, and recovery; registration remains gated pending its own backend mapping.
