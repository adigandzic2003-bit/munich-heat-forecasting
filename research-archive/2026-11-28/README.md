# DWD empirical outputs – persistent GitHub archival branch

This branch retains **the exact original GitHub Actions artifact** from the successful historical DWD run on 2026-11-28, with 47 output files (23 CSV, 10 PNG, 10 JSON, 3 joblib, and 1 Markdown report). Created 2026-12-11 to avoid loss when the ephemeral Actions artifact expires.

- Workflow run: https://github.com/adigandzic2003-bit/munich-heat-forecasting/actions/runs/46082220127
- Source commit: `31f2963ec69d015db792ad841f12a69520ade172`
- Original ZIP size: **18,232,360 bytes**
- Original ZIP SHA-256: `406a90b64f0ff04984c691dd84292dfa15148f407b3955b9eb1e3830fce621d2`
- **Restore:** run `bash research-archive/2026-11-28/restore.sh` from the repository root.
- A normal `git clone` of this branch fetches the 14 raw binary parts; the script concatenates them and verifies SHA-256 before extracting.
- GitHub's raw data and models are stored in this *separate archival branch*, not in the primary source-code branch.
- **Source data now archived separately:** This particular ZIP contains only the historical `outputs/`. The same archival branch additionally contains the three **exact SHA-256-matching original DWD ZIPs** in `inputs/raw/`, two **regenerated** Parquet tables in `inputs/processed/`, and a checksum manifest at `inputs/INPUTS_ARCHIVE_MANIFEST.json`. The original files are independently restorable; parquet bytes were regenerated rather than copied from the original runner. DWD station histories and raw TXK sample checks are in `inputs/station_metadata/`.
- DWD data attribution: Deutscher Wetterdienst, Climate Data Center, historical daily KL observations (CC BY 4.0).
- Retrospective research only, not a live operational warning model.
