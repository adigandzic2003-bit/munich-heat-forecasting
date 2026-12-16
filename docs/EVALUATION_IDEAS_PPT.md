# Munich Weather Forecasting — evaluation ideas for the final PPT

**Planning note, 16 December 2026.** Preserve the existing slide order and action titles in the Munich Weather Forecasting deck (slides 1–21). This branch is presentation documentation, not a change to the model, a new empirical run, or a release. The scientific next-day DWD study and the experimental operational 24-hour forecast must be kept separate.

## 1. Slide allocation

| Slide | Existing topic | Recommended content |
|---|---|---|
| 8 | Feature engineering & leakage prevention | 16 inputs, causal weather cutoff, data-source decision |
| 11 | Random Forest architecture | Actual tree ensemble and aggregation |
| 12 | Regression & classification | Next-day Tmax and probability of Tmax ≥ 30°C |
| 13 | Training & validation | Chronological split, validation-only parameter/threshold selection, final refit |
| **15** | **Regression performance** | Actual vs. predicted temperature; MAE/RMSE comparison; annual performance |
| **16** | **Heat-event classification** | Confusion matrix, precision/recall/F1, threshold and probability diagnostics |
| **17** | **Spatial ablation & error analysis** | Controlled with/without-neighbors comparison; seasonal and extreme-day diagnostics |
| 19 | 24-hour forecasting architecture | Separate operational multi-horizon experiment; verify latest implementation before claiming readiness |
| 20 | Deployment | GitHub Actions, validation gates, Cloudflare/dashboard; verify deployment status separately |
| **21** | **Critical reflection** | Data, model, event detection, spatial, generalizability and operational limitations |

Slides 4, 6, 7 and 10 can be prepared by other team members using supplied technical facts. Slide 21 is a shared reflection with technical input. This is a proposed allocation, not an agreed assignment.

## 2. Evidence and evaluation protocol

