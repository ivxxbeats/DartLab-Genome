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

New experimental solvers require fresh benchmarking. Consensus uses a centralized
known-mean stopping diagnostic, compensated incoming sums and a bounded adaptive
iteration budget. Disconnected networks may exhaust the budget. Exact game
certificates normalize returned rational policies before computing bounds.

Acknowledgments: dinhkhang199 (reported numerical/convergence findings),
georgeonweb3 (reported causal benchmark); individual submission mapping and
licenses pending verification. See bounty collections
https://poidh.xyz/base/bounty/1617 and https://poidh.xyz/base/bounty/1618.
No submitted source code copied. No bounty resolution or maturity award implied.
