# Registration Backend Contract Audit — 2026-12-06

Read-only inspection of the existing TEST mirror's Supabase Edge Function and host HTML. No function was invoked and no database or account was modified.

## Confirmed existing endpoint
Function: `trainee-registration-request`
Current deployed version observed: 13
`verify_jwt: false` (function performs its own input checks and uses server-side service role internally).

Accepted POST body fields:
- `full_name`
- `phone` (normalized to Iranian E.164)
- `weekly_sessions` (integer 1–7)
- `training_days` (non-empty string)
- `training_time` (strict `HH:mm`)
- `password` (8–128 characters)

The function:
- Applies a per-phone registration rate limit (5 requests per hour).
- Rejects existing trainee accounts and duplicate pending requests.
- Creates the Supabase Auth user server-side using the deterministic trainee email alias.
- Creates/locates the trainee profile and inserts a pending `trainee_registration_requests` record.
- Does not store the password in the membership request row.
- Returns a pending request ID/status; coach approval is handled by a separate existing workflow.

## V2 form mismatch — why registration remains fail-closed
The current V2 registration form includes extra fields (age, height, weight, goal, experience, notes) and a time-slot/custom-range UI. The existing endpoint does not accept or persist those fields and requires a strict `HH:mm` value.

We must not silently discard the extra profile data or invent a time value without adjusting the form and clearly explaining the supported fields. Therefore `registerTrainee` remains disabled in the V2 adapter for now. No V2 registration form data is written to localStorage or Supabase by this adapter.

## Next safe implementation
- Refactor the V2 registration UI to match the exact accepted request fields, or agree on a separate approved backend change to persist the additional profile fields.
- Use an actual time input (or an explicitly chosen time) so `training_time` is a valid `HH:mm`.
- Keep password transmission only in the HTTPS Edge Function request; never persist it in a client-side request object.
- Test using a dedicated synthetic TEST phone/account, then verify coach approval and first login.

No production changes, test database writes, real trainee data access, or live function invocation occurred.
