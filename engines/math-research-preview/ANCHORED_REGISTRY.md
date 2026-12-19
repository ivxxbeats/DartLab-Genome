# Transactional anchored registry integration

This alternative SQLite registry validates an externally supplied authenticated
checkpoint before each transaction, replays evidence dependencies, and commits
chained registration or stale-source revocation events atomically. Restart and
stale checkpoint rejection are covered by integration tests.

The caller must keep the latest checkpoint in independent monotonic storage.
Database commit and external checkpoint publication are not atomic; a crash
between them requires authorized recovery, otherwise operations fail closed.
This is not a migration of the existing benchmark registry and is not connected
to production release pathways. No public-key identity service, external anchor
deployment or release authorization is provided. Synthetic keys are test-only.
