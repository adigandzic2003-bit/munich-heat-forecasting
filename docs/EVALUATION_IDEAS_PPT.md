# Munich Weather Forecasting — evaluation ideas for the final PPT

**Team working document — updated 16 December 2026 after the supplementary heat evaluation.** Preserve the existing slide order and action titles in the Munich Weather Forecasting deck (slides 1–21). This branch is presentation documentation, not a change to the model, a new empirical run, or a release. We distinguish the original daily study (V1), hourly research (V2), and experimental 24-hour extension. The new frozen-prediction heat audit completed successfully; we did not retrain or tune the models. This document is our shared technical reference for slides, figures, speaker notes and discussion.

## 1. Slide allocation

| Slide | Existing topic | Recommended content |
|---|---|---|
| 8 | Feature engineering & leakage prevention | V1: 16 inputs; V2: 68 full features; point-in-time cutoff, data-source decision and embargo |
| 11 | Random Forest architecture | V1 tree ensemble; V2 validation-selected families |
| 12 | Regression & classification | Next-day Tmax and probability of Tmax ≥ 30°C |
| 13 | Training & validation | Chronological split, validation-only parameter/threshold selection, final refit |
| **15** | **Regression performance** | V1 baseline comparison, V2 horizon-dependent MAE, actual vs. predicted and annual performance |
| **16** | **Heat-event classification** | V1 confusion matrix; V2 heat recall, bias and morning-window diagnostic |
| **17** | **Spatial ablation & error analysis** | V1/V2 spatial ablations, physics-guided features, extreme-day diagnostics |
| 19 | 24-hour forecasting architecture | Separate operational multi-horizon experiment; verify latest implementation before claiming readiness |
| 20 | Deployment | GitHub Actions, validation gates, Cloudflare/dashboard; verify deployment status separately |
| **21** | **Critical reflection** | Data, model, event detection, spatial, generalizability and operational limitations |

Slides 4, 6, 7 and 10 can be prepared by other team members using supplied technical facts. Slide 21 is a shared reflection with technical input. This is a proposed allocation, not an agreed assignment.

### 1.1 Our research narrative

We began by forecasting next-day maximum temperature and hot days. The first model reduced average error but failed to forecast the most extreme temperatures. We therefore investigated hourly observations, shorter lead times and meteorologically motivated features in a separate research task. The website demonstrates a further 24-hour extension. These are three distinct stages, not interchangeable models.

| Dimension | V1 daily study | V2 hourly study | 24h product extension |
|---|---|---|---|
| Target | Next-day daily Tmax (TXK) and separate hot-day probability | Hourly reference air temperature (TT_TU) and relative humidity (RF_TU) | Same hourly targets |
| Historical data | 1993–2025 | 2009–2025 | Same hourly core |
| Stations | Munich city, airport, Weihenstephan | Munich city and airport | Same two |
| Full input features | 16 | 68 (plain/local variants use subsets) | 68 |
| Issue time | D, assumed 18:00 Munich time | t, UTC | Actual issue hour, displayed in Europe/Berlin |
| Latest assumed available observation | D−1 | t−d, d=1,2,6h | 2h delay in documented recovery |
| Lead time | D+1 | 1–12 hours | 1–24 hours |
| Model | RF regression and separate RF classifier | Ridge, RF or histogram gradient boosting, selected on development | Additional horizon-specific models |
| Main evidence | Original empirical run with split-boundary caveat | 72 historical scenarios, new heat audit of 36 temperature scenarios | 72 extra historical scenarios; experimental live operation |

Both V1 and V2 use DWD observations. V2 is newly trained, does not reuse V1 weights, and does not predict daily TXK. A smaller numerical MAE for V2 is not evidence that V2 beats V1 on the same task. We compare each against its own baselines on identical evaluation rows. The new results support a nuanced conclusion: useful average forecasting skill, particularly with recent inputs, but substantial limitations in early heat detection.

We retain the original presentation storyline and action titles. The additional material is a pool of evidence, not a requirement to add slides or put every number on screen.

## 2. Evidence and evaluation protocol

