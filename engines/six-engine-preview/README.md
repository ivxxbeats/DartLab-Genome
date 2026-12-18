# DartLab Genome — six-engine experimental preview

Standalone Python 3.12/3.13, standard library only. Five standalone engines and one shared causal method. Apache-2.0; see LICENSE and NOTICE. Project owner authorized publication of this scoped package. Source comments mentioning private review are retained to preserve tested hashes and describe historical status.

From this directory run:

```sh
python -m unittest discover -s . -p "test_*.py" -v
python examples.py
python benchmark.py
python audit_replay.py
python audit_resources.py --concurrent
```

Windows: 30 regression tests, 54 sequential resource runs, six concurrent runs and six oversized-input rejections passed; 18 replay groups matched. Fresh Linux regression: 30 tests passed; four replay fingerprints matched Windows. Synthetic workloads only; no external scientific validation, hard memory isolation or aggregate process-tree memory guarantee. Do not expose to untrusted inputs. Ramsey search is not kernel-verified. Causal results depend on declared assumptions. See API.md and REFERENCES.md. Full platform, private data and private research results are excluded. Hosted CI pending.
