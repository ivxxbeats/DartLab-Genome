# Local benchmark evidence admission

The registry workflow reruns causal and uncertainty fixtures, compares full reports
against local replay, records source hashes and stores quarantined evidence in SQLite.
A failed regression causes the workflow to fail after storing evidence.
Source drift is checked when evaluating blockers; it does not automatically revoke
records. The workflow artifact is not a durable shared production database.
Release is deliberately disabled until authenticated review and all required
validation layers are implemented. This is not a repository-wide enforcement gate,
branch protection rule, independent reference validation or licensing clearance.
No original competition engine changes or maturity awards.
