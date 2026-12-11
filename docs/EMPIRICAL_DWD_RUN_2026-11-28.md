# Archived empirical DWD run — 28 November 2026

This document records an **executed retrospective DWD-data evaluation**, not synthetic demo metrics or an operational weather forecast. The research output was archived on 11 December 2026, prior to the GitHub Actions artifact expiration.

## Exact source

- Repository: `adigandzic2003-bit/munich-heat-forecasting`
- Run: [GitHub Actions #46082220127](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/46082220127)
- Artifact: `p4-weather-research-46082220127` (ID `15236469164`)
- Git commit: `31f2963ec69d015db792ad841f12a69520ade172`
- Original downloaded GitHub artifact SHA-256: `406a90b64f0ff04984c691dd84292dfa15148f407b3955b9eb1e3830fce621d2`
- Original artifact: 47 files (23 CSV, 10 PNG, 10 JSON, 3 joblib, 1 Markdown report).
- GitHub artifact's scheduled expiration: 2026-12-18 23:24:26 UTC. An independent preserved copy, including a SHA-256 manifest and a reproduction guide, is held by the project owner outside GitHub Actions.
- The exact 18.2 MB output artifact is now preserved as 14 raw binary chunks on the dedicated Git branch [`archive/dwd-2026-11-28`](https://github.com/adigandzic2003-bit/munich-heat-forecasting/tree/archive/dwd-2026-11-28/research-archive/2026-11-28). The regular `main` branch holds only code and documentation. Run the archival branch's `restore.sh` to reconstruct and verify the original ZIP.

## Input provenance

The original DWD ZIP input files were used in the workflow, but **not included** in its exported `outputs/` artifact. On 2026-12-11, all three original input ZIPs were **independently re-downloaded and SHA-256 matched** to the 2026-11-28 provenance, then committed to the `archive/dwd-2026-11-28` Git branch under `research-archive/2026-11-28/inputs/raw/`. The matching derivatives `inputs/processed/weather_clean.parquet` and `feature_table.parquet` were regenerated from those exact source ZIPs. Their hashes appear in `inputs/INPUTS_ARCHIVE_MANIFEST.json`. Names and source hashes:

| DWD station | Original ZIP name | SHA-256 |
| --- | --- | --- |
| 01262 | `tageswerte_KL_01262_19920517_20251231_hist.zip` | `338fa1204729c280250970fd738963a1026812b74ffe3ddb147b9d579a397817` |
| 03379 | `tageswerte_KL_03379_19540601_20251231_hist.zip` | `0c6a4b938c2e777dab670555217119b3a00f5f30d5abbf27867634947eb78a97` |
| 05404 | `tageswerte_KL_05404_19360701_20251231_hist.zip` | `73cb32e9b1afb36482de1ad704bc98e03ba3758f4034f01c95bf6f12cc1c4532` |

The original Actions artifact also does **not** contain `data/processed/*.parquet`; however, both derived Parquet files have now been regenerated from exactly matching original DWD ZIP bytes and archived separately on the dedicated Git branch. They are **newly generated derived files**, not byte-identical copies from the old Actions runner.

## Reproducible environment

From `provenance.json`: Python 3.12.16; Pandas 2.3.3; NumPy 2.5.5; scikit-learn 1.9.1. The input/configuration hashes and run details are preserved in the exported JSON files.

Run at the corresponding commit:

```bash
git checkout 31f2963ec69d015db792ad841f12a69520ade172
python -m pip install -e '.[test]'
pytest -q
python -m heat_forecasting.pipeline --config configs/default.yaml
```

Historical DWD archives can change; compare downloaded ZIP input hashes before treating a rerun as an exact reproduction.

## Test period results

Train targets to 2019-12-31, validation 2020–2022, held-out test 2023–2025 (1,096 days, 65 observed hot days).

| Prediction method | Test MAE (°C) | Test RMSE (°C) |
| --- | ---: | ---: |
| Persistence | 4.078 | 5.151 |
| Seasonal climatology | 4.150 | 5.028 |
| Random forest | 3.652 | 4.500 |
| Random forest without neighbors | 3.670 | 4.521 |

Heat-event classifier: TP=38, FP=86, FN=27, TN=945; recall=0.585; precision=0.306; Brier score=0.0512.

These are extracted from the archived `regression_scores.csv`, `heat_event_scores.json` and `run_manifest.json`. Their scientific interpretation and DWD quality-code review still require human scrutiny. In particular, daily archive reporting latency at the assumed forecast cutoff was not verified. The project is **not** a production/live alert system.

## Archive integrity check

The exported GitHub artifact was downloaded, decompressed, and verified with ZIP CRC checks (no errors) on 11 December 2026. A second verified distribution contains all 47 output files unchanged along with `MANIFEST.json`, `SHA256SUMS.txt`, and `README_ARCHIVE.md`. The latter ZIP has SHA-256 `a6547419d07777dcb6bd02a7e834c6a1b5d7a93d5f6373d5b06dd92dab417d5d`.

If a separate archived copy is lost, check the project owner's backup location. The GitHub Actions artifact itself is short-lived.
