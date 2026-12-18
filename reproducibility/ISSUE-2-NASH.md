# Issue #2 — Exact Nash payoff comparisons

[Original issue](https://github.com/ivxxbeats/DartLab-Genome/issues/2).

**Evidence class:** private audit report; underlying private source and failing public reproduction have not been cleared. The public v0.1.0-preview publishes a *regret-matching approximation*, not the full private Nash engine.

## Exact oracle
Let `a = 2**53` and `b = a + 1`. In a two-row, one-column payoff matrix `[[a], [b]]`, the second row is the unique maximizing best response; reverse rows and the first becomes best. A float conversion can turn `a` and `b` into equal values, so a comparator based on coerced floats cannot establish this ordering.

## Public code boundary
The released `regret_matching.regret` rejects any numeric input with absolute magnitude greater than `1e9` **before** iterating. See `engines/six-engine-preview/test_nash_boundary.py` for executable rejection regressions and an exact Python-integer oracle. These checks do **not** validate or repair the private Nash implementation, nor do they provide exact equilibrium computation.

## Acceptance for private engine (future, after source clearance)
1. Document supported payoff types and numeric bounds. Preserve integer/rational comparisons exactly within declared bounds, **or** reject values that cannot be handled correctly *before floating-point conversion*.
2. Confirm unique best responses for both row orderings at `(2**53, 2**53+1)`; add negative-payoff and scale/boundary variants.
3. Compare independent exact `int` / `fractions.Fraction` oracle against the engine's own choice and diagnostics.
4. Run end-to-end regression on actual authorized private implementation; retain source revision, execution environment, seeds where applicable, expected/observed outputs and exit status.
5. Verify ordinary small payoff cases are unchanged; document tradeoffs and rejected ranges.

**Status:** public input-contract regression available for CI; original private issue remains open.
