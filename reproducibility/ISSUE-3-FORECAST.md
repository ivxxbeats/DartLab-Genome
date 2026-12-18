# Issue #3 — Frozen forecast interval recalibration protocol

[Original issue](https://github.com/ivxxbeats/DartLab-Genome/issues/3).

**Original evidence (preserve):** the internal XIV-E annual conditional *sunspot* challenge window reportedly achieved **71% empirical coverage against a nominal 90% residual interval**. The full numerator, denominator, origin dates, prediction horizons and raw residuals are not distributed here; 71% is the reported checkpoint, **not a new reproduction**. Do not silently overwrite or reinterpret it as an independent evaluation.

## Pre-registration before any new data access

1. **Freeze provenance and permissions:** record dataset source, release/revision and availability timestamps, units, dates, checksum, transformation/cleaning rules, license/redistribution rights and exclusion rules. A license and data access review is mandatory before distributing any observations. Do not publish restricted records.
2. **Partition without leakage:** label the original XIV-E challenge **previously inspected/spent**. Calibration procedures may use historically available development data only. Choose a **prospectively frozen**, unused chronological test period or a genuinely independent rights-cleared source. Where no such data exist, explicitly report **no independent holdout available**. Never call a newly tuned evaluation on the previously inspected challenge independent.
3. **Define estimand:** a fixed horizon `h` and fixed target variable/unit per origin. Primary metric is the share of future realized observations inside their **predeclared 90% predictive intervals** on the new holdout. Predefine one-sided/two-sided endpoints, missing data handling and whether intervals target observation or conditional mean.
4. **Baselines:** persistence and seasonal naive when justified by training data; a pre-specified fixed lag, rolling mean, and historical conditional annual model; optionally Holt/state-space and calibrated conformal/bootstrap intervals. No post-test baseline selection. All baselines receive identical information available at each origin.
5. **Serial dependence:** specify block length from training-only autocorrelation diagnostics; use moving-block/bootstrap or other justified dependence-aware interval calibration, respecting temporal order. Include an iid reference only as a clearly labeled sensitivity analysis. Avoid reshuffling residuals across time indiscriminately.
6. **Coverage and width:** report `k/n` coverage with counts, mean/median interval width in original units, interval score or Winkler score, conditional coverage by lead time and shift/regime subgroup if n supports it; account for serial dependence in uncertainty around coverage (e.g., block bootstrap with frozen block choice). Compare to nominal 90% without interpreting a single window as a guarantee.
7. **Paired comparisons:** same origins for each candidate; compute paired differences in interval score, width and miss rate with dependence-aware uncertainty. Multiplicity adjustment if multiple methods/horizons support confirmatory selection. Keep MAE/RMSE for point forecasts separate from interval calibration.
8. **Sensitivity and failure rules:** declare minimum acceptable effective sample size, missed coverage tolerance and allowed model/interval width tradeoff **before** inspecting holdout; missing/underpowered results are inconclusive. Report shifts, outliers, calibration failures, rejected models and all tried candidate configurations.
9. **Research record:** revision, data license clearance ID, exact splits, model code, dependency versions, hyperparameter selection log, seeds, frozen protocol hash, point predictions, upper/lower bands, actual outcomes, scoring script hash and signed human review if available.

## Gate
A strong replacement requires calibration improvement demonstrated on a **previously unused** evaluation source plus honest interval-width tradeoffs and an independent reproducible receipt. Otherwise report an exploratory improvement or a calibration limitation, not a validated repair.

**Status:** protocol draft for freezing before new external evaluation; original 71% challenge remains unchanged. No fresh forecast data or empirical result is bundled.
