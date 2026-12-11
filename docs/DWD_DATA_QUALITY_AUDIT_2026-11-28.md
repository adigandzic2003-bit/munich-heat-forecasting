# DWD data-quality audit — historical empirical run, 28 November 2026

**Status:** Real-data artifact audit, exact-byte source ZIP backup, DWD metadata extraction, raw TXK spot checks, and correction of QN field names completed on 11 December 2026. **Still unresolved:** the causal origin of the historical station gap, a sensitivity test for missing neighbor features, and real-time availability at the hypothetical 18:00 forecast cutoff. Results derive from the real DWD archives and model-run artifact, not synthetic data.

## Provenance and reproducibility

- Source: DWD Climate Data Center, historical daily `kl` observations, 1993-01-01–2025-12-31.
- Empirical source commit: [`31f2963`](https://github.com/adigandzic2003-bit/munich-heat-forecasting/commit/31f2963ec69d015db792ad841f12a69520ade172).
- Original execution: [GitHub Actions 46082220127](https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/46082220127).
- Original artifact integrity SHA-256: `406a90b64f0ff04984c691dd84292dfa15148f407b3955b9eb1e3830fce621d2`.
- Persistent output-archive branch: [`archive/dwd-2026-11-28`](https://github.com/adigandzic2003-bit/munich-heat-forecasting/tree/archive/dwd-2026-11-28/research-archive/2026-11-28).
- Exact input ZIP hashes were recorded in `outputs/provenance.json` (also transcribed in `docs/EMPIRICAL_DWD_RUN_2026-11-28.md`). The three original ZIP inputs are now preserved in `research-archive/2026-11-28/inputs/raw/` on the archival GitHub branch; SHA-256 matches the historical run exactly. Two Parquet files were regenerated from those verified ZIPs and saved in `inputs/processed/`. The versioned input manifest contains every hash and file size.

## 1. Completeness and range

| Station | Role | Expected dates | Present rows | Valid TXK | Missing calendar dates | Missing/invalid TXK | Coverage | Range, °C |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 03379 München-Stadt | Target | 12,053 | 12,053 | 12,053 | 0 | 0 | 100.00% | -10.7 to 37.0 |
| 01262 München-Flughafen | Neighbor | 12,053 | 12,053 | 12,053 | 0 | 0 | 100.00% | -12.1 to 37.1 |
| 05404 Weihenstephan-Dürnast | Neighbor | 12,053 | 10,646 | 10,631 | 1,407 | 1,422 | 88.20% | -11.8 to 36.5 |

**Source tables:** `outputs/station_audit/station_quality.csv`, `outputs/quality_audit.csv` from the empirical artifact. All 34,752 present station/day rows were retained by the basic check; no conflicting duplicate dates or values outside the configured `[-50, 55] °C` plausibility bounds were reported.

### Critical missing interval

`outputs/station_audit/missing_runs.csv` records one continuous unavailable-TXK interval for **05404 from 2005-01-01 through 2008-11-22, 1,422 days**, combining 1,407 absent date rows with 15 rows whose TXK is missing/invalid. We have **not established the causal mechanism**, but the original DWD station and instrument history confirms a site/instrument transition in November 2008 (see below). Do not attribute the full gap to a particular cause without further evidence.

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

A missing **wind** processing level does not mean `TXK` is missing. Raw ZIP samples independently confirm the `QN_3` versus `QN_4` column meanings; rerunning the full pipeline with the corrected code will regenerate appropriately named audit outputs.

## 3. Verified station-history changes from ORIGINAL ZIP metadata

DWD-supplied `Metadaten_Geographie*`, `Metadaten_Geraete_Lufttemperatur_Maximum*` and `Metadaten_Stationsname*` were extracted *without altering their contents* and archived at [station_metadata](https://github.com/adigandzic2003-bit/munich-heat-forecasting/tree/archive/dwd-2026-11-28/research-archive/2026-11-28/inputs/station_metadata). Changes are documented in the original dated records:

| Station | Official station history within study window | Implication for analysis |
| --- | --- | --- |
| **03379 München-Stadt** | **1997-07-08** moved from 48.1359 N, 11.5511 E, 520.0 m to 48.1632 N, 11.5429 E, 515.37 m. Maximum-temperature apparatus changed from conventional maximum thermometer to electronic **PT 100**. | Structural change inside training period; any simple 1993–2025 climate trend may partly reflect this station discontinuity. |
| **01262 München-Flughafen** | Geographical history entries **2002-05-17**, **2008-11-28** (same recorded coordinates as prior interval), and **2011-09-21**. Current recorded location 48.3477 N, 11.8134 E, 445.5 m. PT 100 maximum-temperature measurement recorded throughout. | Multiple station/site metadata transitions in training. The 2008 entry alone does not establish a physical location move. |
| **05404 Weihenstephan-Dürnast** | The station history changes from 470.0 m (1987-02-01–2008-11-16) to **477.1 m effective 2008-11-17**, with new coordinates 48.4024 N, 11.6946 E. Maximum-thermometer metadata ends 2004-09-30; **PT 100** begins 2008-11-17. Station name changes to Weihenstephan-Dürnast on 2008-11-10. | The instrumentation/site transition is close to the observed missing interval 2005-01-01–2008-11-22. **Temporal association is not proof of cause.** |

The `configs/default.yaml` modern coordinates/elevation are approximate and broadly consistent with the final historical DWD records, although for example Munich-Stadt's recorded latitude is **48.1632** (config: 48.1631), not identical. Retain the timestamped location history for scientific claims rather than assuming a station is geographically invariant.

## 4. Direct original-DWD TXK spot checks

The archived [RAW_METADATA_AUDIT.json](https://github.com/adigandzic2003-bit/munich-heat-forecasting/blob/archive/dwd-2026-11-28/research-archive/2026-11-28/inputs/station_metadata/RAW_METADATA_AUDIT.json) reads the original `produkt_klima_tag_*.txt` file in each exact-hash station ZIP; raw headers/values were stripped of DWD whitespace. The samples show:

| Station/date | Raw TXK (°C) | QN_4 | Cross-check |
| --- | ---: | --- | --- |
| München-Stadt, 2023-08-20 | 33.4 | 9 | Identical to held-out `outputs/test_predictions.csv` target on 2023-08-20 (33.4). |
| München-Stadt, 2025-07-01 | 33.4 | 9 | Identical to held-out `outputs/test_predictions.csv` target on 2025-07-01 (33.4). |
| Weihenstephan-Dürnast, 2004-12-31 | 2.2 | 3 | Valid final reading immediately before missing block. |
| Weihenstephan-Dürnast, 2005-01-01 | no row | — | Missing interval begins in the historical daily series. |
| Weihenstephan-Dürnast, 2008-11-22 | -999 | -999 | Daily row exists but `TXK` is missing, correctly mapped to NaN. |
| Weihenstephan-Dürnast, 2008-11-23 | 0.0 | 9 | Daily TXK resumes immediately after the gap. |

Two independent city target values from the original archive exactly agree with the previously exported ML test labels. All three raw ZIP SHA-256 hashes match the original run's `provenance.json`.

## 5. Remaining limitations and acceptance requirements

1. **Forecast cutoff:** Historical `TXK` cannot prove that D-1 daily summaries were accessible by **18:00 local time** at the origin date. Claims remain **retrospective hypothetical forecasts**, not live operational forecasts. **Pending independent release-latency verification.**
2. **Train-period missingness and shift:** The long 05404 gap falls inside training. The train-only median imputer may substitute values for neighbor-temperature features; quantify missing rates by feature and run a robustness experiment excluding the affected years or station. **Pending.**
3. **Interpretation of station transitions:** Exact location, instrument, and name histories are verified, but a weather/administrative cause of the data outage is **not** proven; the relocations and sensor changes can affect comparability over decades.
4. **Repeat original evaluation after renamed QC columns:** Temperature feature values are unchanged by the fix, but a complete empirical rerun would refresh the audit tables to correct QN terminology.
5. **Source version:** DWD historical archives can be revised. Archive SHA-256 matching is mandatory for *exact* reproduction; newly downloaded archives with a changed SHA are different versions.

## Official sources

- [DWD 2024 daily climate observations schema / quality controls](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/BESCHREIBUNG_obsgermany-climate-daily-kl_de.pdf): dataset version v24.3, QN definitions and format groups, historical archive includes observation and station/measurement metadata.
- [DWD historical daily KL archive index](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/historical/).
- [Project empirical result provenance](EMPIRICAL_DWD_RUN_2026-11-28.md).

**Audit verdict:** Original ZIP input hashes, daily TXK spot checks, and official historical station and instrument metadata are now independently verified. Munich-Stadt and airport coverage is complete; 05404 has a 1,422-day gap whose end closely coincides with a documented 2008 station/instrument transition (causality unproven). QN_3/QN_4 processing-level names were corrected and 32 offline tests passed. The 18:00 issue-time assumption, train-period missingness sensitivity, and presentation-ready causal interpretation remain open. Do not exclude observations simply because QN equals 3 or 9.