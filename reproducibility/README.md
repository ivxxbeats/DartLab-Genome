# DartLab Genome public reproducibility challenges

These materials specify acceptance criteria **without claiming** the private research platform or restricted historical records were reproduced.

- [Issue #2 — Exact Nash payoff comparisons](ISSUE-2-NASH.md): independent exact integer reference and a public released-engine input-limit regression.
- [Issue #3 — Forecast interval calibration](ISSUE-3-FORECAST.md): draft frozen prospective re-evaluation protocol; historical reported 71% coverage preserved; no data released.
- [Issue #4 — Bounded nested operations](ISSUE-4-BOUNDS.md): acceptance requirements and **synthetic trace checker**, not evidence the private runtime passes.

Local checks from repository root:

```sh
cd engines/six-engine-preview
python -m unittest test_nash_boundary -v
cd ../..
python -m unittest discover -s reproducibility -p "test_*.py" -v
```

The existing six-engine CI executes `test_nash_boundary.py` automatically via discovery. The separate public reproducibility workflow checks the trace checker itself on Windows and Linux. Private runtime/source/data verification requires separate authorized access, rights review, real execution receipts and independent assessment.

No release or original issue should be marked resolved on the basis of these public contract tests alone.
