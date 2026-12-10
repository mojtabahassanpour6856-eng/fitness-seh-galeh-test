# Finance and progress security contract tests

Run the dependency-free source-contract tests with:

    node --test tests/security/finance-progress-contract.test.mjs

The tests are intentionally expected to fail against the current application snapshot:
- Progress writes to weight_logs and body_analyses separately and sends a client-controlled marker.
- Receipt approval performs payment insertion, membership update, and receipt update as separate requests.

A green result is only a source-contract check. It does not prove PostgreSQL RLS, Storage authorization, transaction rollback, or idempotency. Those require disposable Supabase/local-Postgres integration tests with synthetic identities and fixtures. Never point those tests at production or real trainee records.

Required server-side contracts before these tests can pass:
- record_trainee_progress: active owner-trainee only; one transaction; no client-supplied authorization marker.
- review_trainee_payment_receipt: assigned coach only; pending-to-approved/rejected compare-and-set; payment, membership, and receipt state in one transaction; duplicate approval returns a safe idempotent result.