Source of record: [archived empirical DWD run, 28 November 2026](EMPIRICAL_DWD_RUN_2026-11-28.md), [experiment protocol](EXPERIMENT_PROTOCOL.md), [data quality audit](DWD_DATA_QUALITY_AUDIT_2026-11-28.md). Exact evaluated commit: `31f2963ec69d015db792ad841f12a69520ade172`. [GitHub Actions run 46082220127](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/46082220127). [Preserved artifact and original inputs](https://github.com/adigandzic2003-bit/munich-heat-forecasting/tree/archive/dwd-2026-11-28/research-archive/2026-11-28).

- Historical DWD daily observations, configured 1993–2025; 34,752 present station/day rows across three stations.
- Target: München-Stadt next-day daily maximum temperature; hot day defined as observed Tmax ≥ 30°C.
- Assumed issue time D at 18:00 Europe/Berlin; latest permitted measured weather D−1. Real-time DWD reporting latency is not verified.
- Training target dates through 2019; validation 2020–2022; held-out test 2023–2025 (1,096 days, 65 observed hot days).
- Choose hyperparameters and alert threshold on development data only, then refit on train + validation and score once on the final test. Do not select new winners on test.
- The original V1 metrics below refer to the archived retrospective run, not the live dashboard. An audit identified a label-availability error at the original split boundaries. A correction passed 39 software tests and a synthetic run on a separate branch, but the corrected empirical rerun is unconfirmed. We retain this caveat wherever we use V1 figures.

### 2.1 V2 protocol and source of record

The hourly research source is [revision dc010068](https://github.com/adigandzic2003-bit/munich-heat-forecasting/tree/dc010068de598f11267199887e7a8dbb2a9e3988). The complete UTC reference grid contains 149,016 hours and 298,032 station-hour keys (not necessarily valid observations). The targets are DWD's delivered hourly TT_TU (°C) and RF_TU (%), not daily maxima or verified instantaneous measurements.

Training: 2009–2019; validation: 2020–2022; retrospective test: 2023–2025. At issue t the target is t+h, while the newest permitted input is t−d. Horizon h and assumed reporting delay d are separate. A 1h forecast with d=2 uses observations at least two hours old. A per-horizon embargo requires labels to be available strictly before the next partition's first issue. Early validation selects the model family and plain/physics variant; late validation calibrates residual intervals. V2 estimators remain fitted on training only (unlike V1's train+validation refit). The 2023–25 test was already inspected during the broader research program; the new heat audit is a retrospective diagnostic, not independent confirmation.

2 targets × 12 horizons × 3 assumed delays = 72 scenarios, with multiple comparison methods per scenario. Persistence carries forward the last permitted local measurement. V2 climatology is a train-only target-hour-of-day mean, unlike the seasonal V1 climatology; it is a relatively weak comparator. We do not have a professional numerical-weather-prediction benchmark. Historical finalized DWD archives do not establish actual issue-time availability.

### 2.2 New heat evaluation, 16 December

The [successful run 49908367136](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/49908367136) verified original archive SHA-256 digests, all 36 temperature prediction-file hashes, timestamp ordering, counts and original overall MAEs before scoring. The trained models, original test rows, model selection and threshold remained unchanged. We computed overall and annual MAE/RMSE/bias, hot-subset errors and confusion metrics for V1 and V2, plus a fixed morning 12-hour window.

- [Durable detailed evaluation report](https://github.com/adigandzic2003-bit/munich-heat-forecasting/blob/8dd113fe32240ec34db7bb98263f587abe9c7c27/docs/FINAL_V1_V2_HEAT_EVALUATION.md)
- [Complete CSV/JSON/script ZIP](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/49908367136/artifacts/17048697977) (30-day retention; save locally)
- [Exact scoring workflow](https://github.com/adigandzic2003-bit/munich-heat-forecasting/blob/a86c302b71a34ec2c15439560b1d61fc8d9686a8/.github/workflows/final-heat-audit.yml)
- [Original V2 evaluation run](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/49111538918)
- [V2 academic technical QA](https://github.com/KitePages/kitepages/blob/main/docs/academic-technical-qa.md)

### 2.3 Metric definitions

| Metric | Interpretation |
|---|---|
| MAE | Mean absolute prediction error, °C or relative-humidity percentage points (pp). |
| RMSE | Square root of mean squared errors, same units; penalizes larger errors. |
| Bias | Mean(predicted − observed); negative means underprediction. |
| Hot-subset MAE/bias | Same metric on rows where actual temperature is at least 30°C. |
| Precision | TP/(TP+FP); undefined if no positive predictions. |
| Recall | TP/(TP+FN); fraction of observed positives detected. |
| F1 | 2TP/(2TP+FP+FN). |
| Relative MAE gain | 100 × (baseline MAE − model MAE)/baseline MAE, on identical rows. |
| Interval coverage | Fraction of observations within prediction interval; nominal coverage is not a guarantee. |

V1 defines hot days by actual daily Tmax ≥30°C. Its classifier probability cutoff is a different quantity, selected on validation. V2 defines a hot hour as actual TT_TU ≥30°C and a predicted positive as point forecast ≥30°C. It has no separate trained heat classifier in this audit. Neither is an official public-health warning definition.

## 3. Slide 15 — Regression performance

**Existing action title:** Out-of-sample evaluation measures forecast accuracy against statistical and machine learning benchmarks

**Verified held-out metrics (°C):**

| Method | MAE | RMSE |
|---|---:|---:|
| Persistence | 4.078 | 5.151 |
| Seasonal climatology | 4.150 | 5.028 |
| Random Forest | 3.652 | 4.500 |
| Random Forest without neighbors | 3.670 | 4.521 |

Lower is better. Random Forest improves MAE by approximately 10.4% versus persistence and 12.0% versus seasonal climatology (computed from rounded reported values). It is best among these four reported methods; supplementary algorithms require separate verified results and labeling.

**Recommended slide layout:**
- Main chart: Actual vs. Predicted Temperature — plot observed daily Tmax and Random Forest prediction against target date across the 1,096 test days. Use a readable overview and optionally a representative zoom; clearly identify the zoom selection. No fabricated curves.
- Secondary chart: grouped MAE/RMSE bars, shared °C units and zero baseline. Use the same model colors consistently.
- Compact annual performance chart or table: MAE/RMSE and sample size for 2023, 2024 and 2025 separately. Annual values were computed in the new audit but are not transcribed here; retrieve the exact rows from v1.csv and v2_hourly.csv. If crowded, move details to appendix rather than change the main storyline.

**Suggested takeaway:** Random Forest reduces held-out temperature error compared with historical baselines, but material forecast error remains.

### 3.1 V2 overall regression results (representative 2h delay)

We show the 2h delay because it is used in documented product inference, not because it gives the best test score. The four lead times are representative points; the audit contains every horizon.

| Lead time | Test rows | Selected ML MAE °C | ML RMSE °C | Persistence MAE °C | Relative MAE reduction |
|---:|---:|---:|---:|---:|---:|
| 1h | 26,216 | 1.010 | 1.433 | 1.848 | 45.3% |
| 3h | 26,211 | 1.382 | 1.884 | 2.792 | 50.5% |
| 6h | 26,205 | 1.731 | 2.306 | 3.837 | 54.9% |
| 12h | 26,193 | 2.072 | 2.691 | 4.406 | 53.0% |

All 72 validation-selected V2 models beat persistence in overall retrospective MAE, including both variables and three delays. Rows are identical within each method comparison, but sample sizes may differ across horizons. We do not claim superiority to professional weather services.

**Visual option:** V1 four-bar MAE comparison and separate V2 ML/persistence lead-time lines, with explicit target labels; alternatively keep the V1 main chart and put V2 in an inset or appendix. Never use a combined ranking of daily and hourly MAE. For actual vs. predicted, retrieve real stored prediction rows and align by target reference time (issue+horizon for V2). Label the sample dates, delay and horizon. 

**Speaker note:** “The initial daily model reduced average error by about ten percent relative to persistence. In the hourly study the selected models also beat persistence, while their errors increase at longer lead times. These are different forecast tasks.”

## 4. Slide 16 — Heat-event classification

**Existing action title:** Heat-event detection requires balancing missed events against false alarms

**Verified counts** (rows actual, columns predicted):

| Actual / predicted | No heat | Heat |
|---|---:|---:|
| No heat | TN = 945 | FP = 86 |
| Heat | FN = 27 | TP = 38 |

Total = 1,096; observed positives = 65; predicted positives = 124.

| Metric | Value |
|---|---:|
| Recall | 58.5% (38/65) |
| Precision | 30.6% (38/124) |
| F1 | 40.2% (derived from counts: 76/189) |
| Brier score | 0.0512 |

**Recommended slide layout:** confusion matrix on the left; precision, recall and F1 on the right, with an explicit false-alarm/missed-event trade-off. Add a threshold curve or reliability diagram only after retrieving the saved probabilities and validation threshold-selection outputs. Do not imply that a probability model is well calibrated merely because a Brier score exists.

Threshold selection uses validation-only weighted cost (false alarm = 1, missed event = 4); the chosen threshold must be retrieved from the saved model metadata before quoting it. The 30°C observed-event definition is distinct from the probability alert threshold.

**Suggested takeaway:** The classifier detects 38 of 65 observed hot days, while 86 false alarms demonstrate the cost of increasing sensitivity.

### 4.1 V1 — additional verified heat results

| Method | Hot-day MAE °C | Hot bias °C | TP | FP | FN | TN | Recall | Precision | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Persistence | 3.957 | −3.732 | 24 | 41 | 41 | 990 | 36.9% | 36.9% | 36.9% |
| Climatology | 7.835 | −7.835 | 0 | 0 | 65 | 1,031 | 0% | undefined | 0% |
| RF Munich only | 6.287 | −6.287 | 0 | 0 | 65 | 1,031 | 0% | undefined | 0% |
| RF all stations | 6.438 | −6.438 | 0 | 0 | 65 | 1,031 | 0% | undefined | 0% |
| Separate RF classifier | — | — | 38 | 86 | 27 | 945 | 58.5% | 30.6% | 40.2% |

There are 65 hot days out of 1,096 (5.9%). The full RF has overall bias −0.573°C, but hot-day bias −6.438°C. Its hot-day MAE is about 62.7% higher than persistence. None of its test point forecasts reach 30°C. The classifier detects 38 hot days rather than 24 for persistence, but gives 86 rather than 41 false alarms. F1 improves only modestly. Always predicting no heat yields 94.1% accuracy and zero recall; the classifier yields 89.7% accuracy. Accuracy is therefore not a useful headline. Average precision is 0.3160 and Brier score 0.0512; these do not prove calibrated probabilities. Tree averaging, rare extremes and limited recent observations are plausible mechanisms for the underprediction, not isolated causal explanations.

### 4.2 V2 — hot-hour detection across forecast horizons

Each representative scenario contains 269 observed hot hours, not 269 independent heat events. The selected regression model is frozen; we use the physical 30°C threshold, without fitting a classifier or tuning the threshold.

| Delay | Lead | Overall MAE °C | Hot MAE °C | Hot bias °C | TP | FP | FN | Recall | Precision | F1 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1h | 1h | 0.786 | 0.703 | −0.474 | 203 | 22 | 66 | 75.5% | 90.2% | 82.2% |
| 1h | 3h | 1.204 | 1.440 | −1.348 | 151 | 38 | 118 | 56.1% | 79.9% | 65.9% |
| 1h | 6h | 1.640 | 2.909 | −2.892 | 63 | 13 | 206 | 23.4% | 82.9% | 36.5% |
| 1h | 12h | 2.035 | 3.643 | −3.640 | 26 | 6 | 243 | 9.7% | 81.3% | 17.3% |
| 2h | 1h | 1.010 | 0.961 | −0.740 | 189 | 34 | 80 | 70.3% | 84.8% | 76.8% |
| 2h | 3h | 1.382 | 1.959 | −1.935 | 118 | 27 | 151 | 43.9% | 81.4% | 57.0% |
| 2h | 6h | 1.731 | 3.310 | −3.309 | 32 | 8 | 237 | 11.9% | 80.0% | 20.7% |
| 2h | 12h | 2.072 | 3.833 | −3.830 | 22 | 1 | 247 | 8.2% | 95.7% | 15.1% |
| 6h | 1h | 1.622 | 2.893 | −2.882 | 60 | 11 | 209 | 22.3% | 84.5% | 35.3% |
| 6h | 3h | 1.797 | 3.400 | −3.386 | 36 | 7 | 233 | 13.4% | 83.7% | 23.1% |
| 6h | 6h | 1.991 | 3.523 | −3.521 | 35 | 4 | 234 | 13.0% | 89.7% | 22.7% |
| 6h | 12h | 2.194 | 4.427 | −4.427 | 6 | 3 | 263 | 2.2% | 66.7% | 4.3% |

For the 2h delay, persistence recall is 49.4%, 24.5%, 3.3%, and 0% at +1h, +3h, +6h, +12h respectively. The selected model improves on these values but misses 247/269 hot hours at +12h. The impressive 95.7% precision corresponds to only 23 predicted positives, of which 22 are correct. At +1h there are 223 predicted positives, 189 correct. High precision without recall and denominators is misleading.

**Visual:** plot recall (%) against lead time for each of the three delays, using the table above or the full 12-point series. Add a separate hot-subset bias line or grouped bars for all-hour vs hot-hour MAE. Use numeric horizon axes, no smoothing and consistent delay colors. Individual horizons can fluctuate; do not imply strictly monotonic decline at every point.

### 4.3 Morning forecast — window-level heat detection

At a fixed 06 UTC issue, we compare maxima of complete 07–18 UTC observed and predicted hourly reference values. This is a sampled daytime maximum, not full-day daily TXK. 06 UTC corresponds to 07:00 CET / 08:00 CEST.

| Delay | Windows | Actual hot windows | Window max MAE °C | Hot bias °C | TP | FP | FN | TN | Recall | Precision | F1 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1h | 1,090 | 52 | 2.439 | −3.681 | 10 | 0 | 42 | 1,038 | 19.2% | 100% | 32.3% |
| 2h | 1,090 | 52 | 2.381 | −3.241 | 9 | 1 | 43 | 1,037 | 17.3% | 90.0% | 29.0% |
| 6h | 1,089 | 52 | 2.569 | −3.516 | 10 | 1 | 42 | 1,036 | 19.2% | 90.9% | 31.7% |

For d=2h, persistence window MAE is 7.236°C and climatology 7.500°C; both detect zero positive windows. The ML window MAE is smaller, but morning heat detection remains weak. These are simple baselines, especially carrying an early-morning value throughout the daytime.

**Speaker note:** “With recent observations our short-lead model identifies many hot hours, but early detection remains poor. In the representative morning scenario it detects nine of 52 hot windows. Our results are not sufficient for a reliable warning system.” V2's separate 24h extension has not been evaluated specifically for extreme heat in this audit.

## 5. Slide 17 — Spatial ablation & error analysis

**Existing action title:** Spatial ablation tests whether neighboring stations provide additional predictive information

| Configuration | Input count | MAE (°C) | RMSE (°C) |
|---|---:|---:|---:|
| Munich only | 10 | 3.670 | 4.521 |
| Munich + airport + Weihenstephan-Dürnast | 16 | 3.652 | 4.500 |

Controlled ablation: same evaluation dates and regressor configuration, remove the six neighbor lag inputs. The absolute MAE improvement is 0.018°C (~0.49% relative); RMSE improvement is 0.021°C (~0.46% relative), computed from rounded values. Do not claim statistical significance without an uncertainty analysis.

**Recommended slide layout:** two comparable station diagrams and paired metric values; small seasonal-error or actual-hot-day residual chart as a second panel if space allows. Quantify annual/seasonal/heat-day subgroup denominators and verify values before publication. Discuss the long training-period neighbor gap as a possible limitation, not an established explanation for small incremental benefit.

**Suggested takeaway:** Spatial information yields a small observed improvement; additional station complexity is not automatically justified.

### 5.1 V2 spatial and physics ablations

| Matched comparison | Favorable MAE differences | Reported paired 95% intervals entirely favorable |
|---|---:|---:|
| Two-station plain vs local-only plain | 72/72 | 72/72 |
| Physics-guided vs two-station plain | 65/72 | 38/72 |

Source: [V2 evaluation reconciliation](https://github.com/KitePages/kitepages/blob/main/docs/weather-phase-d.md). The validation-selected variant is physics for 65 scenarios and plain for 7; this is a distinct statement from the 65/72 favorable test differences. The paired comparisons use identical rows and matched model families. The 500-draw UTC-day-block intervals are individual and unadjusted for multiple testing. The scenarios share historical data; they are not independent studies, and the ablations do not prove causation.

Physics-guided means derived quantities such as dew point, vapor pressure, solar elevation and daylight, not numerical atmospheric simulation. Dew point and vapor pressure are derived from available measurements rather than independent observations. Humidity predictions can be bounded to 0–100%; raw and projected metrics are separate.

**Visual:** V1 paired bars (3.670/3.652°C) and separate V2 count bars (72/72, 65/72, 38/72). The V1 panel measures a daily absolute MAE difference; the V2 panel counts favorable hourly scenarios.

### 5.2 Robustness and uncertainty

An independent V2 audit reviewed 44 flagged station-hour temperature jumps (10 in test). Flags are screening candidates, not proven measurement errors. Excluding test windows whose input or target was affected by either endpoint of a flagged jump left all 72 selected models ahead of persistence. Maximum absolute MAE changes were 0.0069°C and 0.0201 RH percentage points. This is robustness to the identified test windows, not proof about training anomalies.

Nominal 90% residual intervals had retrospective coverage 87.21–89.17%, slightly below target. Report coverage and interval width, not guaranteed live calibration. V1's year-block bootstrap uses only three test years, so uncertainty is imprecise. V2's original raw-prediction audit recomputed 3,960 checks across 1,886,203 experiment prediction rows; the 24h audit recomputed 5,760 checks across 1,884,456 rows. Repeated predictions across scenarios are not unique weather observations; numerical reconciliation does not establish prospective accuracy.

## 6. Slide 21 — Limitations & critical reflection

**Existing action title:** Reliable forecasting requires more than accuracy as methodological and operational risks remain

| Dimension | Evidence / limitation | Next step |
|---|---|---|
| Data quality | Weihenstephan-Dürnast has a 1,422-day unavailable-TXK interval in 2005–2008; station/instrument transitions exist. Cause of the gap not established. | Missingness sensitivity experiment; inspect station metadata. |
| Temporal availability | Historical archives do not prove D−1 records were published by the assumed 18:00 cutoff. | Verify actual release latency before operational claims. |
| Regression | V1 overall MAE 3.652°C; hot-day MAE 6.438°C and hot bias −6.438°C; V2 long-lead hot bias is also negative. | Inspect residuals by season, temperature and year. |
| Classification | V1 precision 30.6%, recall 58.5%; 86 false alarms and 27 missed events. V2 d=2h morning recall 17.3% (9/52). | Explore threshold trade-offs on development data; no test-based tuning. |
| Spatial contribution | Only ~0.49% MAE reduction with neighbors. | Assess uncertainty, missingness and incremental value. |
| Generalizability | One main target city, three regional stations, three held-out years; limited year-block uncertainty estimates. | Independent geographic and temporal validation. |
| Operational readiness | Experimental hourly 24-hour forecast is distinct from the retrospective daily model. | Verify actual deployment, data freshness, fallback and quality gates in the operational repository. |

Do not present the retrospective run as a production weather alert service or transfer its metrics to the hourly forecast.

### 6.1 What our results do and do not establish

- Original V1 partition boundary flaw: software correction and synthetic run passed, but corrected real-data result is unconfirmed. V2 embargoes address the identified time-boundary mechanism under assumed delays; actual historical data release latency remains unverified.
- A hot hour, sampled daytime maximum and daily TXK are distinct targets. No direct V1-to-V2 skill gain on daily heat classification has been established.
- The rare positives (65/1,096 days in V1 and 269/~26,200 hours in V2) cluster in time. Ordinary weather dominates overall MAE. Negative hot-subset bias pushes predictions below the threshold.
- We lack pressure, wind, cloud and precipitation inputs in the approved hourly core and lack archived professional forecasts as a benchmark. V2's hourly-only climatology is weak; a stronger seasonal/hourly climatology would be worthwhile future work.
- The new heat audit is post-hoc on already examined historical test data. Any event-focused classifier, threshold change or feature selection requires a new development protocol and fresh evaluation.
- One main target city, three test years, correlated station climates, station relocations and serial dependence limit generalizability.
- Ablations assess incremental predictive information, not causal importance of specific features. We have no verified complete SHAP/feature-importance analysis in this note.
- The fixed 06 UTC live pilot failed; a rolling daily experimental publication succeeded once on 16 December. Repeated prospective performance and availability remain open.

**Possible conclusion:** “Our retrospective results show that statistical machine learning can improve on persistence, particularly when recent spatial observations are available. Nevertheless, rare heat extremes remain systematically underestimated at longer horizons. The system is a research prototype and experimental demonstration, not a validated heat-warning service.”

## 7. Slide 8 — methodological context

The configured next-day Random Forest uses 16 features: 5 primary-station lags (1, 2, 3, 7, 14 days), 3 trailing means (3, 7, 14 days), 6 neighbor lags (2 stations × 1, 2, 3 days), and 2 cyclical target-day-of-year features (sin/cos). The ablated model uses 10.

The team previously discussed replacing the initially considered Heilbronn data because of leakage/comparability concerns. The final DWD source is verified; the precise original leakage mechanism is not established by the current repository. Describe this as risk mitigation, not proof of a defective original dataset. DWD alone does not eliminate leakage.

Code safeguards: complete daily calendar reindexing; exact station/date alignment; shift before rolling; exclude observed target and unavailable same-day/future weather; pipeline-contained median imputation fitted on development data only; chronological splits. Two dedicated feature tests check the time cutoff and missing-date alignment.

### 7.1 Missing data versus data leakage

| V1 station | Expected days | Present rows | Valid Tmax | Coverage |
|---|---:|---:|---:|---:|
| 03379 München-Stadt | 12,053 | 12,053 | 12,053 | 100% |
| 01262 München-Flughafen | 12,053 | 12,053 | 12,053 | 100% |
| 05404 Weihenstephan-Dürnast | 12,053 | 10,646 | 10,631 | 88.20% |

Weihenstephan's 1,422-day gap is 1 January 2005–22 November 2008 (1,407 absent rows, 15 missing/invalid TXK). V1 keeps the affected training years and station, with train-fitted median imputation of missing neighbor features. V2 starts in 2009 and excludes Weihenstephan, so that particular gap is outside V2. The gap is a data-quality issue, not itself leakage. Median replacement can create meteorologically unrealistic combinations; a V1 sensitivity experiment remains open.

The DWD metadata audit records station/instrument transitions, including Munich city's relocation in 1997 and Weihenstephan's transition near late 2008; the exact cause of the gap is not proven. It also corrected QN terminology (QN_3 wind, QN_4 climate including daily temperature); processing levels are not blanket invalidity flags. The naming correction did not change original TXK values. Hourly V2 uses its own QN_9 schema.

### 7.2 V2 feature architecture and temporal controls

We use a complete UTC hour index and exact station/reference-time alignment. DWD sentinel values become missing, labels are never imputed. Lagged observations, trailing statistics, changes and spatial differences are restricted to times no later than t−d. Dew point and vapor pressure use available temperature/RH; solar elevation and daylight use known geometry/time; cyclic hour and annual features encode seasonality. The 68 full columns are not 68 independent raw variables. Plain/local variants use subsets; optional weather groups and soil temperature are excluded. Preprocessing fits only on training, and horizon-specific embargoes require target reference time plus assumed delay to precede the next partition's first issue. Early selection and late interval calibration are separated with another boundary embargo.

**Slide 8 layout:** left data source/quality (initial source concern → verified DWD; gaps and alignment); right timeline “available observations ≤ t−d | issue t | target t+h”. A small label can distinguish the 16 daily and 68 full hourly features. A source change alone is not a leakage fix.

### 7.3 Slides 11–13 — model and training notes

**Slide 11 (RF architecture):** V1 regression trees output leaf-level target means; the ensemble averages them. Classification aggregates tree probabilities. V1 compared 100 trees/minimum leaf 3 and 160 trees/minimum leaf 5 (max_features=0.8 for both); the classifier uses 150 trees, minimum leaf 5, max_features=0.8, balanced_subsample class weights, seed 42. The selected regressor settings and probability cutoff must be retrieved from the archived model manifest before quoting them. RF is a tabular learner, not a physical simulator. V2 compares Ridge (alpha=10, median imputation/scaling), RF (24 trees, max_depth=10, min_samples_leaf=8) and HistGradientBoosting (max_iter=60, max_leaf_nodes=15). We should not imply that RF wins every V2 scenario.

**Slide 12 (targets):** V1 regression predicts next-day Tmax; a separate classifier predicts a hot-day probability. The 30°C observed threshold differs from the validation-selected probability alert threshold (teaching cost 1 false alarm / 4 misses). V2 predicts temperature and RH at each hourly lead. Its heat audit applies 30°C to regression outputs and does not train a new classifier.

**Slide 13 (training):** V1 uses chronological development, validation selection and train+validation refit, with the original boundary flaw disclosed. V2 uses 2009–2019 training, 2020–2022 early selection/late calibration, 2023–2025 test and horizon-aware embargoes; fitted estimators remain train-only. Fixed-family development backtests are diagnostics, not nested independently selected models. No random split or post-hoc test tuning.

### 7.4 Slides 19–20 — architecture and deployment

The 24h extension adds 72 scenarios (2 variables × 12 additional horizons × 3 delays), so 144 selected models are archived; one inference at a single delay uses 48 models (2 variables × 24 hours). Academic V2 12h results are frozen.

For +24h, delay 2h, historical fixed 06 UTC issuance, selected temperature MAE is 2.097°C vs persistence 2.676°C (21.6% reduction); RH MAE is 7.581 pp vs 9.672 pp (21.6% reduction), each on 1,091 rows. All 72 extension scenarios beat persistence on that historical subset; coverage ranges 83.79–97.16%. These are not results for every actual rolling issue time, and the extension has not had a dedicated heat audit.

**Suggested diagram:** DWD recent observations → UTC time/freshness checks → feature construction → frozen horizon-specific inference → verified forecast JSON → Cloudflare KV/Worker → bilingual responsive dashboard. Distinguish observed and forecast data. Weather condition artwork is based on observed DWD codes, not ML-predicted rain/clouds.

On 16 December the actual-hour rolling recovery [run 49900212202](https://github.com/KitePages/kitepages/actions/runs/49900212202) succeeded after the fixed 06 UTC pilot failed. Issue 20:00 UTC, generated 20:43:33 UTC; 48 model identities, 68 features, 24 horizons and 50 source station-hours verified; KV publication/read-back matched and Worker activation succeeded. The public browser/HTTP acceptance of this recovery and repeated schedule reliability were not confirmed in the reviewed evidence. Previous preview tests do not establish the current deployment. Once per UTC day is not guaranteed minimum 24h spacing; late jobs may leave expiry gaps. No paid upgrade initiated; actual account-wide costs not certified.

Sources: [24h training and evidence](https://github.com/KitePages/kitepages/blob/main/docs/weather-24h-training-and-live-evidence.md), [rolling daily roadmap](https://github.com/KitePages/kitepages/blob/main/docs/weather-daily-24h-roadmap.md). Verify current live status before presenting.

## 8. Extract charts from the saved artifact

Use the preserved archive branch and its restore instructions, not synthetic demo outputs. See [output guide](OUTPUT_GUIDE.md).

| Required asset | Source / action | Status |
|---|---|---|
| Actual vs. predicted | `outputs/test_predictions.csv` (target_date, target_tmax_c, random_forest) | Retrieve and plot |
| MAE/RMSE comparison | `outputs/regression_scores.csv` | Headline numbers verified |
| Annual performance | `outputs/error_analysis/annual_test_errors.csv`; cross-check against test_predictions.csv | Computed in audit; retrieve exact year rows |
| Confusion matrix & event metrics | `outputs/heat_event_scores.json`; cross-check heat_alert/hot_event columns | Headline numbers verified |
| Threshold analysis | Saved validation cost table and model metadata; inspect archived file names | Retrieve |
| Probability calibration | Saved heat_probability and hot_event; compute descriptive reliability bins with counts | Retrieve/compute if not already present |
| Spatial ablation | Regression scores and ablation_no_neighbors predictions | Headline numbers verified |
| Seasonal/extreme-day errors | Group archived predictions by target month/season and observed heat status; inspect error-analysis outputs | Retrieve/compute |
| Supplementary model comparison | `outputs/extra_models/` | Retrieve and report separately; no test-based reselection |

Existing PNGs may be reusable; inspect their labels and source values before inserting. The output archive contains 47 files (23 CSV, 10 PNG, 10 JSON, 3 joblib, 1 Markdown report). No new plots were generated by this presentation update. Annual metrics and heat-subset scores were computed in the supplementary audit; exact annual rows are available in its ZIP.

### 8.1 New evaluation outputs and chart construction

| File in new audit ZIP | Content | Use |
|---|---|---|
| v1.csv | Overall and yearly V1 regression/event results for four methods and classifier | Slides 15–17 |
| v2_hourly.csv | All 36 temperature scenarios, every lead and delay, overall/yearly scores for baselines/local/plain/physics/selected | Lead-time errors, recall, bias, annual robustness |
| v2_12h_window.csv | Complete 06 UTC windows, three delays and three methods | Early-warning diagnostic |
| summary.json | Consolidated overall metrics | Reference tables |
| score.py | Exact scoring logic | Reproduction / technical appendix |

The new ZIP contains metric tables, not original time-series rows or new chart images. The [V2 training archive](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/49111538918/artifacts/16674663797) contains original prediction Parquets and selected model metadata; the [original aggregated evaluation ZIP](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/49111538918/artifacts/16675346066) contains other metrics. Save copies before expiry.

For actual vs predicted use V1 target_date and target_tmax_c/random_forest; for V2 use Parquet UTC issue index plus horizon and observed/selected variant. Choose a predefined calendar week or clearly labeled illustrative episode for a zoom; do not pick an example to imply general skill. Annual charts use period=2023/2024/2025 from the new metric tables; display sample sizes and identical method/delay/horizon. No exact annual or seasonal numbers are invented here. Temperature errors are °C; RH errors are percentage points.

Each chart caption should identify version, target, test dates, method, delay/horizon when applicable, units and source run. Retain the V1 split caveat and V2 assumed-delay caveat.

## 9. Slide design & final checks

Use the provided slide master, Arial, US English, sentence-case headings, ampersands where appropriate, and consistent chart colors. Preserve existing action titles and subtitles. Prefer real charts over illustrative imagery for evaluation. Put the sample period, metric units and source in chart captions. Keep slide 15 regression, slide 16 classification, slide 17 ablation and slide 21 limitations distinct.

Before finalizing:
- [ ] Restore and verify archived artifact; use real DWD outputs only.
- [ ] Export readable actual/predicted, model comparison and yearly charts.
- [ ] Verify confusion matrix, threshold and event metrics.
- [ ] Verify spatial comparison and seasonal/extreme-day diagnostics.
- [ ] Distinguish retrospective daily and operational hourly claims.
- [ ] Update limitations with only verified findings; review as a team.


### 9.1 Suggested priorities within the existing deck

| Slide | Main message | Main visual |
|---|---|---|
| 8 | Data quality and time availability matter | Source decision + causal feature timeline |
| 11 | Statistical learning, not an atmospheric simulator | RF ensemble schematic |
| 12 | Regression and classification have different targets | V1 two outputs, V2 hourly scope separately |
| 13 | Chronological design and embargo | Train/validation/test timeline |
| 15 | Average errors improve against persistence | V1 bars; separate V2 lead-time panel |
| 16 | Extreme temperatures remain hard to detect early | V1 confusion matrix; V2 recall curves |
| 17 | Additional station information is useful in V2, less clear in V1 | V1 paired MAE; V2 ablation counts |
| 19 | 12h research extends to an experimental 24h demonstrator | 48-model inference flow |
| 20 | A verified experimental publication is not long-term validation | API architecture and verified screenshot if available |
| 21 | Average skill is not early heat-detection skill | Findings vs limitations; 9/52 morning windows |

### 9.2 Questions to prepare for

**Did changing datasets eliminate leakage?** No. DWD improves traceability; time alignment, training-only preprocessing, chronological splits and horizon-aware embargoes address specific leakage mechanisms. The initial V1 boundary bug is documented and the corrected empirical result is unconfirmed.

**What happened to the four-year gap?** V1 kept the station and affected training years, imputing missing features from training medians. V2 uses city/airport only from 2009 onward. Missing data and leakage are distinct.

**Why not deep learning?** Tabular lagged features and CPU constraints motivate a nonlinear tree ensemble for V1. V2 compares three estimator families on development. More complexity does not create missing atmospheric information.

**Is V2 better than V1?** It provides stronger evidence of relative skill for its own hourly target, but daily Tmax and hourly temperature are different tasks.

**Can the model forecast heat?** Short-lead V2 detects many hot hours, but most are missed at long lead and in the morning-window analysis. V1 point regression detected no hot days; the classifier improves recall at the cost of false alarms.

**Why good MAE but poor recall?** Extreme temperatures are rare. Overall MAE is dominated by ordinary conditions; hot-subset negative bias pushes forecasts below 30°C. We have not isolated the causal mechanisms.

**Are 72 favorable comparisons independent?** No. The experiments share historical weather periods. Paired intervals are individual and unadjusted.

**Is it a validated live warning system?** No. Historical availability is assumed, intervals do not guarantee live coverage and repeated prospective skill/reliability remain unverified.

**What would we improve?** Stronger seasonal/hourly and professional forecast baselines, verified issue-time data, an event-focused model with fresh validation, prospective testing. These are future work, not completed experiments.

### 9.3 Remaining work and evidence boundaries

Completed: real historical V1/V2 training and evaluation, archived predictions, V2 spatial/physics and anomaly-window audits, and the 16 December frozen-prediction heat audit. Remaining: real chart exports, exact annual/seasonal/selected-threshold values if used, current live screenshot verification, team/course scope confirmation, oral explanations. If V1 numbers remain central to the final scientific claim, the corrected real-data rerun is still unresolved. No additional tuning is needed to communicate the present findings.

We used AI-assisted development and documentation; the team remains responsible for checking and explaining the work and following course attribution requirements.

This expansion uses the executed audit and existing repository evidence. The representative 2h delay and four lead times were chosen for readability; complete tables are available in the linked artifact. We did not modify the original slide file, trained models, training configuration or live deployment.
