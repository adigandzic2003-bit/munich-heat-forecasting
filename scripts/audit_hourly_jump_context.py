"""WP17: reproducible contextual review of flagged station-hours, never auto-deletion."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd

def review(core):
    keys=["station_id","reference_time_utc"]
    if core.duplicated(keys).any() or set(core.station_id)!={"03379","01262"}:
        raise ValueError("invalid station-hour keys")
    if str(core.reference_time_utc.dt.tz)!="UTC": raise ValueError("UTC required")
    wide=core.pivot(index=keys[1],columns=keys[0],values="TT_TU").sort_index()
    if not (wide.index[1:]-wide.index[:-1]==pd.Timedelta(hours=1)).all():
        raise ValueError("non-contiguous reference grid")
    dif=wide.diff()
    rows=[]
    for row in core.loc[core.temperature_jump_flag].itertuples():
        t=row.reference_time_utc; station=row.station_id
        peer="01262" if station=="03379" else "03379"
        change=dif.at[t,station]
        if not np.isfinite(change) or abs(change)<8 or not np.isclose(change,row.temperature_change_c):
            raise ValueError("flag reconciliation failed")
        peer_change=dif.at[t,peer]
        if not np.isfinite(peer_change): context="peer_missing"
        elif abs(peer_change)>=8 and np.sign(peer_change)==np.sign(change): context="concurrent_large_same_direction"
        elif abs(peer_change)>=2 and np.sign(peer_change)==np.sign(change): context="peer_same_direction"
        else: context="weak_or_opposing_peer_evidence"
        rows.append({"station_id":station,"reference_time_utc":t,"change_c":float(change),
          "peer_change_c":float(peer_change),"context":context,"quality_flag":row.QN_9,
          "disposition":"retain_flagged_pending_review"})
    result=pd.DataFrame(rows,columns=["station_id","reference_time_utc","change_c","peer_change_c","context","quality_flag","disposition"])
    if len(result)!=int(dif.abs().ge(8).sum().sum()): raise ValueError("missing flags")
    return result

def run(core_path,out):
    core_path,out=Path(core_path),Path(out)
    core=pd.read_parquet(core_path)
    findings=review(core)
    out.mkdir(parents=True,exist_ok=False)
    findings.to_csv(out/"contextual_jump_review.csv",index=False)
    report={"status":"diagnostic_review_not_scientific_release","rows":len(core),
      "flagged_station_hours":len(findings),"context_counts":findings.context.value_counts().to_dict(),
      "removed_rows":0,"core_sha256":hashlib.sha256(core_path.read_bytes()).hexdigest(),
      "thresholds_c":{"primary":8,"peer_support":2}}
    (out/"review.json").write_text(json.dumps(report,indent=2))
    print("CONTEXT_REVIEW",json.dumps(report),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("core");p.add_argument("out");a=p.parse_args();run(a.core,a.out)
