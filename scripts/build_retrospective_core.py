"""WP04/05 bounded retrospective core export; never authorizes live inference."""
import hashlib
import json
from pathlib import Path
import pandas as pd
import numpy as np

STATIONS = ("03379", "01262")
FIELDS = ("TT_TU", "RF_TU")

def build_core(staging, index=None):
    if index is None:
        index = pd.date_range("2009-01-01", "2026-01-01", freq="h", inclusive="left", tz="UTC")
    keys = ["station_id", "reference_time_utc"]
    if str(staging.reference_time_utc.dtype) != "datetime64[ns, UTC]":
        raise ValueError("UTC timestamps required")
    if set(staging.station_id) != set(STATIONS) or staging.duplicated(keys).any():
        raise ValueError("station identity or duplicate key")
    expected = pd.MultiIndex.from_product([STATIONS, index], names=keys)
    raw = staging.set_index(keys).sort_index()
    if not raw.index.equals(expected.sort_values()):
        raise ValueError("incomplete or unexpected reference grid")
    raw = raw.reindex(expected)
    present = raw["air_temperature__row_present"]
    if not pd.api.types.is_bool_dtype(present) or present.isna().any():
        raise ValueError("invalid presence flag")
    core = pd.DataFrame(index=expected)
    core["source_present"] = present
    qn = raw["air_temperature__QN_9"]
    if qn.isna().ne(~present).any():
        raise ValueError("quality flag presence mismatch")
    core["QN_9"] = pd.to_numeric(qn, errors="raise").astype("Int64")
    for field, lo, hi in (("TT_TU", -40, 50), ("RF_TU", 0, 100)):
        source = raw["air_temperature__"+field]
        if source.isna().ne(~present).any():
            raise ValueError("value presence mismatch")
        numeric = pd.to_numeric(source, errors="raise").astype(float)
        sentinel = numeric.eq(-999)
        values = numeric.mask(sentinel)
        if not values.dropna().between(lo, hi).all():
            raise ValueError("core domain violation")
        core[field] = values
        core[field+"_status"] = pd.Series(np.select(
            [~present, sentinel], ["absent", "sentinel"], default="valid"),
            index=expected, dtype="string")
    # Exact hourly calendar: gaps stay missing; never bridge missing observations.
    core["temperature_change_c"] = core.groupby(level=0).TT_TU.diff()
    changes = core.temperature_change_c.unstack(0)
    # Exploratory threshold, not a meteorological rejection criterion.
    flagged = changes.abs().ge(8)
    contextual = flagged.all(axis=1) & (np.sign(changes[STATIONS[0]]) == np.sign(changes[STATIONS[1]]))
    core["temperature_jump_flag"] = core.temperature_change_c.abs().ge(8)
    core["concurrent_same_direction_jump"] = core.index.get_level_values(1).isin(contextual[contextual].index)
    return core.reset_index()

def export(staging_path, out):
    core = build_core(pd.read_parquet(staging_path))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    path = out / "retrospective_core.parquet"
    core.to_parquet(path, index=False)
    pd.testing.assert_frame_equal(pd.read_parquet(path), core)
    counts = []
    for station, frame in core.groupby("station_id"):
        for field in FIELDS:
            counts.append({"station": station, "field": field,
                           "status_counts": frame[field+"_status"].value_counts().to_dict()})
    core.loc[core.temperature_jump_flag].to_csv(out/"temperature_jump_review.csv", index=False)
    evidence = {"status": "retrospective_candidate_semantic_gate_open",
                "rows": len(core), "counts": counts,
                "jump_threshold_c": 8,
                "jump_rows": int(core.temperature_jump_flag.sum()),
                "concurrent_jump_rows": int(core.concurrent_same_direction_jump.sum()),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "staging_sha256": hashlib.sha256(Path(staging_path).read_bytes()).hexdigest()}
    (out/"core_manifest.json").write_text(json.dumps(evidence, indent=2))
    print("RETROSPECTIVE_CORE_VERIFIED", json.dumps(evidence), flush=True)

if __name__ == "__main__":
    import sys
    export(*sys.argv[1:])
