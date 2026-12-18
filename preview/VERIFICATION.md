# Mathematical verification pipeline

Genome separates candidate generation, formalization, proof search and kernel checking. The XIV-E internal checkpoint reports a quadratic graph-expectation rediscovery and an exact second-difference identity checked by Lean, plus an orbital radius boundary. These are rediscoveries under assumptions, not novel theorems.

## Public reproduction example

The following is a newly authored illustrative formalization of the graph polynomial pattern, not the original private proof receipt. For a graph with independent edge probability p, the expected edge count is p*n*(n-1)/2 under the model assumptions. Its second finite difference is p. The algebraic consequence can be checked separately from the probabilistic model.

```lean
import Mathlib

theorem graph_second_difference (n p : ℝ) :
    p * (n + 2) * (n + 1) / 2 -
    2 * (p * (n + 1) * n / 2) +
    p * n * (n - 1) / 2 = p := by
  ring

#print axioms graph_second_difference
```

Save as GraphSecondDifference.lean in a configured Lean 4.19.0 / Mathlib v4.19.0 project and run lake env lean GraphSecondDifference.lean. This public example has not been compiled in this publication session; it is a reproduction target. The original private checkpoint reports successful kernel checks, but its exact proof artifacts require clearance.

## Acceptance pipeline

Record candidate and assumptions; freeze typed statement; generate proof candidates within budget; compile in an isolated verification environment; check kernel acceptance and allowed axioms; retain source, statement and toolchain hashes and diagnostics; reject unsupported or exhausted goals. No numerical fit or solver result substitutes for a formal proof. Kernel acceptance does not establish empirical validity or novelty.
