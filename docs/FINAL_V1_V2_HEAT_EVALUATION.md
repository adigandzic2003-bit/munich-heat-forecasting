# Final frozen-prediction evaluation — 2026-12-16

Status: executed retrospective supplementary audit, not a new training run or operational validation. [Successful run 49908367136](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/49908367136), [complete CSV/JSON/script artifact 17048697977](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/49908367136/artifacts/17048697977) (30-day retention). Workflow commit a86c302b71a34ec2c15439560b1d61fc8d9686a8. Both original archive digests and all 36 temperature prediction-file hashes verified. No changes to original model branches, weights, feature selection or thresholds.

## Scope
V1: daily TXK, 1993–2025, three stations, 16 full features; historical held-out target dates 2023–2025, 1,096 days, 65 hot days. Original split-boundary leakage caveat remains; corrected real-data rerun unconfirmed.
V2: hourly nominal reference temperature and RH, 2009–2025, two stations, 68 full features, 72 scenarios (12 horizons x 3 assumed delays x 2 targets); here 36 temperature scenarios scored at fixed 30 °C threshold, no classifier trained. Final model variant frozen from development. Historical 2023–25 period was already examined during the earlier research program. Results are ex-post diagnostics, not independent confirmation or operational calibration. Assumed delays are not proven historical availability. All 72 selected V2 models previously beat persistence overall; two-station plain beats local in 72/72 comparisons; physics beats plain in 65/72. Reported nominal 90% interval coverage 87.21–89.17%. The 24h product extension is not part of this supplementary audit.

## V1 original run (all days)
| Method | n | Hot n | MAE °C | RMSE °C | Hot MAE °C | Hot bias °C | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| persistence | 1096 | 65 | 4.078 | 5.151 | 3.957 | -3.732 | 24 | 41 | 41 | 36.9% | 36.9% | 36.9% |
| climatology | 1096 | 65 | 4.150 | 5.028 | 7.835 | -7.835 | 0 | 0 | 65 | — | 0.0% | 0.0% |
| random_forest | 1096 | 65 | 3.652 | 4.500 | 6.438 | -6.438 | 0 | 0 | 65 | — | 0.0% | 0.0% |
| ablation_no_neighbors | 1096 | 65 | 3.670 | 4.521 | 6.287 | -6.287 | 0 | 0 | 65 | — | 0.0% | 0.0% |
| heat_classifier | 1096 | 65 | — | — | — | — | 38 | 86 | 27 | 30.6% | 58.5% | 40.2% |

