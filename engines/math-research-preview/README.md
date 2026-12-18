# Mathematical research preview (development)
Experimental, separate from the six-engine bounty release. No maturity award is implied.

Run `python -m pip install -r requirements.txt` and `python -m unittest discover -v` in this directory.

- graph_research: simple undirected graphs, planarity via NetworkX, labeled permutation lifts (not exhaustive unless the entire reported candidate count is consumed), local cover verification, degrees/components/triangles and small graph isomorphism.
- sequence_research: greedy sum-free and three-term arithmetic-progression-free prefixes, exact rational densities, finite constraint checks. These are examples, not a solver for arbitrary greedy sequence conjectures.
- evidence: source/input/output hashes and quarantined computational observations. Hashes detect changes against a trusted digest, not authenticity or truth.

Validation policy for all preview engines: determinism, parameter influence, implementation audit, theory, numerics, independent reference, statistics, empirical, adversarial, performance, regression, licensing and human review. Each requires scoped evidence or justified non-applicability. Missing evidence is not a pass. No automatic maturity promotion. The new CI runs smoke and analytical checks only; it does not enforce the full release policy yet.

NetworkX 3.4.2 is a new dependency; verify its BSD license and notices before distribution. No dependency license approval is claimed here.

Outstanding: original six-engine evidence integration, independent reference checks, resource benchmarks, full graph invariants, generic exact arithmetic, dependency/circularity tracking, revocation, signed review and enforced release gates. Do not use this preview as a formal proof or claim asymptotic results from finite searches.