Source of record: [archived empirical DWD run, 28 November 2026](EMPIRICAL_DWD_RUN_2026-11-28.md), [experiment protocol](EXPERIMENT_PROTOCOL.md), [data quality audit](DWD_DATA_QUALITY_AUDIT_2026-11-28.md). Exact evaluated commit: `31f2963ec69d015db792ad841f12a69520ade172`. [GitHub Actions run 46082220127](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/46082220127). [Preserved artifact and original inputs](https://github.com/adigandzic2003-bit/munich-heat-forecasting/tree/archive/dwd-2026-11-28/research-archive/2026-11-28).

- Historical DWD daily observations, configured 1993–2025; 34,752 present station/day rows across three stations.
- Target: München-Stadt next-day daily maximum temperature; hot day defined as observed Tmax ≥ 30°C.
- Assumed issue time D at 18:00 Europe/Berlin; latest permitted measured weather D−1. Real-time DWD reporting latency is not verified.
- Training target dates through 2019; validation 2020–2022; held-out test 2023–2025 (1,096 days, 65 observed hot days).
- Choose hyperparameters and alert threshold on development data only, then refit on train + validation and score once on the final test. Do not select new winners on test.
- All metrics below refer to the archived retrospective run, not the live dashboard.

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
- Compact annual performance chart or table: MAE/RMSE and sample size for 2023, 2024 and 2025 separately. Annual values are **not extracted in this note**; use archived annual error data and check against predictions. If crowded, move details to appendix rather than change the main storyline.

**Suggested takeaway:** Random Forest reduces held-out temperature error compared with historical baselines, but material forecast error remains.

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

## 5. Slide 17 — Spatial ablation & error analysis

**Existing action title:** Spatial ablation tests whether neighboring stations provide additional predictive information

| Configuration | Input count | MAE (°C) | RMSE (°C) |
|---|---:|---:|---:|
| Munich only | 10 | 3.670 | 4.521 |
| Munich + airport + Weihenstephan-Dürnast | 16 | 3.652 | 4.500 |

Controlled ablation: same evaluation dates and regressor configuration, remove the six neighbor lag inputs. The absolute MAE improvement is 0.018°C (~0.49% relative); RMSE improvement is 0.021°C (~0.46% relative), computed from rounded values. Do not claim statistical significance without an uncertainty analysis.

**Recommended slide layout:** two comparable station diagrams and paired metric values; small seasonal-error or actual-hot-day residual chart as a second panel if space allows. Quantify annual/seasonal/heat-day subgroup denominators and verify values before publication. Discuss the long training-period neighbor gap as a possible limitation, not an established explanation for small incremental benefit.

**Suggested takeaway:** Spatial information yields a small observed improvement; additional station complexity is not automatically justified.

## 6. Slide 21 — Limitations & critical reflection

**Existing action title:** Reliable forecasting requires more than accuracy as methodological and operational risks remain

| Dimension | Evidence / limitation | Next step |
|---|---|---|
| Data quality | Weihenstephan-Dürnast has a 1,422-day unavailable-TXK interval in 2005–2008; station/instrument transitions exist. Cause of the gap not established. | Missingness sensitivity experiment; inspect station metadata. |
| Temporal availability | Historical archives do not prove D−1 records were published by the assumed 18:00 cutoff. | Verify actual release latency before operational claims. |
| Regression | Test MAE 3.652°C; extreme-day accuracy must be quantified separately. | Inspect residuals by season, temperature and year. |
| Classification | Precision 30.6%, recall 58.5%; 86 false alarms and 27 missed events. | Explore threshold trade-offs on development data; no test-based tuning. |
| Spatial contribution | Only ~0.49% MAE reduction with neighbors. | Assess uncertainty, missingness and incremental value. |
| Generalizability | One main target city, three regional stations, three held-out years; limited year-block uncertainty estimates. | Independent geographic and temporal validation. |
| Operational readiness | Experimental hourly 24-hour forecast is distinct from the retrospective daily model. | Verify actual deployment, data freshness, fallback and quality gates in the operational repository. |

Do not present the retrospective run as a production weather alert service or transfer its metrics to the hourly forecast.

## 7. Slide 8 — methodological context

The configured next-day Random Forest uses 16 features: 5 primary-station lags (1, 2, 3, 7, 14 days), 3 trailing means (3, 7, 14 days), 6 neighbor lags (2 stations × 1, 2, 3 days), and 2 cyclical target-day-of-year features (sin/cos). The ablated model uses 10.

The team previously discussed replacing the initially considered Heilbronn data because of leakage/comparability concerns. The final DWD source is verified; the precise original leakage mechanism is not established by the current repository. Describe this as risk mitigation, not proof of a defective original dataset. DWD alone does not eliminate leakage.

Code safeguards: complete daily calendar reindexing; exact station/date alignment; shift before rolling; exclude observed target and unavailable same-day/future weather; pipeline-contained median imputation fitted on development data only; chronological splits. Two dedicated feature tests check the time cutoff and missing-date alignment.

## 8. Extract charts from the saved artifact

Use the preserved archive branch and its restore instructions, not synthetic demo outputs. See [output guide](OUTPUT_GUIDE.md).

| Required asset | Source / action | Status |
|---|---|---|
| Actual vs. predicted | `outputs/test_predictions.csv` (target_date, target_tmax_c, random_forest) | Retrieve and plot |
| MAE/RMSE comparison | `outputs/regression_scores.csv` | Headline numbers verified |
| Annual performance | `outputs/error_analysis/annual_test_errors.csv`; cross-check against test_predictions.csv | Retrieve annual values |
| Confusion matrix & event metrics | `outputs/heat_event_scores.json`; cross-check heat_alert/hot_event columns | Headline numbers verified |
| Threshold analysis | Saved validation cost table and model metadata; inspect archived file names | Retrieve |
| Probability calibration | Saved heat_probability and hot_event; compute descriptive reliability bins with counts | Retrieve/compute if not already present |
| Spatial ablation | Regression scores and ablation_no_neighbors predictions | Headline numbers verified |
| Seasonal/extreme-day errors | Group archived predictions by target month/season and observed heat status; inspect error-analysis outputs | Retrieve/compute |
| Supplementary model comparison | `outputs/extra_models/` | Retrieve and report separately; no test-based reselection |

Existing PNGs may be reusable; inspect their labels and source values before inserting. The output archive contains 47 files (23 CSV, 10 PNG, 10 JSON, 3 joblib, 1 Markdown report). No new plots or annual metrics have been generated by this planning note.

## 9. Slide design & final checks

Use the provided slide master, Arial, US English, sentence-case headings, ampersands where appropriate, and consistent chart colors. Preserve existing action titles and subtitles. Prefer real charts over illustrative imagery for evaluation. Put the sample period, metric units and source in chart captions. Keep slide 15 regression, slide 16 classification, slide 17 ablation and slide 21 limitations distinct.

Before finalizing:
- [ ] Restore and verify archived artifact; use real DWD outputs only.
- [ ] Export readable actual/predicted, model comparison and yearly charts.
- [ ] Verify confusion matrix, threshold and event metrics.
- [ ] Verify spatial comparison and seasonal/extreme-day diagnostics.
- [ ] Distinguish retrospective daily and operational hourly claims.
- [ ] Update limitations with only verified findings; review as a team.
