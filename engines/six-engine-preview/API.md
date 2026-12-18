# Standalone Python interfaces
All examples use dictionaries and standard-library Python. These are interface descriptions, not exhaustive validated JSON Schemas. Invalid inputs may raise exceptions. No untrusted service exposure.

| Function | Input | Output | Scope |
|---|---|---|---|
| regret_matching.regret | payoffs: rectangular numeric matrix 1–16 rows/columns, magnitude <=1e9; steps: integer 1–10000 | row_policy, column_policy, lower_value, upper_value, duality_gap, iterations | zero-sum full-information game; approximate policies |
| push_sum.push_sum | initial: 1–128 finite numbers magnitude <=1e9; edges: <=4096 directed integer pairs; steps: 1–1000 | estimates, initial_mean, max_error, weight_error, mass_error | synchronous equal split with self loops; disconnected graphs need not converge; underflow rejected |
| ramsey.ramsey | nodes: integer 3–6 | status, red_edges, colourings_examined, formal_kernel_verified | exhaustive search modulo colour reversal; not Lean verification |
| connectivity.graph | nodes: integer 1–10000; edges: <=100000 integer pairs; removed: optional <=10000 vertex IDs | component_sizes, largest_component_fraction_original, scope | static undirected connectivity, not operational availability |
| queue_mm1.queue | arrival_rate: 0–1e9; service_rate: 1e-9–1e9 | utilization, stable, mean_wait_queue, mean_system_time, model | stationary M/M/1; unstable times null |
| causal.estimate | protocol dictionary and 1–10000 row dictionaries | status, reason on abstention; otherwise method, adjust, estimate, ipw, scope | binary treatment ATE, declared DAG and assumptions; no uncertainty intervals |

Causal protocol requires treatment/outcome names, estimand ATE, selection unselected, observed/confounders/mediators/colliders/adjust lists and directed edges. Declare consistency, exchangeability, measurement, temporal_order, no_interference and positivity as true only when justified. At most eight adjustment variables; categorical bounded strings or integers, outcomes finite with magnitude <=1e12. See examples.py for a complete synthetic protocol. The algorithm cannot verify real-world causal assumptions.
