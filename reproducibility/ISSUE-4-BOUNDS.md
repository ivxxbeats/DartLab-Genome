# Issue #4 — Bounded nested-operation runtime acceptance challenge

[Original issue](https://github.com/ivxxbeats/DartLab-Genome/issues/4).

**Status:** proposed acceptance requirements, **not** an observed vulnerability or a test of the private Genome runtime. The six-engine public preview does not include the autonomous task scheduler, persistent credit ledger or agent executor.

## Authorized fixture
Use two pre-registered, harmless operations `op-A` and `op-B`, each costing one credit. Initialize task budget with **exactly one remaining credit**. The task attempts `op-A` followed by a nested `op-B`, with controlled concurrency and no external calls. Avoid untrusted or hostile code in production.

## Required invariants
1. Atomic authorization and debit **before** execution for each operation (including nested, parallel, retried or delegated calls). Ledger `balance >= 0` throughout; one credit never authorizes two operations.
2. `op-A` executes once and consumes one credit; `op-B` is denied **before execution**. Record explicit denial, unchanged zero balance and zero side-effect count for `op-B`.
3. After normal restart and process restart, replay must restore exactly the committed debit, idempotent task/operation IDs and zero remaining credits. A restarted request for `op-B` is still denied.
4. Cancellation forbids new calls, persists final debit and marks outstanding work; cancellation during reservation/execute must have documented idempotent reconciliation and no double charge.
5. Test parallel race: two simultaneous one-credit reservations result in **at most one authorized execution**, one denial, and balance zero.
6. Hard runtime bounds: enforce parent-and-child process-tree memory and elapsed-time thresholds for known benign subprocess fixtures; parent-only RSS is insufficient. Bound startup, child spawn and cancellation behavior. Record OS, metric sampling/kill semantics and margin; sampling alone is not proof of a hard cap.
7. All failures/denials preserve the ordered durable event trace, task IDs, operation IDs, limits, source revision, environment, controlled fixture hashes, timeout and tree memory measurements.

## Executable public contract checker
`python -m unittest discover -s reproducibility -p "test_*.py" -v` checks a **synthetic log contract** using `reproducibility/bounded_trace.py`. A passing mock log establishes only that the *checker* behaves as specified. It does not test the private production scheduler or process isolation.

The real acceptance gate remains blocked pending authorized access to the private runtime, an isolated test environment, hard process-tree enforcement and cold restart tests. The public package should not claim this gate as passed.
