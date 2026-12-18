# Reported benchmark results

## Public v0.1.0-preview — historical executable evidence

Source: [Windows resource receipt](../engines/six-engine-preview/WINDOWS-RESOURCE-AUDIT.json), Python 3.12.10, Windows 11 build 26300. 54 normal sequential workloads, six oversized-input checks, six concurrent workloads and 18 replay configurations. Original public regression suite: 30 tests. Hosted Windows/Linux checks passed on the previously reviewed PR #10 revision; this is not a fresh run of the present branch.

| Engine | Maximum-level median engine wall time (ms) | Maximum-level peak individual process memory (MiB) |
|---|---:|---:|
| regret_matching | 432.993 | 19.22 |
| push_sum | 442.327 | 19.70 |
| ramsey | 9.776 | 19.17 |
| connectivity | 156.981 | 54.29 |
| queue_mm1 | 0.013 | 19.11 |
| causal | 46.138 | 23.89 |

Three repetitions per maximum-level sequential workload; peak is the maximum of those three. Startup excluded from engine timing. Memory includes interpreter/input setup, not aggregate process-tree RAM. Queue levels vary conditioning, not size. No hard isolation, external library superiority, or empirical certification established.

Public agent performance and independent library comparisons remain unmeasured.


## XIII.2 — historical regression baseline

| Measure | Reported result |
|---|---:|
| Platform tests passed | 358 |
| Engine subtests passed | 156 |
| Registered engine identities | 156 |
| Scoped internal V4 classifications | 40 |
| Internal V1 classifications | 116 |

These are historical receipts, not a fresh XIV regression run. V1/V4 are internal classifications, not external certifications.

## XIV-E — bounded research pilot

| Measure | Reported result |
|---|---:|
| Registered computational calls in discovery grid | 104 |
| Timed discovery paths | approximately 0.80 s |
| Lean-checked algebraic statements | 3 |
| Synthetic causal controls recovered | 3 |
| Unsupported causal designs abstained | 7 |
| Generated candidate bodies quarantined | 4 |
| Trusted records activated | 0 |
| Restricted computational certificates | 2 |
| Method-window underperformances preserved | 17 |

Discovery timing excludes formal verification and full research governance. The statements are algebraic rediscoveries under assumptions, not novel discoveries. Computational certificates and formal statements are not additional candidate records.

## XIV-E — historical forecasting challenge windows

Mean absolute error (MAE), lower is better. Each row uses its own source units.

| Series | Persistence | Fixed lag | Holt | Bayesian | Ensemble | Simulation |
|---|---:|---:|---:|---:|---:|---:|
| Nile | 130.000 | 120.500 | 117.690 | 130.834 | 105.142 | 133.196 |
| Sunspots | 25.444 | 27.948 | 51.448 | 25.581 | 23.739 | 25.408 |
| January El Niño temperature | 1.049 | 0.969 | 1.097 | 1.053 | 0.882 | 0.991 |

Ensemble MAE reductions relative to persistence, calculated from rounded reported values: 19.12%, 6.70%, and 15.92%, respectively. These are previously visible historical series, not blinded or prospective evaluations. Ensemble weights were fitted on calibration data. The Bayesian point method shares an empirical residual scorer.

## Negative results and limitations

The separate annual conditional model improved on persistence in both evaluation blocks only for Nile. The sunspot challenge residual band covered 71% against a nominal 90%. The initial affine graph fit failed at four vertices. The causal pilot preserved a floating-point cancellation residual before exact fractional weighting repaired it. Automatic statistical governance and controlled knowledge promotion remain incomplete.

Source: internal XIII.2 regression receipts and XIV-E research checkpoint summaries. Underlying private artifacts are not distributed here.
