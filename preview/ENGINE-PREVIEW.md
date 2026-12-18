# First six computational engine previews

These specifications describe existing bounded implementations in the private XIV-E checkpoint. They are not executable distributions or independent certifications.

| Engine | Algorithm | Input | Output and limits |
|---|---|---|---|
| ai-regret-matching | Simultaneous full-information regret matching | Zero-sum payoff matrix up to 16 × 16; 1–10,000 iterations | Average policies and duality gap; approximate equilibrium, not exact proof |
| network-push-sum | Synchronous directed push-sum with self-loops | Up to 128 nodes, 4,096 edges and 1,000 iterations | Ratio estimates, mass and weight errors; disconnected graphs need not converge globally |
| math-ramsey-triangle | Exhaustive two-color search modulo color reversal | 3–6 vertices | Witness or exhausted search; not a Lean proof |
| graph-connectivity | Undirected connected-component traversal after node removal | Up to 10,000 nodes and 100,000 edges | Component sizes and largest fraction of original graph; not service availability |
| queue-mm1 | Stationary M/M/1 analytical formulas | Arrival and positive service rates | Utilization, stability, mean waiting and system time; no finite stationary means when unstable |
| Causal XIV | DAG backdoor gate, stratified standardization and inverse-propensity weighting | Declared assumptions, binary treatment, finite outcome, up to 10,000 rows | Conditional sample ATE or abstention; cannot establish unknown real-world assumptions |

## Reproduction targets

- Regret matching: diagonal payoff matrix with entries 3 and 1 has game value 0.75.
- Push-sum: strongly connected directed graph with initial values 0, 1, 8 has mean 3.
- Ramsey: a five-vertex witness exists; six vertices exhaust 16,384 colorings modulo reversal.
- Connectivity: removing an interior vertex of a four-vertex path leaves components of sizes 2 and 1.
- M/M/1: arrival 3 and service 5 yield utilization 0.6, queue wait 0.3 and system time 0.5 in consistent time units.
- Causal: synthetic treatment contrast with known effect, plus missing-overlap abstention.

These are proposed public reproduction examples, not new independent benchmark results. The first five are registered engines; the causal method is a shared research capability. Standalone packaging, source provenance, artifact rights and independent security review must be completed before executable publication. No private datasets or protected evaluation material are needed for these examples.
