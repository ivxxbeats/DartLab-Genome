# Anchored governance prototype

The event-chain helper detects modification, deletion, insertion and reordering
relative to an independently retained authenticated checkpoint. HMAC is symmetric
authentication, not a public-key signature or nonrepudiation. The caller must
retain the latest checkpoint and secret outside the registry; rollback to an old
valid checkpoint is not prevented without a trusted monotonic anchor.
Review MACs bind record, reviewer label and decision but do not establish identity.
Stale-source detection returns a transitive revocation candidate set; it does not
yet mutate the SQLite registry. Release remains denied. These helpers are not
wired into all release pathways. Production key custody, external anchor storage,
authenticated identities, durable append-only transactions and enforcement remain
required. Tests use synthetic keys only. No maturity or licensing clearance.
