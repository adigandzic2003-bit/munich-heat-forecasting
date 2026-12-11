# WP07 point-in-time features — independent prototype
WP06 run 48796205871, job 150021913800: five tests passed. WP04 semantic gate remains open; WP05 staging is not training-ready. This commit implements and tests only the independent core temperature/humidity feature logic, not empirical fitting.
- UTC complete hourly grid; fail closed on malformed values and duplicate keys. DWD -999 mapped to missing; no label imputation.
- Explicit assumed reporting delay d >= 1 hour; at issue t, latest input reference t-d. All lags and rolling windows trail this cutoff. Assumed delay is not a validated operational availability policy.
- Local and airport lags, trailing means, changes, spatial differences, Magnus dewpoint and vapor pressure, cyclic issue hour. Optional datasets remain quarantined. No claim that every reference timestamp is an instantaneous measurement until metadata reviewed.
- Separate targets for h=1..12 (temperature and RH), at t+h. Per-horizon embargo requires label availability strictly before next partition's first issue. No random split.
- Synthetic tests: exact target alignment, perturbation invariance for delays 1/2/6, missingness propagation, all 12 embargo boundaries, invalid grid, strict numeric conversion. Actual run pending.
- No training, no evaluation on real data. Solar geometry, metadata semantic approval, typed real-data reconciliation and real feature artifact still pending. Before modeling, define development protocol and confirm core interval semantics; do not infer real-time availability from historical finalized data.
