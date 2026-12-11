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
- [x] **External execution completed:** Real DWD data pipeline run on 2026-11-28 (GitHub Actions 46082220127; 34,752 station/day rows, 1,096 held-out days).\n- [x] **Data quality audit:** Station coverage, exact 2005–2008 Weihenstephan gap and QN_3/QN_4 semantics documented in `docs/DWD_DATA_QUALITY_AUDIT_2026-11-28.md`.\n- [x] **Additional preservation completed (2026-12-11):** Three SHA-256-verified original DWD ZIPs and two regenerated Parquet tables are committed to the dedicated `archive/dwd-2026-11-28` branch, with a machine-readable manifest.\n- [x] **Phase 2 source checks:** QN field group corrected; historical DWD geography/device changes and raw sample TXK values examined and documented in `docs/DWD_DATA_QUALITY_AUDIT_2026-11-28.md`.
- [ ] **Pending human review:** DWD quality-code meanings, station histories and assumed issue-time latency.
- [ ] **Pending human review:** Empirical interpretation, course presentation and oral defense.

GitHub Actions is best-effort; scheduled jobs can be delayed, even after the planned deadline. Use workflow_dispatch on the roadmap workflow if release milestones were missed.
