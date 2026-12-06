# AUTH V2 Host Mount Checkpoint — 2026-12-06

## Isolated host mounting implementation
Added `auth-v2/src/main.tsx` and `auth-v2/src/App.tsx`.

The V2 app now has an explicit host-mount strategy:
- When the legacy page contains `#authScreen`, V2 mounts inside that existing overlay, so the existing `finishLogin()` / coach V22 handoff can hide the entire React UI after successful login.
- The V2 UI and its CSS are mounted in a Shadow DOM. This isolates Tailwind preflight and the V2 theme from the rest of the legacy single-page app.
- A visually hidden legacy coach bridge preserves the exact DOM contract expected by `seh-coach-login-unified-v22`: `#coachLoginBox`, `#loginEmail`, `#loginPassword`, its button, and `#authError`.
- The bridge is used only by the coach adapter to invoke the existing V22 click owner. It does not implement authentication.
- If the V2 app runs standalone without `#authScreen`, it mounts into the regular `#root` element.

The V2 footer no longer exposes the preview ZIP download action in the embedded host shell.

## Important limitations / checks
- This checkpoint adds the mount source code to the isolated branch; it does NOT yet inject a production or TEST HTML script tag, publish a site, or replace the legacy screen.
- The actual legacy host still needs a controlled script include/build artifact and browser-level verification.
- `npm ci` timed out again in this environment. Therefore Vite build, full TypeScript typecheck, CSS asset URL resolution, and browser execution remain unverified.
- TypeScript transpile syntax checks pass for all local TS/TSX source files.
- No live Supabase call, database write, production change, or real trainee-data access occurred.

## Next gates
1. Complete the V2 source tree in the branch (including assets and all component dependencies).
2. Build the V2 entry bundle and verify CSS/font assets.
3. Add the script include only to the TEST branch HTML, retaining a reversible legacy auth fallback.
4. Run browser tests at mobile and desktop widths with synthetic TEST identities, including coach role rejection and trainee session verification.
5. Verify recovery with a TEST request through the existing Edge Function before issuing any preview link.
