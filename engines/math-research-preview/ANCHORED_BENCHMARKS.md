# Round 14 anchored benchmark integration

A parallel CI pathway runs the actual causal and uncertainty benchmarks, admits
their replay-checked evidence to the anchored SQLite registry and verifies
quarantine after reopening. The original benchmark workflow remains intact.
The random HMAC key is ephemeral and never uploaded; the archived checkpoint
cannot be independently authenticated after the job exits. It is a CI exercise,
not an external monotonic anchor or production trust service.

Tests exercise stale competing connections, duplicate registration rollback
and corrupted event rejection. They do not simulate simultaneous threads or
process crashes. Public-key reviewer identities, independently retained anchors,
production recovery and mandatory release integration remain outstanding.
No scientific release or maturity promotion is authorized.