## V2 hourly — selected model and baselines at representative horizons
Each comparison uses identical eligible rows for a specific delay and horizon. Across horizons, timestamps and sample sizes may differ. Positive bias = overprediction. Precision undefined when no positive predictions.
| Method | n | Hot n | MAE °C | RMSE °C | Hot MAE °C | Hot bias °C | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| d=1h, h=1h, climatology | 26220 | 269 | 6.493 | 7.836 | 18.216 | -18.216 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=1h, h=1h, persistence | 26220 | 269 | 1.313 | 1.855 | 1.431 | -0.843 | 173 | 96 | 96 | 64.3% | 64.3% | 64.3% |
| d=1h, h=1h, selected | 26220 | 269 | 0.786 | 1.137 | 0.703 | -0.474 | 203 | 22 | 66 | 90.2% | 75.5% | 82.2% |
| d=1h, h=3h, climatology | 26213 | 269 | 6.493 | 7.836 | 18.216 | -18.216 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=1h, h=3h, persistence | 26213 | 269 | 2.343 | 3.204 | 3.419 | -3.033 | 96 | 173 | 173 | 35.7% | 35.7% | 35.7% |
| d=1h, h=3h, selected | 26213 | 269 | 1.204 | 1.680 | 1.440 | -1.348 | 151 | 38 | 118 | 79.9% | 56.1% | 65.9% |
| d=1h, h=6h, climatology | 26207 | 269 | 6.495 | 7.837 | 18.216 | -18.216 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=1h, h=6h, persistence | 26207 | 269 | 3.540 | 4.681 | 7.994 | -7.929 | 20 | 249 | 249 | 7.4% | 7.4% | 7.4% |
| d=1h, h=6h, selected | 26207 | 269 | 1.640 | 2.197 | 2.909 | -2.892 | 63 | 13 | 206 | 82.9% | 23.4% | 36.5% |
| d=1h, h=12h, climatology | 26195 | 269 | 6.498 | 7.840 | 18.215 | -18.215 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=1h, h=12h, persistence | 26195 | 269 | 4.455 | 5.730 | 11.933 | -11.933 | 0 | 269 | 269 | 0.0% | 0.0% | 0.0% |
| d=1h, h=12h, selected | 26195 | 269 | 2.035 | 2.652 | 3.643 | -3.640 | 26 | 6 | 243 | 81.3% | 9.7% | 17.3% |
| d=2h, h=1h, climatology | 26216 | 269 | 6.493 | 7.836 | 18.216 | -18.216 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=2h, h=1h, persistence | 26216 | 269 | 1.848 | 2.567 | 2.306 | -1.786 | 133 | 136 | 136 | 49.4% | 49.4% | 49.4% |
| d=2h, h=1h, selected | 26216 | 269 | 1.010 | 1.433 | 0.961 | -0.740 | 189 | 34 | 80 | 84.8% | 70.3% | 76.8% |
| d=2h, h=3h, climatology | 26211 | 269 | 6.493 | 7.836 | 18.216 | -18.216 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=2h, h=3h, persistence | 26211 | 269 | 2.792 | 3.768 | 4.772 | -4.515 | 66 | 203 | 203 | 24.5% | 24.5% | 24.5% |
| d=2h, h=3h, selected | 26211 | 269 | 1.382 | 1.884 | 1.959 | -1.935 | 118 | 27 | 151 | 81.4% | 43.9% | 57.0% |
| d=2h, h=6h, climatology | 26205 | 269 | 6.495 | 7.837 | 18.216 | -18.216 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=2h, h=6h, persistence | 26205 | 269 | 3.837 | 5.033 | 9.539 | -9.509 | 9 | 260 | 260 | 3.3% | 3.3% | 3.3% |
| d=2h, h=6h, selected | 26205 | 269 | 1.731 | 2.306 | 3.310 | -3.309 | 32 | 8 | 237 | 80.0% | 11.9% | 20.7% |
| d=2h, h=12h, climatology | 26193 | 269 | 6.498 | 7.840 | 18.214 | -18.214 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=2h, h=12h, persistence | 26193 | 269 | 4.406 | 5.656 | 11.338 | -11.338 | 0 | 269 | 269 | 0.0% | 0.0% | 0.0% |
| d=2h, h=12h, selected | 26193 | 269 | 2.072 | 2.691 | 3.833 | -3.830 | 22 | 1 | 247 | 95.7% | 8.2% | 15.1% |
| d=6h, h=1h, climatology | 26207 | 269 | 6.493 | 7.835 | 18.216 | -18.216 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=6h, h=1h, persistence | 26207 | 269 | 3.540 | 4.681 | 7.994 | -7.929 | 20 | 249 | 249 | 7.4% | 7.4% | 7.4% |
| d=6h, h=1h, selected | 26207 | 269 | 1.622 | 2.180 | 2.893 | -2.882 | 60 | 11 | 209 | 84.5% | 22.3% | 35.3% |
| d=6h, h=3h, climatology | 26203 | 269 | 6.494 | 7.836 | 18.216 | -18.216 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=6h, h=3h, persistence | 26203 | 269 | 4.076 | 5.316 | 10.838 | -10.822 | 4 | 265 | 265 | 1.5% | 1.5% | 1.5% |
| d=6h, h=3h, selected | 26203 | 269 | 1.797 | 2.380 | 3.400 | -3.386 | 36 | 7 | 233 | 83.7% | 13.4% | 23.1% |
| d=6h, h=6h, climatology | 26197 | 269 | 6.495 | 7.838 | 18.215 | -18.215 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=6h, h=6h, persistence | 26197 | 269 | 4.449 | 5.735 | 12.279 | -12.279 | 0 | 269 | 269 | 0.0% | 0.0% | 0.0% |
| d=6h, h=6h, selected | 26197 | 269 | 1.991 | 2.603 | 3.523 | -3.521 | 35 | 4 | 234 | 89.7% | 13.0% | 22.7% |
| d=6h, h=12h, climatology | 26185 | 269 | 6.498 | 7.839 | 18.213 | -18.213 | 0 | 0 | 269 | — | 0.0% | 0.0% |
| d=6h, h=12h, persistence | 26185 | 269 | 3.737 | 4.794 | 7.387 | -7.313 | 22 | 247 | 247 | 8.2% | 8.2% | 8.2% |
| d=6h, h=12h, selected | 26185 | 269 | 2.194 | 2.838 | 4.427 | -4.427 | 6 | 3 | 263 | 66.7% | 2.2% | 4.3% |

