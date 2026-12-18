# Issues #3 and #4 — follow-up

## Forecast calibration (#3)

The previously reported 71% coverage for nominal 90% remains the historical result. Rolling residual calibration, seasonal calibration and volatility adjustment are candidate methods, not independently validated improvements. Freeze the method, window, baseline, interval score and acceptance thresholds before examining unused observations. At each forecast origin, use only outcomes already observed. Report coverage, width, interval score and dependence-aware uncertainty together. Do not reuse the historical challenge as independent confirmation. No private data or new numerical results are distributed here.

## Bounded execution (#4)

The public checker now requires the complete canonical one-credit synthetic sequence, including restart and cancellation markers. It rejects malformed counts and missing events even with Python optimization enabled. This checks a fixture, not actual nested execution or durable storage. Cancellation at zero balance cannot independently establish cancellation enforcement. A separate positive-balance cancellation test, actual process restart, nested-call instrumentation, concurrency and OS process-tree containment remain required for private runtime acceptance.

Neither issue is resolved by this public update. The six-engine preview scope is unchanged; no private implementation or datasets are included.
