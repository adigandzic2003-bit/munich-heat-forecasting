# WP04/05 retrospective core contract

Scope: stations 03379 and 01262, 2009–2025 UTC reference hours, TT_TU (°C), RF_TU (%), QN_9 and source presence. All 298032 station-hour keys must be present. Only -999 is converted to missing; absent source rows are distinguished from sentinels. No imputation or deletion. Optional groups remain in lossless staging, not in this candidate.

An exploratory 8 °C hourly jump threshold flags contextual review candidates. A simultaneous same-direction jump at both stations is supporting context, not proof of validity. Gaps are never bridged. Neither anomaly flags nor their future values are authorized model features.

The export includes Parquet roundtrip verification, source and output hashes, per-field counts and a jump review CSV. CI runs synthetic regression tests and the pinned archive export. Exact within-hour observation convention and contextual anomaly adjudication remain open. No training or live availability claims. The threshold is an engineering choice, not a DWD standard.