## V2 daily-window proxy
Fixed 06 UTC issuance; maximum of complete 07–18 UTC hourly reference labels. Not a full-day maximum (TXK), not directly comparable to V1. 52 positive windows per delay.
| Method | n | Hot n | MAE °C | RMSE °C | Hot MAE °C | Hot bias °C | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| d=1h, persistence | 1090 | 52 | 7.082 | 8.331 | 13.327 | -13.327 | 0 | 0 | 52 | — | 0.0% | 0.0% |
| d=1h, climatology | 1090 | 52 | 7.500 | 9.024 | 17.906 | -17.906 | 0 | 0 | 52 | — | 0.0% | 0.0% |
| d=1h, selected | 1090 | 52 | 2.439 | 3.083 | 3.688 | -3.681 | 10 | 0 | 42 | 100.0% | 19.2% | 32.3% |
| d=2h, persistence | 1090 | 52 | 7.236 | 8.555 | 14.123 | -14.123 | 0 | 0 | 52 | — | 0.0% | 0.0% |
| d=2h, climatology | 1090 | 52 | 7.500 | 9.024 | 17.906 | -17.906 | 0 | 0 | 52 | — | 0.0% | 0.0% |
| d=2h, selected | 1090 | 52 | 2.381 | 3.010 | 3.241 | -3.241 | 9 | 1 | 43 | 90.0% | 17.3% | 29.0% |
| d=6h, persistence | 1089 | 52 | 6.282 | 7.474 | 12.346 | -12.346 | 0 | 0 | 52 | — | 0.0% | 0.0% |
| d=6h, climatology | 1089 | 52 | 7.494 | 9.018 | 17.906 | -17.906 | 0 | 0 | 52 | — | 0.0% | 0.0% |
| d=6h, selected | 1089 | 52 | 2.569 | 3.233 | 3.516 | -3.516 | 10 | 1 | 42 | 90.9% | 19.2% | 31.7% |

## Interpretation
- V1 RF reduces overall MAE versus persistence but misses all 65 observed hot days and underpredicts hot-day Tmax by 6.44 °C on average; separate classifier catches 38/65 with 86 false positives.
- V2 d=2h, h=1h: 70.3% hot-hour recall, 84.8% precision; h=12h: 8.2% recall, 95.7% precision. General MAE improves versus persistence at these horizons while hot-hour negative bias grows.
- V2 06 UTC 12h-window maximum at d=2h catches 9/52 windows, misses 43 and raises one false alarm. High precision does not establish a reliable heat warning system.
- Both studies exhibit extreme-temperature underprediction; hourly and daily targets differ, so no direct V1-to-V2 skill gain is established.
- The complete artifact contains all 12 horizons per delay, annual partitions, baseline and ablation methods, confusion counts, MAE, RMSE and biases. This document retains the representative log summaries durably in Git. No claim of fresh training, prospective validation, corrected V1 rerun, independent course approval, or full-day V2 heat-event prediction.
