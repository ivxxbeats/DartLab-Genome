# Round 22 paired solver replay

Replay the 4,000 solver cases from Round 20 using seed 172032 and identical
generation order. Both implementations run on each input (8,000 calls),
with alternating execution order, identical iteration caps and exact
certificate checks. Connected and disconnected consensus are reported
separately; topology rejection is not a convergence speedup. Timing is
single-run wall-clock measurement, not a controlled repeated performance
study. No memory comparison or new causal/queue/Ramsey validation in this
suite. Remaining 6,000 Round 20 fixtures are covered by the existing workflow.
No changes to original engines or knowledge pilot. Contributor guidance
remains in CONTRIBUTORS.md. No maturity promotion.
