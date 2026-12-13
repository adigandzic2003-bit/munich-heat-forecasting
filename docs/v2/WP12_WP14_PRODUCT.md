# WP12–14 product prototype
Run python scripts/hourly_product.py --port 8000, open http://127.0.0.1:8000/ locally. Standard library only.
WP12 probes both DWD recent temperature/humidity archives, validates station, timestamps and paired numeric values, reports age and missing/unavailable source. Two-hour threshold is provisional; a snapshot does not establish historical or future publication latency. No automatic scheduled polling yet.
WP13 versioned JSON demo, source, health and real forecast routes. Real route returns HTTP 503 unconditionally until a separately reviewed scientific model and live release contract exist. No model loading or real inference implemented.
WP14 interactive temperature/RH chart and illustrative intervals, source status on demand. No deployment or browser visual acceptance yet.
CI exercises unit tests, local HTTP routes and a one-off DWD probe. A successful probe command alone does not mean data were fresh. Phase 3 synthetic smoke CI 49107027339 passed; phase 2 real artifact CI 49106791752 failed mixed timezone boundaries, corrected in cb55441, rerun pending. No main merge.
