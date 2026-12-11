"""Reconstruct and hash-check the exact DWD inputs from empirical run 2026-11-28.

This is an archival utility, not a way to silently replace the original inputs
with revised climate data. Fail closed if official DWD bytes differ.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
import zipfile

import pandas as pd
import requests

from heat_forecasting.acquisition import parse_station_zip
from heat_forecasting.config import load_config
from heat_forecasting.features import make_feature_table
from heat_forecasting.quality import audit_and_clean

SOURCE_BASE = "https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/kl/historical/"
EXPECTED = {
    "01262": ("tageswerte_KL_01262_19920517_20251231_hist.zip", "338fa1204729c280250970fd738963a1026812b74ffe3ddb147b9d579a397817"),
    "03379": ("tageswerte_KL_03379_19540601_20251231_hist.zip", "0c6a4b938c2e777dab670555217119b3a00f5f30d5abbf27867634947eb78a97"),
    "05404": ("tageswerte_KL_05404_19360701_20251231_hist.zip", "73cb32e9b1afb36482de1ad704bc98e03ba3758f4034f01c95bf6f12cc1c4532"),
}


def sha256_bytes(contents: bytes) -> str:
    return hashlib.sha256(contents).hexdigest()


def check_exact_archive(station_id: str, data: bytes) -> str:
    if station_id not in EXPECTED:
        raise ValueError(f"Unknown station id {station_id}")
    expected_filename, expected_digest = EXPECTED[station_id]
    actual = sha256_bytes(data)
    if actual != expected_digest:
        raise ValueError(
            f"DWD archive {expected_filename}: SHA256 changed ({actual}); expected {expected_digest}. "
            "This is NOT the original input. Never silently replace the study snapshot."
        )
    if not zipfile.is_zipfile(io.BytesIO(data)):
        raise ValueError(f"Not a ZIP archive: {expected_filename}")
    return actual


def reconstruct(cfg_path: str, root: Path) -> dict:
    cfg = load_config(cfg_path)
    raw_dir = root / "data" / "raw"
    processed_dir = root / "data" / "processed"
    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    inputs = {}
    frames = []
    session = requests.Session()
    for station_id, (filename, expected_hash) in EXPECTED.items():
        path = raw_dir / filename
        if path.is_file():
            data = path.read_bytes()
            check_exact_archive(station_id, data)
        else:
            response = session.get(SOURCE_BASE + filename, timeout=120)
            response.raise_for_status()
            data = response.content
            check_exact_archive(station_id, data)
            path.write_bytes(data)
        frames.append(parse_station_zip(data, station_id))
        inputs[f"data/raw/{filename}"] = {"sha256": expected_hash, "bytes": len(data), "url": SOURCE_BASE + filename}
    observations = pd.concat(frames, ignore_index=True)
    clean, audit = audit_and_clean(observations, start_date=cfg["data"]["start_date"], end_date=cfg["data"]["end_date"])
    features, _ = make_feature_table(clean, cfg)
    if len(clean) != 34752 or len(features) != 12051:
        raise ValueError(f"Source row counts differ: {len(clean)} clean, {len(features)} features; expected 34752/12051")
    processed = {}
    for name, frame in (("weather_clean.parquet", clean), ("feature_table.parquet", features)):
        path = processed_dir / name
        frame.to_parquet(path, index=False)
        content = path.read_bytes()
        processed[f"data/processed/{name}"] = {"sha256": sha256_bytes(content), "bytes": len(content), "rows": len(frame)}
    manifest = {
        "run_source": "GitHub Actions 46082220127; empirical DWD historical archives 2026-11-28",
        "source_commit": "31f2963ec69d015db792ad841f12a69520ade172",
        "reconstructed_at_utc": datetime.now(timezone.utc).isoformat(),
        "raw_archives_exact_original": True,
        "input_files": inputs,
        "derived_parquet_regenerated_from_exact_archives": processed,
        "quality_audit_rows": audit.to_dict(orient="records"),
        "caveat": "Derived parquet bytes may differ from 2026 GitHub runner due to PyArrow versions; the source ZIP hashes must match exactly.",
    }
    (root / "INPUTS_ARCHIVE_MANIFEST.json").write_text(json.dumps(manifest, indent=2, default=str) + "\n")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="configs/default.yaml")
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    manifest = reconstruct(args.config, Path(args.root))
    print("Verified source DWD ZIPs:", len(manifest["input_files"]))
    print("Reconstructed Parquet files:", len(manifest["derived_parquet_regenerated_from_exact_archives"]))


if __name__ == "__main__":
    main()