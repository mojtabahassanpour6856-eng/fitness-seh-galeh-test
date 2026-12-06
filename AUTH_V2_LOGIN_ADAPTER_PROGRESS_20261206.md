# AUTH V2 Login Adapter Progress — 2026-12-06

## Scope
Isolated TEST branch only: `integration/auth-v2-ui-isolated-20261206`.
No production files, production database, TEST database, or trainee records were changed.

## Existing mirror contract inspected
- Trainee authentication must call `window.sehTraineeSignInWithPassword(phone, password)`.
- The returned Supabase session must be installed with `AUTH_SUPABASE.auth.setSession({access_token, refresh_token})`.
- The session must be read back and its user ID compared with the returned user ID before `window.finishLogin(user)`.
- Coach authentication is owned by the existing `seh-coach-login-unified-v22` click handler. It performs Supabase password sign-in, reads the profile, rejects non-coach roles, reveals the coach dashboard, and emits `seh:coach-login-complete`.
- Registration is intentionally not connected: the V2 registration form does not yet have a proven mapping to the mirror's real membership-request and approval contract.

## Added in this checkpoint
- `auth-v2/src/services/mirrorAuthAdapter.ts`
  - Trainee: uses the existing phone/alias helper, installs and verifies the returned session, then calls the existing finishLogin handoff.
  - Coach: fills the legacy hidden input fields and clicks the existing coach button so the V22 single-owner handler remains responsible for authentication and role checks. It waits for the existing completion event and checks the dashboard handoff.
  - Registration methods fail closed rather than writing prototype data or passwords to local storage/database.

## Local source integration prepared
In the extracted source workspace, the login screens were refactored to stop showing PrototypeNotice after successful authentication and instead invoke the existing dashboard handoff. App.tsx was switched from mockAuthAdapter to mirrorAuthAdapter. These local changes have syntax-transpile checks, but the full UI source bundle has not yet been committed as a complete Vite project in this branch.

## Tests
- TypeScript transpile syntax checks: PASS for App, both login screens, adapter, recovery screen, and shared types.
- Mock trainee adapter test: PASS — phone login → setSession → same-user session verification → finishLogin.
- Mock coach adapter test: PASS — delegates through the existing V22 click owner and waits for `seh:coach-login-complete`.
- No live Supabase request was made.
- Full project typecheck/build is NOT verified; dependency installation previously timed out and this branch's `auth-v2/` directory remains a partial patch, not a deployable app.

## Remaining gates
1. Commit the complete V2 source tree and the locally refactored login screens/App as a coherent isolated project.
2. Mount the React root inside the existing `#authScreen` shell so the legacy handoff can hide the auth overlay without leaving a React overlay behind.
3. Verify the exact browser event/DOM handoff with synthetic TEST accounts.
4. Reconcile V2 registration with the real mirror membership workflow before enabling it.
5. Run full install, typecheck, build, and mobile regression checks before issuing any preview link.

**No production release or real-account test is authorized by this checkpoint.**
