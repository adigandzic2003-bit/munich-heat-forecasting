# V2 implementation roadmap and progress ledger

| WP | Package | Acceptance evidence | Status |
|---|---|---|---|
| 01 | Research design & repository setup | isolated branch, design, config, ledger | Complete (documentation only) |
| 02 | Hourly feasibility | station/group archive availability, actual coverage and schema report | Complete — feasibility only |
| 03 | Acquisition | raw ZIP archive, SHA-256, retrieval manifest | Complete — exact archive verified | 
| 04 | Independent quality audit | raw consistency, gaps, duplicates, metadata, anomaly report | Structural and core metadata audits passed — exact measurement convention and optional semantics open |
| 05 | Unified dataset | UTC station-hour Parquet, verified joins, reconciliation | Staging, typed core and real feature alignment verified — semantic acceptance pending |
| 06 | Meteorological knowledge | documented equations/rules and unit tests | Core physics and solar geometry: six tests passed — real-data integration pending |
| 07 | Features and targets | 12 horizons, availability-aware split and future perturbation tests | Core prototype — synthetic CI and real alignment diagnostic passed; full artifact and semantic acceptance pending |
| 08 | Baselines | development scores and common sample manifest | Synthetic harness implemented; CI pending |
| 09 | ML training | reproducible train-only preprocessing, frozen selection | Synthetic harness implemented; CI pending |
| 10 | Physics-guided ML | matched ablations, constraint tests | Synthetic matched ablation implemented; CI pending |
| 11 | Scientific evaluation | per-horizon metrics, uncertainty, calibration, limitations | Synthetic evaluation implemented; CI pending |
| 12 | Live DWD integration | observed freshness, source delay, missing-data behavior | Source probe implemented; evidence pending |
| 13 | Inference/API | versioned forecast schema and tests | Demo API implemented; real inference blocked |
| 14 | Dashboard | 12-hour display with units, freshness, uncertainty | Local demo implemented; CI pending |
| 15 | Acceptance/report | end-to-end verification and handoff | Interim report and fail-closed diagnostic implemented; final acceptance open |

| 16 | Technical Stabilization | integrated dependencies and regression tests | In progress |
| 17 | Final Data Acceptance | reviewed semantics and anomaly evidence | Bounded retrospective release approved; broader semantics open |
| 18 | Real Model Training | approved features, 72 cloud experiments, models | 72/72 successful; artifacts preserved for 90 days |
| 19 | Scientific Evaluation | paired ablations and empirical report | Full retrospective evaluation CI passed; scientific interpretation pending |
| 20 | Product Integration | real inference and timely source | Retrospective replay implemented; live source open |
| 21 | Deployment and E2E | verified integrated release | Container and HTTP smoke implemented; real replay pending |
| 22 | Final Code Acceptance | code freeze, reproducibility archive | Evidence inventory and acceptance workflow implemented; final release pending |

| 23 | Live Data Engineering | source audit, overlap, observed availability | Complete real capture and 68 features for all delays in run 49112894703; prospective gate open |
| 24 | Live ML Inference | validated features and model output | Real captured-input integration workflow requested; live release pending |
| 25 | Cloud Infrastructure & Automation | free KV/Worker and hourly workflow | Read-only Worker contract implemented; provisioning and scheduled publishing pending |
| 26 | KitePages Dashboard | bilingual live UI and freshness | Implemented in KitePages commit 3e8d334; deployment verification pending |
| 27 | Deployment & Final Acceptance | public E2E and cost validation | Training complete; retrospective evaluation triggered; live release blocked |

Gates: WP02–05 before training; WP06–07 before modeling; WP08–11 before deployment claims; WP12–15 before release. If a gate fails, log the blocker and continue only independent tasks. Never fabricate empirical evidence. No automatic merge into main. Course scope extension awaiting instructor feedback. V1 corrected real-data rerun remains outstanding independently of V2.

2026-12-11: WP01 established from audit branch c0bbdc0; main and archive untouched. No new data acquired or model executed. Config is a design contract, not executable yet.

2026-12-11: WP02 run 48793353771 succeeded, 14/14 ZIPs inspected, 148769/149016 common core hours. No duplicate keys; sunshine and wind gaps require WP04. Exact source manifest frozen; WP03 acquisition pending verification of archive branch. No training.

2026-12-11: WP03 run 48794006488 succeeded. 14 exact ZIPs, 17719739 bytes, all hash and CRC checks passed. Archive branch commit d2ee1fe1397f424049296823f37c1dd0f397a099 verified via Git tree. WP04 offline audit started; no cleaning or fitting. Semantic acceptance pending.

2026-12-11: WP04 run 48795206742 passed two tests and reproduced 148769 core hours; schema and semantic findings documented. WP05 lossless staging started independently; semantic approval remains blocked, no model fitting.

