# WP21 container and HTTP acceptance

Build: docker build -f Dockerfile.hourly -t weather-research .
Demo: docker run --rm -p 127.0.0.1:8000:8000 weather-research
Open http://127.0.0.1:8000/ locally. The container runs as non-root. No cloud hosting purchased or public endpoint deployed.

Replay after all required trusted training artifacts exist:
docker run --rm -p 127.0.0.1:8000:8000 -v "$PWD/features:/features:ro" -v "$PWD/experiments:/experiments:ro" weather-research --features /features --experiments /experiments --delay 2

Run python scripts/check_hourly_http.py --replay against the running replay service. CI checks the container in demo mode and verifies HTTP response semantics and fail-closed live endpoint. Real replay and browser visual acceptance remain required. Do not expose this research HTTP server publicly without production hardening. Requirements pinned for direct runtime dependencies; base image digest and full transitive lock not yet frozen.
