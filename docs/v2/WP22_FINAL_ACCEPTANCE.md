# WP22 final acceptance checklist

The V2 branch is a retrospective hourly research extension, separate from V1. Current training run: 49108571415. Do not claim completion until all 72 jobs succeed and artifacts are retained durably. To trigger evaluation on this non-default branch after success, commit docs/v2/evaluation_run.json containing {"run_id":49108571415}; do not create it before success. The workflow checks the run conclusion, validates all hashes, produces 360 comparison rows and 144 paired ablation rows, inventories models and tests the actual replay HTTP service. No live release is implied.

Verified at this checkpoint: product CI 49108976582 passed; 12/72 real training jobs succeeded, 4 active, 56 queued. Deployment CI 49108976588 built the Docker image but failed with curl exit 56 (connection reset at startup). Retry-all-errors readiness check added; rerun required. The cause is consistent with a startup race but not independently proven.

Remaining acceptance: full matrix, evaluation and replay workflow success, browser visual check, anomaly sensitivity and scientific interpretation, durable model/result archive (three-day training retention), corrected V1 rerun and course approval. Live DWD source freshness remains unverified. No main merge or code freeze yet. No public deployment.

Browser acceptance now includes automated Chromium desktop/mobile checks (1280 and 390 px), variable switching, 12 forecast rows, unavailable replay behavior and screenshots. Human visual review and real replay still pending. No new product features. Training at checkpoint 13/72 succeeded, four active, 55 queued.