2026-12-11: WP05 staging run 48795698030 verified 298032 rows, 30 columns, exact source and Parquet reconciliation. WP06 independent functions started, no training or semantic gate override.

2026-12-11: WP06 run 48796205871 passed five tests. WP07 core point-in-time prototype and synthetic tests implemented independently. No real-data training; WP04 semantic gate and WP05 typed reconciliation remain open.

2026-12-11 independent continuation review: GitHub Actions job and step conclusions independently retrieved for WP04 run 48795206742, WP05 run 48795698030 and WP06 run 48796205871; all returned success, including quality unit tests, archive audit, staging build and physics unit tests. This confirms recorded CI status, not a fresh execution or independent numerical reconciliation. WP07 source and six synthetic test cases reviewed; fresh test execution not confirmed. WP04 interval/instrument semantics and WP05 typed reconciliation remain blockers. No training or gate override authorized. Next: verify core station metadata and run WP07 synthetic CI before advancing.

2026-12-11 WP07 independent regression addition: commit 44f072fc3bcf636e3106c4da182416bcfed16d97 adds spring/autumn DST transition tests for all 12 target horizons, lag alignment and rejection of local-time input. Push workflow lookup returned no runs at verification time; execution not confirmed. WP07 remains partial and WP04/WP05 gates remain open. No model fitting.

2026-12-11 WP07: push workflow 48815336995 for 44f072f completed successfully; job 150089389096 feature-tests and unittest discovery step confirmed successful. This closes the outstanding synthetic CI check only. WP04 semantic review, WP05 typed reconciliation, WP06 solar geometry and real WP07 artifact remain open. No training authorized.

2026-12-11 WP06 independent solar geometry extension: implementation 8130595, tests f05aa3a, documentation 50fece5. CI run 48824116905 / job 150120571809 logs independently checked: all six tests passed, including seasonal geometric elevation, timezone invariance and invalid coordinates. Approximate geometric elevation only; no observed sunshine inference. Station coordinate histories and real-data integration remain pending. WP04/WP05 gates preserved; no training.

2026-12-11 WP05: commit d3fbf1a, workflow 48824973295, job 150123611999: successful real-data typed diagnostic and Parquet roundtrip for 298032 station-hour rows. City TT_TU valid 148916, absent 1, sentinel 99; city RF_TU valid 148883, absent 1, sentinel 132; airport TT_TU and RF_TU each valid 148902, absent 0, sentinel 114. Counts independently checked in CI logs. This is diagnostic only; WP04 semantic gate and WP07 real-feature reconciliation remain open. No fitting.

2026-12-11 WP07: commit 1ea2fb514f391f12e1dcbbab62a85134edd79636 adds real-data diagnostic reconciliation against the typed Parquet, lag-zero alignment, all 24 targets for each of three assumed delays, and future perturbation invariance. Staging push workflow requested by path trigger; no run visible at first lookup. Execution and numerical evidence pending; semantic gate unchanged, no fitting.

2026-12-13 WP04/WP05 continuation: metadata audit implementation 31693d0, tests b19dbef, CI bdf9c00, semantic review 45d11c5. Run 49105841415 / job 151054140951 completed successfully; logs independently confirm 2 original quality tests and 3 new metadata tests passed, CORE_METADATA_VERIFIED for the pinned 2009–2025 core archives, and COMMON_CORE 148769. Both stations use UTC SYNOP-derived temperature/humidity at 2 m during the study period; instrument and location changes documented. Run 48829549087 / job 150139899221 logs additionally confirm 298032 typed rows, 72 feature/target alignment checks and 30 staging columns. This is retrospective reference-time evidence, not proof of actual availability or exact within-hour observation semantics. WP04/WP05 remain partial; optional groups quarantined and no model fitting. Next: verify observation time convention and contextual anomaly handling; freeze a bounded retrospective core dataset contract before fitting.

2026-12-13: Added bounded retrospective core export, per-field quality status, contextual jump flags, regression tests and pinned archive CI integration. Execution pending; semantic gate remains open. See WP05_CORE_CONTRACT.md. No fitting.

2026-12-13: Corrected WP04/05 staging workflow 49106639360 succeeded (previous 49106627200 failed). WP06/07 integrated retrospective physics/calendar features and separate feature/target/split artifacts for three delay scenarios implemented; CI pending. See WP06_WP07_INTEGRATION.md. Semantic gate remains open; no fitting.

2026-12-13: WP08–11 synthetic-only evaluation harness, tests and CI committed. Real fitting disabled; see WP08_WP11_PROTOCOL.md. No empirical scores claimed.

2026-12-13: Phase 3 synthetic CI 49107027339 passed. Phase 2 real export CI 49106791752 failed mixed timezone boundaries; corrected cb55441, rerun pending. WP12–14 source probe, versioned demo API, dashboard and tests implemented, CI pending. No production inference or deployment. See WP12_WP14_PRODUCT.md.

