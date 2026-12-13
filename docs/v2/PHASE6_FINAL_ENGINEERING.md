# Phase 6 — Final engineering and release (WP16–22)

Cloud-only, standard ubuntu-latest GitHub runners; no paid services or local Ryzen. Real training remains gated by reviewed retrospective dataset approval; a green synthetic test is not scientific release. Do not edit core_release.json merely to make CI pass.

WP16: consolidate dependencies and tests; retain existing scripts to avoid breaking V1. Latest prior CI 49107373194, 49107373121, 49107373251 and 49107211485 passed. Remaining package consolidation and full integrated acceptance open.
WP17: official DWD hourly dataset description v24.03 (https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/air_temperature/DESCRIPTION_obsgermany_climate_hourly_air_temperature_en.pdf), DWD SYNOP handbook (https://www.dwd.de/DE/leistungen/pbfb_verlag_vub/pdf_einzelbaende/vub_2_ascii_barrierefrei.pdf?__blob=publicationFile&v=6), and Wetterdienst hourly reference https://wetterdienst.readthedocs.io/en/latest/data/provider/dwd/observation/hourly.html support reference-hour versus actual observation distinction. Preserve nominal UTC labels. Historic issue-time revisions/latency remain unavailable. 44 flagged station-hours, 6 concurrent flags per verified run 49107373194; contextual adjudication still required. DWD recent archive updates daily through yesterday, not evidence of live hourly availability. Approval pending.
WP18: hash-checked feature loader, training entrypoint and 72-job manually dispatched matrix on standard runners. Training disabled until exact manifest is approved. Persist selected model, feature columns and calibration radius; select variant on early validation only. Storage retention deliberately limited; actual runtime/storage benchmark pending. No real metrics yet.
WP19: existing evaluation reused; matched local-only ablation and paired improvement uncertainty still required.
WP20: real inference and reliable near-real-time source remain open.
WP21: integrated deployment and browser acceptance remain open.
WP22: final release freeze remains open. No merge into main.

WP17 follow-up: reproducible cross-station contextual review of every flagged temperature jump added. Peer threshold 2 °C is exploratory, not proof of meteorological validity. Retain all flags, export explicit pending dispositions. CI results pending; no scientific release.

Verified run 49108151666: 44 flags reconciled, 6 concurrent strong, 20 same-direction peer support, 18 weak/opposing; no deletion. Full feature export 149016 hours, three delays passed. Added matched local-only baseline (same selected family and sample) and paired UTC-day bootstrap delta MAE for physics and spatial ablations; temporal dependence across days remains a limitation. No scientific approval or empirical metrics. CI pending.

Bounded retrospective approval recorded in WP17_RETROSPECTIVE_RELEASE.md; exact reviewed artifact pinned. Training requested by push; no empirical results yet. Broader semantics and live gates remain open.
