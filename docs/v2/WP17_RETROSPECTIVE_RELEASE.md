# Bounded retrospective training release — 2026-12-13

Project owner explicitly requested necessary approvals and continuation. This is AI-assisted project-level approval for exploratory retrospective fitting only, not independent scientific sign-off or instructor approval.

Reviewed evidence: GitHub run 49108151666, artifact 16673961304. Downloaded ZIP SHA-256 matches GitHub's published digest; all nine Parquet byte hashes and core source hash independently matched the manifest. 298032 station-hour rows, 149016 UTC reference hours, three delay scenarios, 23 staging tests passed. Latest synthetic ML run 49108375817 succeeded.

DWD v24.03 pages 2–3 identifies MESS_DATUM as reference date, TT_TU in Celsius, RF_TU in percent, QN=3 automatic checking/correction. Historical files revised annually, recent daily through yesterday. Source: https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/air_temperature/DESCRIPTION_obsgermany_climate_hourly_air_temperature_en.pdf . No exact within-hour averaging claim; target is the delivered nominal reference-hour value, not an instantaneous top-of-hour measurement. Assumed delays are not historical availability observations.

All 44 jump rows reviewed in the contextual CSV: 6 strong concurrent, 20 same-direction support, 18 weak/opposing. All retained as originally supplied, not certified individually correct. Sensitivity analysis for flagged observations remains outstanding; no post-hoc deletion. Optional groups remain excluded. This explicitly narrows the original acceptance to a reference-label exploratory experiment; broader semantic and operational gates remain open.

Approval binds the exact manifest SHA-256 and pinned source artifact. No regeneration in training workflow; the exact reviewed artifact is retrieved, all three bundles rechecked, then 72 combinations scheduled on free standard runners, max four parallel. Artifact retention three days; durable archive and actual runtime/storage verification still outstanding. No live release, no course approval claim, no merge.
