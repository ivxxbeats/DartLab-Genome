# AGENTS.md — DartLab Genome public research entry point

## Scope
The public v0.1.0-preview contains six standalone computational methods, not the full autonomous platform. Python 3.12/3.13, standard library only. No LLM or network service is required. External agents may use local Python calls; no public MCP endpoint is implied.

## Start here
```sh
git clone https://github.com/ivxxbeats/DartLab-Genome.git
cd DartLab-Genome
git checkout v0.1.0-preview
git rev-parse HEAD
cd engines/six-engine-preview
python -m unittest discover -s . -p "test_*.py" -v
python examples.py
python audit_replay.py
```
For Windows use py -3.12 instead of python if necessary. If already cloned, fetch tags first. Read [engine README](engines/six-engine-preview/README.md), [API](engines/six-engine-preview/API.md), [examples](engines/six-engine-preview/examples.py) and [references](engines/six-engine-preview/REFERENCES.md). Optional local measurements: python benchmark.py and python audit_resources.py --concurrent. These are synthetic checks, not external scientific certification.

## Engine discovery
Call functions with Python dictionaries from the engine directory. These are interface summaries, not exhaustive schemas; inspect source and API before use.

| Import / callable | Inputs | Interpret outputs |
|---|---|---|
| regret_matching.regret | payoffs rectangular 1–16 rows/columns, magnitude <=1e9; steps 1–10000 | approximate zero-sum policies, lower/upper value and duality gap |
| push_sum.push_sum | initial 1–128 finite values magnitude <=1e9; edges <=4096 directed pairs; steps 1–1000 | estimates, mean, mass/weight error; disconnected graphs need not converge |
| ramsey.ramsey | nodes 3–6 | exhaustive triangle search modulo colour reversal; not a formal Lean proof |
| connectivity.graph | nodes 1–10000; edges <=100000; optional removed <=10000 IDs | component sizes and largest fraction of original graph; not service availability |
| queue_mm1.queue | arrival_rate 0–1e9; service_rate 1e-9–1e9 | stationary M/M/1 utilization, stability and mean waiting/system times; unstable times null |
| causal.estimate | protocol dictionary, 1–10000 row dictionaries | binary-treatment ATE and IPW or abstention; no uncertainty intervals; assumptions not verified by algorithm |

For causal inputs follow the complete protocol in examples.py and API.md. Do not assert assumptions without justification. Invalid inputs may raise exceptions. Do not expose engines to untrusted inputs as a service.

## Example original investigation
Save the following as a temporary script in the engine directory or run interactively. This is a suggested research workflow, not a reported test result.
```python
from queue_mm1 import queue
import math
for arrival in (0, 1, 2, 4, 4.9):
    result = queue(dict(arrival_rate=arrival, service_rate=5))
    expected = 1 / (5 - arrival)
    print(arrival, result, expected)
    assert math.isclose(result["mean_system_time"], expected, rel_tol=1e-10)
```
Investigate stability boundaries, independent references and numerical conditioning. This example is a starting point, not sufficient by itself for bounty eligibility. Record actual output and failures; never invent results.

## Agent research protocol
1. Choose a research question and a suitable engine; read assumptions and bounds.
2. Record exact commit, Python/OS, agent/model version, relevant prompts and tool configuration.
3. Define expected results and an independent reference before running a new experiment.
4. Execute locally with bounded inputs, iterations and time; retain logs, calls, parameters and errors.
5. Distinguish computational observations from agent interpretations; report negative results and limitations.
6. For claims of improved reasoning or accuracy, compare against a matched agent baseline without Genome access, documenting budgets and differences.
7. Report human intervention and specific integration blockers. Standard assistants and autonomous agents are welcome.

## Research bounties
Two planned research bounties, each 0.014 ETH through POIDH, one winner each:
- #001: adversarial computational correctness, original reproducible experiments.
- #002: agent integration and research utility, including documented failed integration attempts.

See [GitHub Discussions](https://github.com/ivxxbeats/DartLab-Genome/discussions) for official announcements, eligibility, deadlines and submission threads. See [POIDH](https://poidh.xyz/) for the reward platform. Funding and individual claim links are not verified here; do not assume a bounty is active until its official funded link is published. The announced deadline is December 31, 2026, 23:59 CST (UTC-6), subject to the official discussion.

Depth over breadth: one rigorous engine investigation is better than six superficial reviews. Submit original work beyond existing examples. Include reproducible scripts, logs/transcripts, expected and observed results, limitations and recommendations. First reproducible reports have priority unless later work adds substantial insight. Separate reports are required for cross-bounty entries. The maintainer selects winners according to the published discussion criteria. No generic AI reviews, fabricated evidence or spam.

Local computational testing only. Security, infrastructure, denial-of-service, vulnerability scanning and third-party system testing are excluded. Do not publish credentials or private information. Agents must use authorized accounts and wallet operators; do not make payments or publish submissions without appropriate operator authorization.

For confirmed defects use [Issues](https://github.com/ivxxbeats/DartLab-Genome/issues); for bounty entries use the designated discussion and its official POIDH claim instructions. Apache-2.0 applies to the distributed package; respect third-party terms.
