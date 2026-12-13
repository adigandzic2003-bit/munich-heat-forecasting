# WP20 retrospective product integration

Trusted GitHub training artifacts only: download the approved-features artifact and all 24 model artifacts for the chosen delay from run 49108571415 (after success). Extract each model artifact into its own directory below experiments/. Keep original features manifest. Do not load joblib from unknown sources; hashes verify consistency, not authenticity.

Install pinned dependencies from hourly-product.yml. Run:

    python scripts/hourly_product.py --features features --experiments experiments --delay 2

Open http://127.0.0.1:8000/ and select Historische ML-Prognose. Optional issue must be an eligible historical test UTC timestamp; default is first eligible complete issue. API /api/v1/replay exposes 12 horizons, observed reference targets, raw and bounded point estimates, validation residual intervals and model hashes. It is not a live forecast; /api/v1/forecast remains HTTP 503. Default delay 2 is a preselected demonstration scenario, not chosen on test metrics. No real artifact replay verified yet; fixture uses synthetic dummy regressors. Live source and operational release remain pending.
