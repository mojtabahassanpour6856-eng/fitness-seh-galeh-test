# Auth V2 Chrome 92 compatibility work — 2026-12-10

## Scope and safety
- Isolated branch: `fix/auth-v2-chrome92-compat-20261210`
- Base: `integration/auth-v2-ui-isolated-20261206`
- This work must remain in the test/mirror repository.
- Do not merge to the integration branch or deploy until the legacy-browser build and device checks pass.
- Do not modify production, Supabase, trainee records, authentication adapters, role images, or the host app/service worker as part of this compatibility task.

## Confirmed findings
- The current generated stylesheet is Tailwind CSS 4.3.5.
- The current toolchain is Vite 8.3.x with `@vitejs/plugin-react` 6.x and `@tailwindcss/vite` 4.x.
- Tailwind CSS v4 officially requires Chrome 111 or newer; Chrome 92 is outside its supported browser range.
- The current stylesheet contains modern CSS constructs including `@property`, `color-mix()`, and OKLab/OKLCH color functions. Existing local fallback rules do not make the entire v4 stylesheet compatible with Chrome 92.
- Current smoke tests run on the current Playwright Chromium and therefore do not establish Chrome 92 compatibility.

## Proposed compatibility implementation
1. Replace Tailwind v4 with Tailwind CSS 3.4.x and its PostCSS + Autoprefixer pipeline. Use the v3 directives in `src/index.css`, preserving all existing component utility class names and custom CSS.
2. Move the build toolchain to a Vite release whose build pipeline can target Chrome 92, with a matching React Vite plugin. Set the production JS target explicitly to Chrome 92 and define a Browserslist target for CSS prefixing.
3. Inspect the emitted JS for unsupported syntax and runtime APIs. A lower esbuild target does not polyfill missing Web APIs; add only justified polyfills if the actual bundle requires them.
4. Regenerate and commit `package-lock.json` with the selected exact dependency versions. CI must continue using `npm ci`.
5. Add a dedicated legacy-browser build/audit job. It must inspect the emitted CSS for v4-only constructs and run a real Chrome 92 browser test if a reproducible Chrome 92 runner is available.
6. Retain the current modern-browser smoke tests and all current auth/session bridge checks. No real sign-in should be attempted in CI.

## Important qualification
Tailwind v3's documentation describes support/testing against current stable browsers; it does not promise every feature works in Chrome 92. The actual generated stylesheet must be inspected and tested on Chrome 92. Do not describe the migration as complete based only on changing package versions or passing a modern Chromium test.

## Current status
- A dedicated isolated branch has been created from the current mirror integration branch.
- No application source, dependency manifest, lockfile, deployment workflow, service worker, authentication code, or production resource has been changed in this preparatory commit.
- Next implementation step is the coordinated dependency + CSS pipeline migration and lockfile regeneration, followed by build and browser validation.
