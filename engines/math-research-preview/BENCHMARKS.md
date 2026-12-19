# Preliminary synthetic benchmark report

Historical local reproduction, not execution of this branch or tagged repository.
Reported results from 1,000 games (897 nonconstant), 1,000 directed ring networks,
and 1,200 constant-effect synthetic causal datasets. Original contributor datasets
were not used. Raw result files exist in the local benchmark session but are not
included in this commit. Generator and complete inputs are not archived here.

| Metric | Baseline | Centered RM | Experimental centered RM+ |
|---|---:|---:|---:|
| False-zero gaps | 122 | 0 | 0 |
| Normalized gap <=0.001 | 8/897 | 8/897 | 781/897 |
| Mean normalized gap | 3.908% | 0.797% | 0.0411% |

300 iterations per game. Network baseline: 669/1000 within 1e-6 at 100 steps.
Causal: 1200/1200 recovered known synthetic effect. These are reported historical
results, not independently reproduced by CI or evidence of general validity.

The historical results below are superseded for the new solver cohort by Round 7. Consensus uses a centralized
known-mean stopping diagnostic, compensated incoming sums and a bounded adaptive
iteration budget. Disconnected networks may exhaust the budget. Exact game
certificates normalize returned rational policies before computing bounds.

Acknowledgments: dinhkhang199 (reported numerical/convergence findings),
georgeonweb3 (reported causal benchmark); individual submission mapping and
licenses pending verification. See bounty collections
https://poidh.xyz/base/bounty/1617 and https://poidh.xyz/base/bounty/1618.
No submitted source code copied. No bounty resolution or maturity award implied.

## Round 7 — post-merge local benchmark (reported)

Source: certified_solvers.py, Git blob 6cc9351ce546dbcfc6886d62bd14e2a528f12c32.
Reported seed 172026; fresh cohort, not replay of historical inputs.
Raw package not yet archived in this repository; these figures are transcribed
from the local benchmark report and have not been independently rerun in CI.

| RM+ iterations | Accepted / 979 nonconstant games | Mean normalized gap | Solver seconds |
|---|---:|---:|---:|
| 100 | 649 | 0.15770% | 0.677 |
| 300 | 796 | 0.05211% | 1.617 |
| 1000 | 947 | 0.01588% | 5.064 |

Acceptance: exact normalized gap <=0.001. All 3000 certificates reportedly
verified; 21 constant games excluded from convergence rates. 32 misses at 1000.

| Consensus topology | Converged / tested | Median steps |
|---|---:|---:|
| Directed ring | 250/250 | 66 |
| Random strongly connected | 250/250 | 21 |
| Bottleneck | 250/250 | 41.5 |
| Disconnected controls | 0/250 | 1000 |

Reported consensus runtime 5.49 s; process peak memory 100.4 MiB (not isolated).
Centralized known-mean stopping; no universal convergence claim.
No maturity promotion or bounty closure. Contributor attribution remains provisional.

## Round 10 evidence audit

CI run 50418783517 completed successfully and uploaded artifact 17279449989.
Reported local audit: 1200 causal reference comparisons matched; 18000 archived
interval flags recounted; nine coverage cells passed. These are scoped synthetic
results, not external reproduction. Round 11 adds a separate arithmetic auditor
for fresh registry artifacts; its CI results are pending. Negative-control status
checks are not independent reruns. Release remains disabled.
