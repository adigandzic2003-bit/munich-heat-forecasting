# DWD data-quality audit — historical empirical run, 28 November 2026

**Status:** Completed artifact-based audit and correction of the DWD quality-level field names. **Not yet independently verified:** original DWD ZIP contents, individual raw TXK examples, station-move/instrument metadata and real-time observation availability at the nominal 18:00 forecast cutoff. Results below are taken from the **real DWD workflow artifact**, not from synthetic data.

## Provenance and reproducibility

- Source: DWD Climate Data Center, historical daily `kl` observations, 1993-01-01–2025-12-31.
- Empirical source commit: [`31f2963`](https://github.com/adigandzic2003-bit/munich-heat-forecasting/commit/31f2963ec69d015db792ad841f12a69520ade172).
- Original execution: [GitHub Actions 46082220127](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/46082220127).
- Original artifact integrity SHA-256: `406a90b64f0ff04984c691dd84292dfa15148f407b3955b9eb1e3830fce621d2`.
- Persistent output-archive branch: [`archive/dwd-2026-11-28`](https://github.com/adigandzic2003-bit/munich-heat-forecasting/tree/archive/dwd-2026-11-28/research-archive/2026-11-28).
- Exact input ZIP hashes were recorded in `outputs/provenance.json` (also transcribed in `docs/EMPIRICAL_DWD_RUN_2026-11-28.md`). Input ZIP files and derived Parquet are absent from the initial output artifact; their exact-byte preservation is a separate task.

## 1. Completeness and range

| Station | Role | Expected dates | Present rows | Valid TXK | Missing calendar dates | Missing/invalid TXK | Coverage | Range, °C |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 03379 München-Stadt | Target | 12,053 | 12,053 | 12,053 | 0 | 0 | 100.00% | -10.7 to 37.0 |
| 01262 München-Flughafen | Neighbor | 12,053 | 12,053 | 12,053 | 0 | 0 | 100.00% | -12.1 to 37.1 |
| 05404 Weihenstephan-Dürnast | Neighbor | 12,053 | 10,646 | 10,631 | 1,407 | 1,422 | 88.20% | -11.8 to 36.5 |

**Source tables:** `outputs/station_audit/station_quality.csv`, `outputs/quality_audit.csv` from the empirical artifact. All 34,752 present station/day rows were retained by the basic check; no conflicting duplicate dates or values outside the configured `[-50, 55] °C` plausibility bounds were reported.

### Critical missing interval

`outputs/station_audit/missing_runs.csv` records one continuous unavailable-TXK interval for **05404 from 2005-01-01 through 2008-11-22, 1,422 days**, combining 1,407 absent date rows with 15 rows whose TXK is missing/invalid. We have **not established the meteorological or administrative cause**. The DWD ZIP's `Metadaten_*` historical station/instrument records must be checked before inferring relocation or sensor malfunction.

Shared valid days: München-Stadt ↔ Flughafen **12,053/12,053 (100%)**; each of those two with Weihenstephan-Dürnast **10,631/12,053 (88.20%)**. No naive row-offset joins or future-informed interpolation are justified. The gap lies in the *training* period (through 2019), not the held-out test period (2023–2025).

## 2. Quality-level semantics (source-code issue identified and fixed)

Official DWD documentation defines **QN as the quality-control processing level**, not a simple accept/reject flag or evidence that a specific reading is unreliable. In the daily-KL format:

- **`QN_3` covers the following wind columns (`FX`, `FM`)**. It was incorrectly named `quality_flag_rain` in the archived version of `acquisition.py` / `station_audit.py`.
- **`QN_4` covers the following climate columns, including rainfall and daily temperatures (`TXK`)**. It was misleadingly named `quality_flag_temp` in that version.
- The corrected parser names are **`quality_level_wind`** and **`quality_level_climate`**, and the corrected audit reports them separately.
- Quality processing levels **3** (automatic checks and correction), **9** (not all parameters corrected), **10** (quality control and correction completed) must **not** be treated as blanket invalid measurements. This field-name correction changes the audit terminology, **not** the temperature-feature training values or the old run's reported predictive metrics. A new run is necessary to regenerate the corrected flags table.

The archived CSV contained the following counts (old names are relabelled below according to DWD column grouping):

| Station | QN_4: climate values | QN_3: wind values |
| --- | --- | --- |
| 03379 | `10: 6,482`, `9: 5,571` | `10: 11,838`, `3: 215` |
| 01262 | `10: 10,743`, `9: 1,310` | `10: 10,195`, `3: 1,848`, `missing: 10` |
| 05404 | `9: 6,248`, `3: 3,228`, `10: 1,155`, `missing: 15` | `10: 7,619`, `3: 384`, `missing: 2,643` |

A missing **wind** processing level does not mean `TXK` is missing. In the next empirical run, compare the corrected output directly to DWD's original columns.

## 3. Known limitations and acceptance requirements

1. **Station identity, geography, elevation and changes in instruments:** Values in `configs/default.yaml` were not yet compared to the dated `Metadaten_Geographie*`, `Metadaten_Geraete*` and `Metadaten_Parameter*` within each original DWD ZIP. The station-level metadata files are explicitly included with DWD historical archives. **Pending.**
2. **Spot check raw readings:** At least five known calendar dates (including the 2005–2008 gap boundary and hot days) must be matched to the raw `produkt_klima_tag_*.txt`, including handling of `-999`. **Pending original archive retrieval.**
3. **Forecast cutoff:** Historical `TXK` cannot by itself prove that D-1 reports were publicly available by 18:00 local time on forecast origin D. The correct claim remains a **retrospective hypothetical forecast**. **Pending operational-source verification.**
4. **Seasonal missingness and distribution shift:** The 2005–2008 gap is in the training window. The train-only median imputer may substitute values for neighbor features; record missing fractions by feature and test the importance of this imputation. **Pending follow-up sensitivity analysis.**
5. **Source version:** DWD historical archives are versioned and may be updated annually. Retained exact ZIP SHA-256 hashes are required for an exact reproducible study. A new archive with the same station ID but a changed SHA is **not the original input**.

## Official sources

- [DWD 2024 daily climate observations schema / quality controls](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/BESCHREIBUNG_obsgermany-climate-daily-kl_de.pdf): dataset version v24.3, QN definitions and format groups, historical archive includes observation and station/measurement metadata.
- [DWD historical daily KL archive index](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/historical/).
- [Project empirical result provenance](EMPIRICAL_DWD_RUN_2026-11-28.md).

**Audit verdict:** Stable, complete Munich-Stadt target series within 1993–2025; complete airport neighbor within the same interval; substantial and precisely localized historical outage at station 05404. Temperature quality processing codes are now mapped correctly in the source code, but raw station metadata, exact raw-value checks, and operational data-availability assumptions remain open. No automatic exclusion of observations solely because their QN equals 3 or 9 is warranted.