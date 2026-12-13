"""WP06/07 reproducible retrospective feature artifacts, not training authorization."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
try:
    from .hourly_features import build_features, split_masks, CORE, STATIONS
    from .hourly_physics import solar_elevation_deg
except ImportError:
    from hourly_features import build_features, split_masks, CORE, STATIONS
    from hourly_physics import solar_elevation_deg

DELAYS = (1, 2, 6)
TRAIN_END = "2020-01-01T00:00:00Z"
VALIDATION_END = "2023-01-01T00:00:00Z"
TEST_END = "2026-01-01T00:00:00Z"

def core_wide(core):
    keys = ["station_id", "reference_time_utc"]
    if core.duplicated(keys).any() or set(core.station_id) != set(STATIONS):
        raise ValueError("invalid core keys")
    if str(core.reference_time_utc.dt.tz) != "UTC":
        raise ValueError("UTC required")
    wide = core.pivot(index=keys[1], columns=keys[0], values=list(CORE))
    wide.columns = [f"{s}_{v}" for v,s in wide.columns]
    return wide

def calendar_features(index):
    # City coordinates verified stable throughout study. Airport solar geometry
    # deliberately excluded: exact within-day relocation time is not documented.
    elevation = np.array([solar_elevation_deg(t,48.1632,11.5429) for t in index])
    days = np.where(index.is_leap_year,366,365)
    angle = 2*np.pi*(index.dayofyear-1+index.hour/24)/days
    return pd.DataFrame({"city_solar_elevation_deg":elevation,
                         "city_geometric_daylight":(elevation>0).astype("int8"),
                         "season_sin":np.sin(angle),"season_cos":np.cos(angle)},index=index)

def feature_bundle(wide, delay, calendar=None):
    f,y = build_features(wide,delay)
    if calendar is None:
        calendar = calendar_features(wide.index)
    if not calendar.index.equals(wide.index):
        raise ValueError("calendar misalignment")
    f = f.join(calendar,validate="one_to_one")
    # Keep physics features explicitly identifiable for later matched ablations.
    splits = pd.DataFrame(index=wide.index)
    for h in range(1,13):
        masks = split_masks(wide.index,TRAIN_END,VALIDATION_END,h,delay)
        splits[f"h{h:02d}"] = np.select(
            [masks["train"],masks["validation"],masks["test"] & (wide.index+(h+delay)*pd.Timedelta(hours=1)<pd.Timestamp(TEST_END))],
            ["train","validation","test"],default="embargo")
    return f,y,splits

def export(core_path,out):
    core_path,out = Path(core_path),Path(out)
    wide = core_wide(pd.read_parquet(core_path))
    expected = pd.date_range("2009-01-01T00:00:00Z",TEST_END,freq="h",inclusive="left",tz="UTC")
    if not wide.index.equals(expected):
        raise ValueError("unexpected study grid")
    calendar = calendar_features(wide.index)
    out.mkdir(parents=True,exist_ok=False)
    manifest = {"status":"retrospective_diagnostic_only_semantic_gate_open",
                "source_sha256":hashlib.sha256(core_path.read_bytes()).hexdigest(),
                "cutoffs":[TRAIN_END,VALIDATION_END,TEST_END],"scenarios":[]}
    for delay in DELAYS:
        f,y,s = feature_bundle(wide,delay,calendar)
        cut = len(wide)//2
        changed = wide.copy()
        changed.iloc[cut-delay+1:] = 0
        perturbed,_,_ = feature_bundle(changed,delay,calendar)
        pd.testing.assert_frame_equal(f.iloc[:cut+1],perturbed.iloc[:cut+1])
        evidence = {"assumed_delay_hours":delay,"rows":len(f),"files":{},"splits":{}}
        evidence["physics_columns"] = [c for c in f if "dewpoint" in c or "vapor_pressure" in c or "solar" in c or "daylight" in c]
        for h in range(1,13):
            label = f"h{h:02d}"
            evidence["splits"][label] = {}
            for v in CORE:
                target = y[f"{v}_{label}"]
                pd.testing.assert_series_equal(target,wide[f"03379_{v}"].shift(-h),check_names=False)
                evidence["splits"][label][v] = {part:int((s[label].eq(part)&target.notna()).sum()) for part in ("train","validation","test","embargo")}
        for name,frame in (("features",f),("targets",y),("splits",s)):
            path = out/f"delay_{delay:02d}_{name}.parquet"
            frame.to_parquet(path)
            pd.testing.assert_frame_equal(pd.read_parquet(path),frame)
            evidence["files"][name] = {"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"columns":list(frame.columns)}
        manifest["scenarios"].append(evidence)
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2))
    print("FEATURE_ARTIFACTS_VERIFIED",len(wide),len(DELAYS),flush=True)

if __name__ == "__main__":
    import sys
    export(*sys.argv[1:])
