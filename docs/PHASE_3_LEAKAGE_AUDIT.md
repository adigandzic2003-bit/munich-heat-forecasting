# Phase 3 — forecast chronology and leakage audit (2026-12-11)

Status: code review completed; corrective changes and regression tests submitted for verification. Historical operational availability remains unverified. Do not equate this with a live forecast validation.

## Findings
- Calendar-aligned positive weather lags, trailing rolling windows, known calendar features, and explicit feature selection exclude the target and same-day weather. Median imputation and Ridge scaling are fitted within estimator pipelines.
- Primary and supplementary model selection and alert-cost threshold use development data, not final-test labels. Final metrics already viewed must not be used to tune the corrected model.
- Original chronological target-date splits overlooked label availability at the first forecast origin. For target 2023-01-01, origin 2022-12-31 and assumed cutoff 2022-12-30, the old fit included the 2022-12-31 target. Same issue at the train/validation and expanding backtest boundaries.
- Correction: trim prior partition labels to first next-partition forecast origin minus reporting lag, preserve all test dates. For default daily coverage, remove 2019-12-31 from train and 2022-12-31 from validation. Final combined fit conservatively excludes both. Apply same label cutoff in expanding backtests. Supplemental regressors, station experiments and decision-cost analyses share the corrected splits.
- Strengthen research design check to verify actual partition end dates and assumed label availability. Reject nonpositive lags/horizons; always include the persistence lag even for sensitivity settings.
- Tests: perturb every station observation after a cutoff and assert prior feature invariance; test embargo for several lag/horizon configurations; reject a contaminated partition. Test execution status must be established separately from this document.

## Operational data availability
DWD CDC [recent daily KL directory](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/recent/) shows dated file updates; [historical archive](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/historical/) is retrospective. Current update timestamps do not prove past per-observation publication time or that the final quality-controlled TXK was available at 18:00 Europe/Berlin. Historical values may have been revised. Keep the claim retrospective and conditional on D-1 availability, not operational.
 
## Acceptance remaining
- Run all tests and real DWD pipeline with the archived exact-hash inputs; compare with original results without changing model selection based on test scores. Original archive remains immutable.
- Predefine lag sensitivity (D-2, D-3) and missing-neighbor robustness; compare on common dates as exploratory diagnostics, not test-based tuning.
- Operational proof requires timestamped as-of archives or DWD confirmation and revision history. Until then no live warning claims.
