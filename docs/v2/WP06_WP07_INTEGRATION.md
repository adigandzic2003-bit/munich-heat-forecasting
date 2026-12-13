# WP06/07 integrated retrospective artifacts

Reuse existing lag, rolling, change, spatial, dewpoint and vapor pressure logic. Add known-at-issue city geometric solar elevation, geometric daylight and annual sine/cosine. City coordinates from verified metadata; airport solar feature omitted because relocation time within the day is unresolved. No sunshine inference. No optional observation groups.

Three assumed delay scenarios (1/2/6 h), 24 separate targets, per-horizon chronological splits with strict label availability embargo at 2020, 2023 and 2026 UTC boundaries. These cutoffs follow the provisional configuration and are not an operational latency claim. No imputation, fitting, or test-driven selection. Export nine Parquets with separate feature, target and split tables, hashes, column lists and label counts. Preserve full UTC index. Future perturbation and target alignment checked on actual archive in CI; synthetic tests cover calendar and embargo. Physics columns identified for later ablations; baseline exclusion remains WP10 responsibility.

Phase 1 corrected staging CI run 49106639360 completed successfully; prior run 49106627200 failed. Phase 2 integration CI pending. WP04 semantic acceptance and WP05 scientific release remain open; artifacts diagnostic only. No model fitting.
