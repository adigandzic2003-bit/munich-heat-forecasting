"""WP16–19: hash-checked retrospective training entrypoint; scientific gate stays closed."""
import argparse
import hashlib
import json
from pathlib import Path
import pandas as pd
try:
    from .hourly_ml_evaluation import evaluate_one
except ImportError:
    from hourly_ml_evaluation import evaluate_one

def digest(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def load_bundle(root,delay):
    root=Path(root)
    manifest=json.loads((root/"manifest.json").read_text())
    matches=[s for s in manifest["scenarios"] if s["assumed_delay_hours"]==delay]
    if len(matches)!=1: raise ValueError("ambiguous scenario")
    scenario=matches[0]
    frames=[]
    for name in ("features","targets","splits"):
        path=root/f"delay_{delay:02d}_{name}.parquet"
        meta=scenario["files"][name]
        if digest(path)!=meta["sha256"]: raise ValueError("feature artifact hash mismatch")
        frame=pd.read_parquet(path)
        if list(frame.columns)!=meta["columns"] or len(frame)!=scenario["rows"]: raise ValueError("artifact schema mismatch")
        if not isinstance(frame.index,pd.DatetimeIndex) or str(frame.index.tz)!="UTC" or not frame.index.is_unique or not frame.index.is_monotonic_increasing: raise ValueError("invalid index")
        frames.append(frame)
    if not all(frames[0].index.equals(x.index) for x in frames[1:]): raise ValueError("misaligned artifacts")
    return frames

def require_release(root,approval_path):
    # This gate is deliberately tied to a repository-reviewed record.
    # No CLI flag may manufacture approval.
    approval=json.loads(Path(approval_path).read_text())
    if approval.get("status")!="REVIEWED_RETROSPECTIVE_CORE_APPROVED":
        raise ValueError("scientific data approval missing")
    if approval.get("feature_manifest_sha256")!=digest(Path(root)/"manifest.json"):
        raise ValueError("approval does not cover these feature artifacts")
    if approval.get("operational_ready") is not False:
        raise ValueError("retrospective approval must not claim live readiness")

def train(root,out,delay,field,horizon,approval):
    require_release(root,approval)
    f,y,s=load_bundle(root,delay)
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    result,pred=evaluate_one(f,y,s,field,horizon,delay,artifact_path=out/"model.joblib")
    pred.to_parquet(out/"predictions.parquet")
    result["status"]="RETROSPECTIVE_ASSUMED_DELAY_NOT_OPERATIONAL"
    result["manifest_sha256"]=digest(Path(root)/"manifest.json")
    result["model_sha256"]=digest(out/"model.joblib")
    result["predictions_sha256"]=digest(out/"predictions.parquet")
    (out/"result.json").write_text(json.dumps(result,indent=2,allow_nan=False))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--features",required=True)
    p.add_argument("--out",required=True)
    p.add_argument("--approval",default="docs/v2/core_release.json")
    p.add_argument("--delay",type=int,choices=[1,2,6],required=True)
    p.add_argument("--field",choices=["TT_TU","RF_TU"],required=True)
    p.add_argument("--horizon",type=int,choices=range(1,13),required=True)
    a=p.parse_args()
    train(a.features,a.out,a.delay,a.field,a.horizon,a.approval)
