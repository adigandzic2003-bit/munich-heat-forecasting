# P4 implementation checklist / Week of 23–27 November 2026

- [x] Deterministic synthetic test fixture and baseline pipeline.
- [x] DWD archive parser and Pandas/Parquet data model.
- [x] Chronological training/validation/test split and expanding backtests.
- [x] Persistence, climatology, Random Forest and required neighbor-feature ablation.
- [x] Temperature and hot-day metrics, Brier and calibration figures.
- [x] EDA, heat episodes and supplemental regression models.
- [x] Detailed station/date coverage and raw quality-code tables.
- [x] MAE/RMSE by target station and season on shared held-out dates.
- [x] Validation-only threshold cost-sensitivity table.
- [x] One illustrative issued forecast with explicit feature cutoff.
- [x] Versioned pipeline, model artifacts and SHA256 provenance manifest.
- [x] Machine-checkable research-design assertions and reproducible report.
- [x] **External execution completed:** Real DWD data pipeline run on 2026-11-28 (GitHub Actions 46082220127; 34,752 station/day rows, 1,096 held-out days).\n- [x] **Data quality audit:** Station coverage, exact 2005–2008 Weihenstephan gap and QN_3/QN_4 semantics documented in `docs/DWD_DATA_QUALITY_AUDIT_2026-11-28.md`.\n- [ ] **Additional preservation:** Three exact DWD original ZIPs plus two reconstructed Parquet files require a separately verified archive commit.
- [ ] **Pending human review:** DWD quality-code meanings, station histories and assumed issue-time latency.
- [ ] **Pending human review:** Empirical interpretation, course presentation and oral defense.

GitHub Actions is best-effort; scheduled jobs can be delayed, even after the planned deadline. Use workflow_dispatch on the roadmap workflow if release milestones were missed.
