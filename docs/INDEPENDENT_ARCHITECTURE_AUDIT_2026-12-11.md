# Independent architecture and methodology audit — 2026-12-11

## Gate
Scientific acceptance BLOCKED pending empirical checks. Phase 3 PR #1 CI run 48783957774: 39 passed, 110 warnings, synthetic pipeline successful. No corrected real-data metrics yet. Preserve original archive and do not tune on the already inspected 2023–2025 test set.

## Data contract
Daily DWD KL historical observations, 1993-01-01–2025-12-31, three stations. TXK is daily maximum air temperature at 2 m (°C), not a 10-minute or hourly sample. Sensor sampling cadence cannot be inferred from this aggregate. Modern station metadata specifies 00:00–24:00 UTC; older records use previous-day 21:30 to current-day 21:30 CET. Munich city and airport change on 2001-04-01; Weihenstephan uses modern definition from 2008-11-23. Thus 2001–2004 same-date joins have unequal observation windows. Modern UTC date is not a Munich civil day. D-1 to D+1 is two calendar days between latest input and target. DWD historical final revisions do not establish original publication latency. Sources: https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/subdaily/standard_format/formate_kl.html and https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/subdaily/standard_format/formate_kx.html ; archived station parameter metadata.

## Findings and architecture trace
| ID | Component | Finding | Severity | Status |
|---|---|---|---|---|
| A01 | acquisition | Online catalog selects latest archive by filename end date; cached input not checked against expected historical SHA before fitting | high reproducibility | confirmed code issue |
| A02 | acquisition/quality | Numeric coercion silently converts malformed values to NaN; physical consistency checks and exact source reconciliation missing | high audit gap | confirmed code gap, actual errors unknown |
| A03 | station metadata | TXK window changes and station/instrument changes; 2001–2004 cross-station window mismatch | high | confirmed metadata |
| A04 | features/imputer | Weihenstephan gap 1422 days; global training median fills all seasons; no missing indicator | high | confirmed design, impact unknown |
| A05 | forecast | D-1 archive publication and revision latency not verified; UTC/local-day distinction | high for operational claims | unresolved |
| A06 | models | Original split boundary labels not available at first next-period origin; PR #1 embargo correction passes CI | moderate | corrected on branch, empirical verification pending |
| A07 | evaluation | Paired ablation uncertainty missing; shared RF hyperparameters estimate controlled ablation, not independently optimized models | high inference | confirmed |
| A08 | classification | No adequate probability/event baselines; class-weighted RF probabilities not necessarily calibrated; threshold selected before refit | high inference | confirmed design gap |
| A09 | evaluation | Three test years and 65 events; temporal dependence; test inspected repeatedly | high inference | confirmed |
| A10 | reproducibility | Environment not fully locked; 110 warnings in CI; synthetic success not empirical validation | moderate | confirmed |
| A11 | baselines | Climatology leap-day mapping comment misleading; ordinal day alignment shifts March–December between leap/nonleap years | low | confirmed code issue |
| A12 | pipeline | Output paths reused; stale files may remain across runs; use isolated roots | moderate | confirmed design risk |

## Acceptance plan (predeclare before results)
P0: exact archived ZIP SHA check, all raw/clean/feature rows independently reconciled; schema, dates, station keys, numeric coercion, TXK/TNK physical ordering for comparable windows, suspicious repeats and jumps, station differences around transitions. No automatic exclusion solely on anomaly flags or QN. Corrected real-data rerun on exact input hashes. Record actual results separately.
P1: report full period vs start 2009, airport-only vs both neighbors vs Munich only, same dates and frozen settings; D-1/D-2/D-3 lag sensitivity; paired daily absolute-error differences by year and season, moving-block sensitivity; seasonal and persistence probability baselines and logistic regression; warn-cost comparison on frozen thresholds. These are exploratory on previously inspected test dates, not a new independent confirmation. Do not select a new winner on test. 
P2: pinned environment, warnings, isolated output roots and handoff.

## Data evidence
Archive manifest reports 34,752 rows; 34,737 valid TXK; 12,051 feature rows; city and airport 12,053 valid days each; Weihenstephan 10,631 valid days. These are existing recorded counts, not a newly executed exhaustive audit. Raw-to-Parquet all-row check not yet run. No claim of live forecasts or proven spatial improvement.