2026-12-13 WP15: inspected runs 49107128009 (floating-point exact equality failure), 49107128013 (sklearn missing in staging test discovery), 49107211485 (product tests and HTTP smoke passed). Scoped staging test discovery and made ML numeric regression tolerance explicit; reruns pending. Interim scientific report and fail-closed acceptance diagnostic added. No scientific or production release, no main merge.

2026-12-13 Phase 6: verified latest prior CI success, documented DWD reference-time evidence and daily recent archive limitation. Added gated real training matrix and model persistence code. No scientific approval or actual real training. See PHASE6_FINAL_ENGINEERING.md.

2026-12-13 WP17: contextual jump review, exact flag reconciliation and regression tests added to pinned archive staging CI. All observations retained; scientific release remains pending. New CI not yet verified.

2026-12-13: WP17 run 49108151666 / job 151061472327 passed 23 tests and full feature export. 44 flags: 6 concurrent strong, 20 same-direction peer support, 18 weak/opposing; zero deletions. WP18/19 local-only matched ablation and paired day-block uncertainty implemented; fresh CI pending. Scientific release remains pending, no actual training.

2026-12-13: reviewed exact artifact 16673961304 and nine feature hashes, latest synthetic CI passed. Owner-authorized bounded retrospective release recorded; unresolved within-hour convention and anomaly sensitivity remain limitations. Push-triggered training uses exact artifact; execution pending. Live/instructor approval not granted.

2026-12-13: cloud training run 49108571415 preparation succeeded; four training jobs observed running. WP19 aggregation of all 72 hash-checked artifacts, paired comparisons and result plots implemented independently. Manual evaluation workflow prepared; workflow dispatch availability on non-default branch not verified. No results claimed.

2026-12-13 WP20: observed one completed training experiment, four active and 67 queued in run 49108571415. Added trusted retrospective model replay, API/dashboard mode and synthetic artifact roundtrip test. Real model integration and CI pending; live route stays blocked.

2026-12-13 WP21: product CI 49108868681 succeeded; training run 49108571415 shows 2/72 completed, 4 active, 66 queued. Added non-root Docker runtime, pinned runtime requirements and HTTP acceptance checks, CI pending. No public deployment; actual model replay and browser acceptance remain open.

2026-12-13 WP22: 12/72 real experiments succeeded, 4 active, 56 queued. Product CI 49108976582 passed. Docker CI 49108976588 built image but HTTP startup reset (curl 56); corrected readiness retry, rerun pending. Added final inventory and push-triggered evaluation/replay workflow, final checklist and V2 README links. No freeze or final release.

2026-12-13 WP22 continuation: 13/72 training experiments succeeded, 4 active, 55 queued. Corrected Docker run 49109302441 in progress. Added automated Chromium desktop/mobile checks and screenshots to demo and real replay workflows; actual verification pending.

2026-12-13 final audit: Docker rerun 49109302441 passed; browser run 49109404392 failed unsupported Ubuntu 26.04. Pin browser runners to Ubuntu 24.04; align runtime dependencies to successful training job 151062943630 log. Add complete matrix and tamper rejection tests to regular ML CI. 20/72 training jobs successful, four active, 48 queued. Fresh CI pending; no final release.

2026-12-13 WP24: reusable historical feature functions, strict complete 25-hour cutoff, trusted model provenance and 12-hour candidate JSON output added. Publication disabled. Synthetic CI pending. Prior stabilization ML/product/Docker-browser runs 49109629510/527/542 passed; WP23 audit 49111194407 in progress.

2026-12-13 WP27: all 72 training jobs successful, source audit and candidate inference/Worker tests passed. Trigger final retrospective evaluation and 90-day artifact preservation. Live gate remains closed: no complete hourly-only window, candidate feed equivalence/latency pending. See WP27_ACCEPTANCE.md.

2026-12-13 WP27 continuation: evaluation run 49111538918 in progress. Added candidate source bridge with official hourly precedence, minute-50 alignment, conflict detection, complete cutoff windows and real feature generation check. CI pending. No operational approval or paid resources.

2026-12-13: retrospective evaluation 49111538918 passed real replay HTTP/browser tests; preservation artifact 16674663797 and evaluation 16675346066 uploaded for 90 days. Candidate bridge 49111650095 passed tests but city now source timed out and no complete two-station window. Added bounded fetch retries, DWD POI 1–31 condition-code mapping to ten visual categories, independent observation freshness and station checks. Actual feed verification pending; no operational or publication gate override.

2026-12-13: WP24 pinned real source capture 49112894703 and archived models 49111538918. Added integration for all 72 frozen models across 3 delay scenarios, verified raw source hashes, finite features, preserved nominal issue and actual capture times, diagnostic JSON only. CI pending. No new training or live release.
