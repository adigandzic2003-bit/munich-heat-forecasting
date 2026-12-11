# Research transition: from daily heat forecasting to hourly weather prediction

**Date:** 2026-12-11  
**Status:** Design proposal and decision record — not an implemented or validated hourly model.

## 1. Where we started

The original Topic P4 project predicts Munich's next-day maximum temperature and hot days (TXK >= 30°C) from historical DWD daily observations. It uses Munich-Stadt (03379), Munich Airport (01262) and Weihenstephan-Dürnast (05404), 1993–2025, chronological training/development/test partitions, persistence, climatology, Random Forest, Ridge and histogram gradient boosting.

The original real-data run is preserved on the archive/dwd-2026-11-28 branch. Its 1,096 held-out days yielded RF MAE 3.652°C versus 3.670°C without neighbors, 4.078°C persistence and 4.150°C climatology. Heat alerts: 38 true positives, 27 false negatives, 86 false positives, 945 true negatives. These are historical results from the original pipeline, not results from the corrected or proposed hourly system.

## 2. What the audit found

- Daily TXK is the maximum air temperature at 2 m over a measurement day, not hourly or ten-minute temperature samples.
- The assumed 18:00 local issue time uses daily observations only through D-1 to predict D+1. Actual historical publication times and revisions are not verified.
- Historical measurement windows changed: Munich-Stadt and Airport switched to UTC daily windows in April 2001; Weihenstephan resumed with the modern definition in November 2008. Same-date observations are not always identical time intervals.
- Weihenstephan has a 1,422-day missing-TXK interval in training. Global median imputation may distort its apparent contribution. Station moves and instrument changes also warrant sensitivity analysis.
- The original split boundaries included labels not yet available at the first next-period forecast origin. PR #1 corrects this and adds tests. CI run 48783957774 reported 39 passed, 110 warnings, and a successful synthetic demo. Corrected real-data evaluation is pending; main is not merged.
- The spatial MAE benefit of 0.018°C is small and paired uncertainty has not been established. Three test years and 65 hot days limit inference. Classification needs stronger baselines.
- The original test set has already been inspected; do not use it to tune or select a new model.

See [independent architecture audit](INDEPENDENT_ARCHITECTURE_AUDIT_2026-12-11.md) and [Phase 3 leakage audit](PHASE_3_LEAKAGE_AUDIT.md).

## 3. Why change direction?

The current model has limited current atmospheric information. The proposed extension predicts hourly weather for the next 12 hours from observations available at issuance. It is a new task, not a proven improvement over daily TXK forecasting. Preserve the daily project and its results as a separate reference; do not silently replace the course deliverable. Confirm that the expanded research question remains compatible with course requirements.

## 4. Proposed data and scope

Start with DWD historical hourly air temperature and relative humidity; assess pressure, wind, sunshine, precipitation, cloud cover and observed weather phenomena. Explicitly exclude soil temperature. Verify station IDs, variable definitions, timestamp/interval semantics, units, missingness, quality flags, measurement changes, exact archive hashes and common coverage before choosing dates. 2009–2025 is a candidate, not an accepted period. The three-station/variable coverage has not been established by a completed bulk audit.

Official source: https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/

For live inference, use recent observations with real availability timestamps or a documented conservative delay; distinguish measurement time, issue time and valid time. Use timezone-aware UTC internally, Europe/Berlin for display. Interval aggregates must finish and be available before issuance. Historical finalized observations are not proof of real-time availability.

## 5. Proposed methodology

Model A: observation-only, direct multi-horizon prediction (h=1,...,12), using current and lagged measurements, trends, rolling windows, solar position and derived thermodynamic features. Start with persistence, seasonal/hour-of-day climatology, Ridge/logistic regression and tree-based models. Compare identical targets and common evaluation timestamps; split by time and embargo unavailable labels for every horizon. Choose features, hyperparameters and thresholds on development data only. Freeze the final evaluation plan before looking at scores.

Meteorological knowledge: distinguish hard physical constraints from soft plausibility. Nonnegative precipitation and wind speed, RH within the defined 0–100% range, sunshine bounded by daylight and accumulation interval; derive dew point consistently from temperature and humidity. Encode wind direction circularly. Do not prohibit rare weather merely because it looks strange (hail in warm weather is possible). Rain/snow phase depends on more than surface temperature; use observed labels and uncertainty if data support it. Evaluate unadjusted and constrained outputs independently, including constraint violations, skill and calibration. This is physics-guided statistical ML, not a numerical atmospheric simulator.

Model B (optional): postprocess archived issue-time numerical/statistical forecasts such as MOSMIX. Historical forecast vintages and matching issuance/valid timestamps are mandatory; current forecasts, later analyses and reanalysis cannot substitute for them. Archive availability remains unverified. If infeasible, retain Model A as the independent study.

Evaluate per lead hour: MAE/RMSE and skill versus baselines for continuous variables; precision/recall, Brier score and calibration for events; paired time-block uncertainty; coverage and missing-data behavior. Do not conflate an hourly target with the daily maximum target.

## 6. Literature starting points

- Physics-constrained temperature/humidity postprocessing, Artificial Intelligence for the Earth Systems (2023): https://journals.ametsoc.org/view/journals/aies/2/4/AIES-D-22-0089.1.xml
- End-to-end data-driven weather prediction (Aardvark Weather), Nature (2025): https://www.nature.com/articles/s41586-025-08897-0
- Operational ML postprocessing of short-range weather forecasts, Meteorological Applications (2025): https://doi.org/10.1002/met.70074
- DWD MOSMIX product directory: https://opendata.dwd.de/weather/local_forecasts/mos/

These are literature leads from the design discussion, not evidence that the proposed local system achieves comparable performance. Verify bibliographic details and applicability before final academic citation.

## 7. Implementation roadmap and gates

1. Preserve and finish the daily-model audit; maintain a separate hourly research scope.
2. Run an hourly feasibility audit on original archives, without training.
3. Define the common data contract, physical constraints, labels and availability policy.
4. Build point-in-time-correct hourly features and horizon-specific targets with regression tests.
5. Establish simple baselines and observation-only ML; predeclare ablations.
6. Evaluate physical guidance, uncertainty and temporal robustness.
7. Assess historical MOSMIX feasibility; implement hybrid only if valid archives exist.
8. Build live ingestion and scheduled inference with freshness and failure checks.
9. Publish a versioned forecast JSON/API including issue time, valid time, station, model version, units, uncertainty and data freshness.
10. Build a website showing 12 hourly predictions; label experimental outputs, stale data and any external fallback explicitly. No public warning-service claims.

Architecture: DWD raw archives / recent observations -> audited UTC station-hour table -> point-in-time features -> trained models -> physical consistency checks -> forecast JSON/API -> dashboard. No GPU, LLM or database is required for the initial experiment.

**Next gate:** hourly data feasibility audit. No hourly model training, MOSMIX integration, website implementation or revised performance claims have been authorized by this decision record. No empirical hourly results exist yet.
