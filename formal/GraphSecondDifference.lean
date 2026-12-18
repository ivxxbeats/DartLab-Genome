import Mathlib

-- Public illustrative theorem from preview/VERIFICATION.md.
-- Algebraic identity only; not a verification of the probabilistic graph model.
theorem graph_second_difference (n p : ℝ) :
    p * (n + 2) * (n + 1) / 2 -
    2 * (p * (n + 1) * n / 2) +
    p * n * (n - 1) / 2 = p := by
  ring

#print axioms graph_second_difference
