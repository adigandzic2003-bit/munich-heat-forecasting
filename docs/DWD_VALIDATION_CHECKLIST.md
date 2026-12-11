# Real-data validation checklist (must complete before submission)

- [x] Execute `python -m heat_forecasting.pipeline --config configs/default.yaml` against DWD daily-KL archives (2026-11-28, run 46082220127).
- [x] Confirm all configured station IDs resolved in the successfully completed 2026-11-28 empirical run.
- [x] Inspect `outputs/station_audit/station_quality.csv`: 03379 and 01262 complete, 05404 has a 1,422-day gap 2005–2008.
- [x] Examine `outputs/station_audit/raw_quality_codes.csv` and official DWD definitions; corrected QN_3 (wind) versus QN_4 (climate) processing-level names. Neither 3 nor 9 automatically invalidates TXK. See `DWD_DATA_QUALITY_AUDIT_2026-11-28.md`.
- [ ] Compare configured coordinates/elevation and station identity against DWD `KL_Tageswerte_Beschreibung_Stationen.txt` and archive documentation; note any relocations or instrumentation changes.
- [ ] Check a handful of dates manually against the archived text, including sentinel `-999` and daily `TXK` values.
- [x] Inspect `outputs/research_checks.json` and `outputs/feature_availability.json`: all recorded temporal assertions true; operational data-release latency not proved.
- [ ] Investigate strange chronology, summer-only missingness and gaps rather than replacing missing values using future outcomes.
- [ ] Open the held-out temperature timeline, heat-episode plot, calibration plot and station-by-season scores.
- [ ] Check if 18:00 CET forecasts really could use D-1 daily reports. Otherwise report the work as explicitly retrospective.
- [ ] Read `outputs/research_report.md`; use actual observed-data results, not synthetic demonstration figures, in the presentation.
- [x] Record source run date, original ZIP SHA256 hashes and package versions in `outputs/provenance.json`; archived verified copy and `docs/EMPIRICAL_DWD_RUN_2026-11-28.md`.
- [ ] Have each team member explain the model selection, spatial ablation and validation/test split.

See also: [DWD data-quality audit](DWD_DATA_QUALITY_AUDIT_2026-11-28.md).\n\nSource: https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/
